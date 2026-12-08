import streamlit as st

from core import report, ui, viz, world

t = ui.t


def render():
    st.title("🗺️ " + t("map_title"))
    st.caption(t("map_intro"))
    w = ui.world_data()
    a, b, c = st.columns([2, 1, 1])
    with a:
        code = ui.choice("selectbox", t("indicator"), list(world.INDICATORS), "map_code",
                         default="sp.dyn.le00.in", format_func=ui.ind_label)
    first, last, n = w.coverage(code)
    year = b.slider(t("year"), first, last, last, key=f"map_year_{code}")
    fill = c.slider(t("fill_years"), 0, 10, 5, key="map_fill", help=t("fill_help"))
    snap = w.snapshot(code, year, latest_within=fill)
    if snap.empty:
        st.info(t("no_data"))
        return
    st.caption("🗓️ " + t("map_year_note", n=len(snap), year=year, fill=fill))
    st.plotly_chart(viz.choropleth(snap, f"{ui.ind_label(code)} · {year}", ui.ind_label(code),
                                   reverse=code in world.HIGHER_IS_WORSE))
    st.info("🧭 " + t("boundary_disclaimer"))

    snap = snap.sort_values("value", ascending=False)
    snap["label"] = snap["name"] + " (" + snap["year"].astype(str) + ")"
    l, r = st.columns(2)
    with l:
        top = snap.head(10)
        st.plotly_chart(viz.rank_bars(top, "label", "value", t("top10"),
                                      text=[world.fmt(v, code) for v in top["value"]]), key="m_top")
    with r:
        bot = snap.tail(10).iloc[::-1]
        st.plotly_chart(viz.rank_bars(bot, "label", "value", t("bottom10"), color="#C8423B",
                                      text=[world.fmt(v, code) for v in bot["value"]]), key="m_bot")
    st.plotly_chart(viz.region_box(snap, t("by_region"), ui.ind_label(code)), key="m_region")
    out = snap[["iso3", "name", "region", "subregion", "year", "value"]].rename(columns={"value": code})
    st.download_button("📊 " + t("dl_csv"), report.table_csv(out), f"{code}_{year}.csv", "text/csv")


render()
