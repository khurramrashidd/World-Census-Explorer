"""Data correctness, live refresh fallback, reports and translations."""
import re
from pathlib import Path

import pandas as pd
import pytest
import requests

from core import i18n, india, live, report, us, world

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def w():
    return world.load()


def test_world_snapshot(w):
    assert len(w.countries) == 217 and len(w.aggregates) == 15
    assert w.last_year >= 2025
    v, y = w.latest("IND", "sp.pop.totl")
    assert 1.4e9 < v < 1.6e9 and y >= 2024
    for code in world.INDICATORS:
        first, last, n = w.coverage(code)
        assert n > 100, code
    snap = w.snapshot("se.adt.litr.zs", 2025, latest_within=10)
    assert len(snap) > 100 and snap["year"].between(2015, 2025).all()


def test_india_matches_official_2011(w):
    d = india.load()
    nat = india.national(d)
    assert int(nat["population"]) == india.TOTAL_2011
    assert round(nat["sex_ratio"]) == 943
    expected = {"workers": 39.8, "sc": 16.6, "st": 8.6, "hindu": 79.8, "muslim": 14.2, "electricity": 67.2,
                "latrine": 46.9, "lpg": 28.5, "tap_water": 43.5, "television": 47.2, "internet": 3.1, "phone": 63.2}
    for m, v in expected.items():
        assert round(nat[m], 1) == v, m
    assert round(nat["households"] / 1e6, 1) == 246.7
    st = india.states(d)
    assert len(st) == 35 and st["population"].sum() == india.TOTAL_2011
    assert st.set_index("state").loc["Kerala", "sex_ratio"] > 1000
    assert len(india.districts(d)) == 640


def test_us_1994():
    df = us.load()
    assert len(df) == 32561 and 0.23 < df["high_income"].mean() < 0.25
    g = us.share_high(df, "education")
    assert list(g["education"].astype(str))[:2] == ["Preschool", "1st-4th"]
    assert g.set_index("education").loc["Doctorate", "high"] > 0.6
    assert df["workclass"].notna().all() and (df["workclass"] == "Unknown").sum() == 1836


class _R:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


def test_live_refresh_merges(monkeypatch, w):
    def fake(url, params=None, **kw):
        return _R([{"page": 1}, [{"countryiso3code": "IND", "date": "2026", "value": 1.48e9},
                                 {"countryiso3code": "ZZZ", "date": "2026", "value": 5}]])
    monkeypatch.setattr(requests, "get", fake)
    w2, status = live.refresh(w)
    assert status["updated"] == len(world.INDICATORS) and not status["failed"]
    assert w2.latest("IND", "sp.pop.totl") == (1.48e9, 2026)
    assert "ZZZ" not in set(w2.wide["iso3"])
    assert w.latest("IND", "sp.pop.totl")[1] < 2026   # bundled data untouched


def test_live_refresh_offline(monkeypatch, w):
    def boom(*a, **k):
        raise requests.ConnectionError("offline")
    monkeypatch.setattr(requests, "get", boom)
    w2, status = live.refresh(w)
    assert w2 is w and status["updated"] == 0 and len(status["failed"]) == len(world.INDICATORS)


def test_reports(w):
    en = lambda c: i18n.translate(world.key(c), "en")  # noqa: E731
    assert report.country_pdf(w, "IND", en)[:4] == b"%PDF"
    for lang in i18n.LANGUAGES:
        h = report.country_html(w, "IND", en, lang, lambda k, **kw: i18n.translate(k, lang, **kw)).decode()
        assert ('dir="rtl"' in h) == (lang == "ur") and "2025" in h
    csv = report.country_csv(w, ["IND", "WLD"]).decode("utf-8-sig")
    assert csv.startswith("iso3,name,year")
    d = india.load()
    nat, st = india.national(d), india.states(d).set_index("state")
    m = lambda k: i18n.translate("in_" + k, "en")  # noqa: E731
    assert report.india_pdf("Bihar", st.loc["Bihar"], nat, m)[:4] == b"%PDF"
    assert report.india_html("Bihar", st.loc["Bihar"], nat, m, "hi", lambda k, **kw: i18n.translate(k, "hi", **kw))


def test_formatting():
    assert world.fmt(1.46e9, "sp.pop.totl") == "1.46 bn"
    assert world.fmt(72.234, "sp.dyn.le00.in") == "72.2"
    assert world.fmt(None, "sp.pop.totl") == "–"
    assert india.fmt(1210854977, "population") == "121.09 crore"
    assert india.fmt(942.7, "sex_ratio") == "943"


def test_translations_complete():
    for key, entry in i18n.S.items():
        assert set(entry) == {"en", "hi", "ur"}, key
        en_fields = set(re.findall(r"{(\w+)", entry["en"]))
        for lang in ("hi", "ur"):
            assert entry[lang].strip(), (key, lang)
            assert set(re.findall(r"{(\w+)", entry[lang])) == en_fields, (key, lang)


def test_every_used_key_exists():
    pattern = re.compile(r"""\bt\(\s*["']([a-z0-9_]+)["']""")
    used = set()
    for path in list((ROOT / "views").glob("*.py")) + list((ROOT / "core").glob("*.py")) + [ROOT / "census_data_app.py"]:
        used |= set(pattern.findall(path.read_text(encoding="utf-8")))
    used |= {world.key(c) for c in world.INDICATORS} | {"in_" + m for m in india.METRICS}
    used |= {"cat_" + c for c in world.CATEGORIES}
    used |= {"us_" + c for c in ["education", "occupation", "workclass", "marital_status", "relationship", "race", "gender"]}
    used |= {f"sdg{g}_{s}" for g in (3, 4, 5, 10, 17) for s in "tb"}
    used |= {f"new_{i}" for i in range(1, 7)} | {f"years_{i}" for i in range(1, 5)} | {f"source_{i}" for i in range(1, 5)}
    missing = sorted(k for k in used if k not in i18n.S and not k.endswith("_"))
    assert not missing, missing
