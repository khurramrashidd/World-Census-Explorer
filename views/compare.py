import pandas as pd
import streamlit as st

from core import report, ui, viz, world

t = ui.t


def render():
    st.title("📈 " + t("compare_title"))
    st.caption(t("compare_intro"))
    w = ui.world_data()
    options = list(w.countries.sort_values("name")["iso3"]) + list(w.aggregates.sort_values("name")["iso3"])
    picks = ui.choice("multiselect", t("choose_places"), options, "compare_isos",
                      default=["IND", "CHN", "USA", "BRA", "WLD"], format_func=w.name, max_selections=5)
    code = ui.choice("selectbox", t("indicator"), list(world.INDICATORS), "compare_code",
                     default="sp.dyn.le00.in", format_func=ui.ind_label)
    if not picks:
        st.info(t("pick_one"))
        return
    first, last, n = w.coverage(code)
    start = st.slider(t("from_year"), 1960, w.last_year, max(1960, first), key="compare_start")
    s = w.series(picks, code, start)
    if s.empty:
        st.info(t("no_data"))
        return
    st.plotly_chart(viz.lines(s, code, ui.ind_label(code), ""))
    st.caption("🗓️ " + t("coverage_note", first=first, last=last, n=n))

    rows = []
    for iso in picks:
        v, y = w.latest(iso, code)
        rows.append({t("place"): w.name(iso), t("value"): world.fmt(v, code), t("year"): y or "–", "_v": v})
    tab = pd.DataFrame(rows)
    a, b = st.columns([2, 3])
    with a:
        st.dataframe(tab.drop(columns="_v"), hide_index=True)
    with b:
        ok = tab.dropna(subset=["_v"])
        st.plotly_chart(viz.compare_bars(list(ok[t("place")]), list(ok["_v"]), t("latest_values")), key="cmp_bar")
    st.download_button("📊 " + t("dl_csv"), report.country_csv(w, picks), "compare_all_indicators.csv", "text/csv")


render()
