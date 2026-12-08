"""World Bank country indicators (bundled snapshot). No Streamlit imports."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "world"

# code -> (category, unit). Unit drives formatting.
INDICATORS: dict[str, tuple[str, str]] = {
    "sp.pop.totl": ("population", "count"),
    "sp.pop.grow": ("population", "pct"),
    "en.pop.dnst": ("population", "density"),
    "sp.urb.totl.in.zs": ("population", "pct"),
    "sm.pop.netm": ("population", "signed_count"),
    "sp.pop.totl.fe.zs": ("age_sex", "pct"),
    "sp.pop.0014.to.zs": ("age_sex", "pct"),
    "sp.pop.1564.to.zs": ("age_sex", "pct"),
    "sp.pop.65up.to.zs": ("age_sex", "pct"),
    "sp.pop.dpnd": ("age_sex", "ratio"),
    "sp.dyn.le00.in": ("health", "years"),
    "sp.dyn.le00.fe.in": ("health", "years"),
    "sp.dyn.le00.ma.in": ("health", "years"),
    "sp.dyn.tfrt.in": ("health", "births"),
    "sp.dyn.cbrt.in": ("health", "per1000"),
    "sp.dyn.cdrt.in": ("health", "per1000"),
    "sp.dyn.imrt.in": ("health", "per1000"),
    "sh.dyn.mort": ("health", "per1000"),
    "sh.sta.mmrt": ("health", "per100k"),
    "se.adt.litr.zs": ("education", "pct"),
    "se.adt.litr.fe.zs": ("education", "pct"),
    "se.adt.litr.ma.zs": ("education", "pct"),
    "se.sec.enrr": ("education", "pct"),
    "sl.tlf.cact.fe.zs": ("work_income", "pct"),
    "sl.tlf.cact.ma.zs": ("work_income", "pct"),
    "sl.uem.totl.zs": ("work_income", "pct"),
    "ny.gdp.pcap.cd": ("work_income", "usd"),
    "ny.gnp.pcap.pp.cd": ("work_income", "intl_usd"),
    "si.pov.gini": ("work_income", "index"),
    "eg.elc.accs.zs": ("living", "pct"),
}
CATEGORIES = ["population", "age_sex", "health", "education", "work_income", "living"]
HEADLINE = ["sp.pop.totl", "sp.pop.totl.fe.zs", "sp.urb.totl.in.zs", "sp.dyn.le00.in", "se.adt.litr.zs",
            "sp.dyn.tfrt.in", "ny.gdp.pcap.cd", "sl.uem.totl.zs"]
HIGHER_IS_WORSE = {"sp.dyn.imrt.in", "sh.dyn.mort", "sh.sta.mmrt", "sl.uem.totl.zs", "si.pov.gini", "sp.dyn.cdrt.in"}


def key(code: str) -> str:
    """i18n key for an indicator name."""
    return "ind_" + code.replace(".", "_")


def fmt(value, code: str) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "–"
    unit = INDICATORS[code][1]
    v = float(value)
    if unit == "count":
        for div, suf in ((1e9, " bn"), (1e6, " mn"), (1e3, " k")):
            if abs(v) >= div:
                return f"{v / div:,.2f}{suf}"
        return f"{v:,.0f}"
    if unit == "signed_count":
        return f"{v:+,.0f}"
    if unit == "pct":
        return f"{v:.1f}%"
    if unit in ("usd", "intl_usd"):
        return f"${v:,.0f}"
    if unit == "years":
        return f"{v:.1f}"
    if unit == "density":
        return f"{v:,.0f}"
    if unit in ("births", "ratio", "index"):
        return f"{v:.1f}" if unit != "births" else f"{v:.2f}"
    return f"{v:,.1f}"


@dataclass
class World:
    wide: pd.DataFrame          # iso3, year, <indicator columns>
    places: pd.DataFrame        # iso3, name, kind, region, subregion
    meta: dict

    @property
    def countries(self) -> pd.DataFrame:
        return self.places[self.places["kind"] == "country"]

    @property
    def aggregates(self) -> pd.DataFrame:
        return self.places[self.places["kind"] == "aggregate"]

    def name(self, iso3: str) -> str:
        m = self.places.loc[self.places["iso3"] == iso3, "name"]
        return m.iloc[0] if len(m) else iso3

    @property
    def last_year(self) -> int:
        return int(self.wide["year"].max())

    def latest(self, iso3: str, code: str, up_to: Optional[int] = None) -> tuple[Optional[float], Optional[int]]:
        d = self.wide.loc[self.wide["iso3"] == iso3, ["year", code]].dropna()
        if up_to is not None:
            d = d[d["year"] <= up_to]
        if d.empty:
            return None, None
        row = d.iloc[d["year"].values.argmax()]
        return float(row[code]), int(row["year"])

    def series(self, iso3s: list[str], code: str, start: int = 1960) -> pd.DataFrame:
        d = self.wide.loc[self.wide["iso3"].isin(iso3s) & (self.wide["year"] >= start), ["iso3", "year", code]]
        d = d.dropna().copy()
        d["name"] = d["iso3"].map(dict(zip(self.places["iso3"], self.places["name"])))
        return d

    def snapshot(self, code: str, year: int, latest_within: int = 0) -> pd.DataFrame:
        """Value per country for `year`; with latest_within=N, falls back to the latest value up to N years older."""
        d = self.wide.loc[(self.wide["year"] <= year) & (self.wide["year"] >= year - latest_within),
                          ["iso3", "year", code]].dropna()
        d = d.sort_values("year").groupby("iso3").tail(1)
        d = d.merge(self.countries, on="iso3")
        return d.rename(columns={code: "value"}).reset_index(drop=True)

    def coverage(self, code: str) -> tuple[int, int, int]:
        d = self.wide[["iso3", "year", code]].dropna()
        d = d[d["iso3"].isin(self.countries["iso3"])]
        return int(d["year"].min()), int(d["year"].max()), int(d["iso3"].nunique())


def load(folder: Path = DATA) -> World:
    wide = pd.read_csv(folder / "indicators.csv.gz")
    places = pd.read_csv(folder / "places.csv", keep_default_na=False)
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    for code in INDICATORS:
        if code not in wide:
            wide[code] = np.nan
    wide["year"] = wide["year"].astype(int)
    return World(wide, places, meta)
