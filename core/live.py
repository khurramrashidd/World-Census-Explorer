"""Optional live refresh from the World Bank API (no key). Falls back to the bundled snapshot.

The API returns JSON: [ {page, pages, ...}, [ {"countryiso3code": "IND", "date": "2024",
"value": 1450935791, ...}, ... ] ]. No Streamlit imports.
"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import pandas as pd
import requests

from .world import INDICATORS, World

API = "https://api.worldbank.org/v2/country/all/indicator/{code}"
TIMEOUT = 15
HEADERS = {"User-Agent": "WorldCensusExplorer/2.0 (Ibtidaa Tech; ibtidaatech@gmail.com)"}


def fetch_indicator(code: str, start: int, end: int, session=None) -> pd.DataFrame:
    get = (session or requests).get
    params = {"format": "json", "per_page": 20000, "date": f"{start}:{end}"}
    r = get(API.format(code=code.upper()), params=params, timeout=TIMEOUT, headers=HEADERS)
    r.raise_for_status()
    payload = r.json()
    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        raise ValueError(f"no data for {code}")
    rows = [(x.get("countryiso3code"), int(x["date"]), x["value"]) for x in payload[1]
            if x.get("value") is not None and x.get("countryiso3code") and str(x.get("date", "")).isdigit()]
    return pd.DataFrame(rows, columns=["iso3", "year", code])


def refresh(world: World, start: int | None = None, end: int | None = None, workers: int = 8) -> tuple[World, dict]:
    """Return (updated World, status). Values from the API replace bundled values for the same country-year."""
    end = end or datetime.now(timezone.utc).year
    start = start or world.last_year - 4
    t0 = time.perf_counter()
    results, failed = {}, []

    def job(code):
        try:
            return code, fetch_indicator(code, start, end)
        except Exception as exc:  # network, HTTP, JSON
            return code, exc

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for code, out in pool.map(job, list(INDICATORS)):
            if isinstance(out, Exception):
                failed.append(code)
            else:
                results[code] = out

    status = {"updated": len(results), "failed": failed, "seconds": round(time.perf_counter() - t0, 1),
              "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "newest_year": world.last_year,
              "changed_values": 0}
    if not results:
        return world, status

    wide = world.wide.set_index(["iso3", "year"])
    keep = set(world.places["iso3"])
    changed = 0
    for code, df in results.items():
        df = df[df["iso3"].isin(keep)].set_index(["iso3", "year"])[code]
        if df.empty:
            continue
        new_index = wide.index.union(df.index)
        wide = wide.reindex(new_index)
        before = wide.loc[df.index, code]
        changed += int((before.isna() | (before - df).abs().gt(1e-9 * (df.abs() + 1))).sum())
        wide.loc[df.index, code] = df.values
    wide = wide.reset_index().sort_values(["iso3", "year"])
    status["changed_values"] = changed
    status["newest_year"] = int(wide.dropna(how="all", subset=list(INDICATORS))["year"].max())
    return World(wide, world.places, dict(world.meta, live=status)), status
