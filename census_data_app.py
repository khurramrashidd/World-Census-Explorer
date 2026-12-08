"""World Census Explorer - country, India 2011 and US 1994 census data, by Ibtidaa Tech.

Entry point for Streamlit (file name kept so the existing deployment keeps working):
    streamlit run census_data_app.py
"""
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="World Census Explorer · Ibtidaa Tech",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={
        "About": "World Census Explorer by Ibtidaa Tech — From Beginning to Impact. https://ibtidaatech.com",
        "Report a bug": "mailto:ibtidaatech@gmail.com",
    },
)

from core import branding, ui  # noqa: E402  (after set_page_config)

LOGO = Path(__file__).resolve().parent / "assets" / "logo.png"
if LOGO.exists():
    st.logo(str(LOGO), link=branding.COMPANY_SITE, size="large")

ui.inject_css()

t = ui.t
pages = [
    st.Page("views/home.py", title=t("nav_home"), icon="🏠", url_path="home", default=True),
    st.Page("views/country.py", title=t("nav_country"), icon="🏳️", url_path="country"),
    st.Page("views/compare.py", title=t("nav_compare"), icon="📈", url_path="compare"),
    st.Page("views/world_map.py", title=t("nav_map"), icon="🗺️", url_path="world_map"),
    st.Page("views/india.py", title=t("nav_india"), icon="🇮🇳", url_path="india"),
    st.Page("views/us1994.py", title=t("nav_us"), icon="🇺🇸", url_path="us1994"),
    st.Page("views/about.py", title=t("nav_about"), icon="ℹ️", url_path="about"),
]
nav = st.navigation(pages, position="sidebar")

ui.sidebar_controls()
st.sidebar.divider()
st.sidebar.markdown(f"**🌦️ {t('weather_title')}**")
card_slot = st.sidebar.container()          # drawn after the controls so it never lags a click
location_box = st.sidebar.expander("📍 " + t("location"), expanded=False)
ui.location_controls(location_box)
with card_slot:
    ui.weather_card(full=False)

ui.header()
nav.run()
ui.footer()
