"""Rebuild data/world/ from the World Bank WDI mirror on GitHub (run occasionally, not by the app).

    python tools/build_world_data.py            # downloads from GitHub
    python tools/build_world_data.py <folder>   # or reads <folder>/<code>.csv files

The app itself also tries the live World Bank API daily and falls back to this bundled snapshot.
"""
from __future__ import annotations

import io
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "world"
MIRROR = "https://raw.githubusercontent.com/datasets/world-development-indicators/main/indicators/{}/data.csv"
COUNTRY_CODES = "https://raw.githubusercontent.com/datasets/country-codes/main/data/country-codes.csv"

INDICATORS = [
    ("sp.pop.totl", "population"), ("sp.pop.grow", "population"), ("en.pop.dnst", "population"),
    ("sp.urb.totl.in.zs", "population"), ("sm.pop.netm", "population"),
    ("sp.pop.totl.fe.zs", "age_sex"), ("sp.pop.0014.to.zs", "age_sex"), ("sp.pop.1564.to.zs", "age_sex"),
    ("sp.pop.65up.to.zs", "age_sex"), ("sp.pop.dpnd", "age_sex"),
    ("sp.dyn.le00.in", "health"), ("sp.dyn.le00.fe.in", "health"), ("sp.dyn.le00.ma.in", "health"),
    ("sp.dyn.tfrt.in", "health"), ("sp.dyn.cbrt.in", "health"), ("sp.dyn.cdrt.in", "health"),
    ("sp.dyn.imrt.in", "health"), ("sh.dyn.mort", "health"), ("sh.sta.mmrt", "health"),
    ("se.adt.litr.zs", "education"), ("se.adt.litr.fe.zs", "education"), ("se.adt.litr.ma.zs", "education"),
    ("se.sec.enrr", "education"),
    ("sl.tlf.cact.fe.zs", "work_income"), ("sl.tlf.cact.ma.zs", "work_income"), ("sl.uem.totl.zs", "work_income"),
    ("ny.gdp.pcap.cd", "work_income"), ("ny.gnp.pcap.pp.cd", "work_income"), ("si.pov.gini", "work_income"),
    ("eg.elc.accs.zs", "living"),
]
AGGREGATES = {"WLD", "SAS", "EAS", "ECS", "LCN", "MEA", "NAC", "SSF", "HIC", "UMC", "LMC", "LIC", "EUU", "OED", "LDC"}
NON_ISO_COUNTRIES = {"CHI": ("Channel Islands", "Europe", "Northern Europe"), "XKX": ("Kosovo", "Europe", "Southern Europe")}


def _read(src: str) -> pd.DataFrame:
    if src.startswith("http"):
        return pd.read_csv(io.BytesIO(urllib.request.urlopen(src, timeout=60).read()))
    return pd.read_csv(src)


def main(folder: str | None = None) -> None:
    cc = _read(str(Path(folder) / "country-codes.csv") if folder and (Path(folder) / "country-codes.csv").exists()
               else COUNTRY_CODES).set_index("ISO3166-1-Alpha-3")
    frames, names = [], {}
    for code, _ in INDICATORS:
        src = str(Path(folder) / f"{code}.csv") if folder else MIRROR.format(code)
        d = _read(src)
        names.update(dict(zip(d["Country Code"], d["Country Name"])))
        frames.append(d[["Country Code", "Year", "Value"]]
                      .rename(columns={"Country Code": "iso3", "Year": "year", "Value": code})
                      .set_index(["iso3", "year"]))
        print("ok", code, flush=True)
    wide = pd.concat(frames, axis=1).reset_index()

    rows = []
    for code, wb_name in sorted(names.items()):
        if code in NON_ISO_COUNTRIES:
            rows.append((code, *NON_ISO_COUNTRIES[code][:1], "country", *NON_ISO_COUNTRIES[code][1:]))
        elif code in cc.index:
            r = cc.loc[code]
            disp = r["CLDR display name"] if isinstance(r["CLDR display name"], str) else wb_name
            rows.append((code, disp, "country", r["Region Name"], r["Sub-region Name"]))
        elif code in AGGREGATES:
            rows.append((code, wb_name, "aggregate", "", ""))
    places = pd.DataFrame(rows, columns=["iso3", "name", "kind", "region", "subregion"]).sort_values(["kind", "name"])
    wide = wide[wide["iso3"].isin(places["iso3"])].sort_values(["iso3", "year"])
    wide = wide.dropna(how="all", subset=[c for c, _ in INDICATORS])

    OUT.mkdir(parents=True, exist_ok=True)
    wide.to_csv(OUT / "indicators.csv.gz", index=False, float_format="%.6g", compression="gzip")
    places.to_csv(OUT / "places.csv", index=False)
    meta = {"source": "World Bank, World Development Indicators (via github.com/datasets/world-development-indicators)",
            "licence": "CC BY 4.0", "snapshot": date.today().isoformat(),
            "indicators": [{"code": c, "category": k} for c, k in INDICATORS]}
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(places["kind"].value_counts().to_dict(), wide.shape, int(wide["year"].min()), int(wide["year"].max()))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
