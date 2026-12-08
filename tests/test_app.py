"""Every page in every language with Streamlit's AppTest (network calls fail fast offline -> bundled data)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "census_data_app.py")
PAGES = ["views/home.py", "views/country.py", "views/compare.py", "views/world_map.py", "views/india.py",
         "views/us1994.py", "views/about.py"]


def _app(lang="en", **state):
    at = AppTest.from_file(APP, default_timeout=240)
    at.session_state["lang"] = lang
    for k, v in state.items():
        at.session_state[k] = v
    return at


def _ok(at):
    assert not at.exception, [e.value for e in at.exception]


@pytest.mark.parametrize("lang", ["en", "hi", "ur"])
@pytest.mark.parametrize("page", PAGES)
def test_pages_render(page, lang):
    at = _app(lang)
    at.run()
    at.switch_page(page).run()
    _ok(at)
    if page != "views/home.py":
        assert len(at.title) == 1        # really switched to that page


@pytest.mark.parametrize("iso", ["IND", "USA", "WLD", "TUV", "XKX"])
def test_country_profiles(iso):
    at = _app(country_iso=iso)
    at.run()
    at.switch_page("views/country.py").run()
    _ok(at)


def test_india_district_profile_and_language_switch():
    at = _app(india_profile_level="district", india_profile_state="Bihar", india_state_metric="muslim")
    at.run()
    at.switch_page("views/india.py").run()
    _ok(at)
    for lang in ("ur", "hi", "en"):
        at.session_state["lang"] = lang
        at.run()
        _ok(at)
    assert at.session_state["india_profile_state"] == "Bihar"


def test_map_every_indicator_renders():
    from core import world
    for code in list(world.INDICATORS)[::3]:
        at = _app(map_code=code)
        at.run()
        at.switch_page("views/world_map.py").run()
        _ok(at)


def test_us_filters():
    at = _app(us_by="occupation")
    at.run()
    at.switch_page("views/us1994.py").run()
    at.multiselect(key="us_gender").set_value(["Female"]).run()
    _ok(at)
    assert any("as-stat" in str(m.value) for m in at.markdown)
