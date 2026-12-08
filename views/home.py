import html

import streamlit as st

from core import branding, ui, world

t = ui.t


def render():
    st.markdown(
        f"""<div class="as-hero"><h1>{html.escape(t('home_hero_title'))}</h1>
        <p>{html.escape(t('home_hero_body'))}</p>
        <div style="margin-top:14px">{ui.sdg_badges(branding.CORE_SDGS + branding.SUPPORTING_SDGS)}</div>
        </div>""",
        unsafe_allow_html=True,
    )
    w = ui.world_data()
    _, _, nat = ui.india_tables()
    us = ui.us_data()

    st.subheader("📚 " + t("datasets_title"))
    c1, c2, c3 = st.columns(3)
    pop, y = w.latest("WLD", "sp.pop.totl")
    with c1:
        st.markdown(ui.card("🌍 " + t("ds_world_t"), t("ds_world_b", n=len(w.countries), last=w.last_year)),
                    unsafe_allow_html=True)
        ui.stat_cards([(t("world_population"), world.fmt(pop, "sp.pop.totl"), y)])
        st.page_link("views/country.py", label=t("open_page") + " →")
    with c2:
        st.markdown(ui.card("🇮🇳 " + t("ds_india_t"), t("ds_india_b")), unsafe_allow_html=True)
        ui.stat_cards([(t("india_population_2011"), f"{int(nat['population']):,}", 2011)])
        st.page_link("views/india.py", label=t("open_page") + " →")
    with c3:
        st.markdown(ui.card("🇺🇸 " + t("ds_us_t"), t("ds_us_b")), unsafe_allow_html=True)
        ui.stat_cards([(t("people_in_sample"), f"{len(us):,}", 1994)])
        st.page_link("views/us1994.py", label=t("open_page") + " →")

    st.warning("🗓️ " + t("year_disclaimer"))

    st.write("")
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("🔢 " + t("snapshot_title"))
        shown = [(c, *w.latest("WLD", c)) for c in world.HEADLINE]
        ui.stat_cards([(ui.ind_label(code), world.fmt(v, code), yr) for code, v, yr in shown if v is not None])
        st.caption(t("snapshot_note"))
    with right:
        st.subheader("🌦️ " + t("weather_title"))
        ui.weather_card(full=True)


render()
