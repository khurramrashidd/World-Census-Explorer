import pandas as pd
import streamlit as st

from core import report, ui, viz, world

t = ui.t


def _place_options(w: world.World) -> list[str]:
    return list(w.countries.sort_values("name")["iso3"]) + list(w.aggregates.sort_values("name")["iso3"])


def render():
    st.title("🏳️ " + t("country_title"))
    st.caption(t("country_intro"))
    w = ui.world_data()
    options = _place_options(w)
    iso3 = ui.choice("selectbox", t("choose_place"), options, "country_iso", default="IND",
                     format_func=lambda c: w.name(c) + ("" if c in set(w.countries["iso3"]) else " ◆"))
    name = w.name(iso3)
    st.caption(t("aggregate_note"))

    st.subheader(f"📌 {name}: " + t("latest_values"))
    st.caption("🗓️ " + t("each_value_year"))
    for cat in world.CATEGORIES:
        codes = [c for c, (k, _) in world.INDICATORS.items() if k == cat]
        st.markdown(f"**{t('cat_' + cat)}**")
        items = []
        for code in codes:
            v, y = w.latest(iso3, code)
            items.append((ui.ind_label(code), world.fmt(v, code), y if y else t("no_data")))
        ui.stat_cards(items)

    st.subheader("📈 " + t("trends"))
    a, b = st.columns(2)
    with a:
        s = w.series([iso3], "sp.pop.totl")
        st.plotly_chart(viz.lines(s, "sp.pop.totl", ui.ind_label("sp.pop.totl"), ""), key="c_pop")
    with b:
        rows = []
        for code, nm in (("sp.dyn.le00.fe.in", t("female")), ("sp.dyn.le00.ma.in", t("male"))):
            s = w.series([iso3], code).rename(columns={code: "v"})
            s["name"] = nm
            rows.append(s)
        st.plotly_chart(viz.lines(pd.concat(rows), "v", t("life_expectancy_by_sex"), t("years")), key="c_le")
    c, d = st.columns(2)
    with c:
        age = w.wide.loc[w.wide["iso3"] == iso3, ["year", "sp.pop.0014.to.zs", "sp.pop.1564.to.zs",
                                                   "sp.pop.65up.to.zs"]].dropna()
        st.plotly_chart(viz.stacked_area(age, ["sp.pop.0014.to.zs", "sp.pop.1564.to.zs", "sp.pop.65up.to.zs"],
                                         [t("age_0_14"), t("age_15_64"), t("age_65")], t("age_structure")),
                        key="c_age")
    with d:
        code = ui.choice("selectbox", t("indicator"), list(world.INDICATORS), "country_trend_code",
                         default="sp.urb.totl.in.zs", format_func=ui.ind_label)
        s = w.series([iso3], code)
        if len(s):
            st.plotly_chart(viz.lines(s, code, ui.ind_label(code), ""), key="c_any")
        else:
            st.info(t("no_data"))

    st.subheader("📥 " + t("downloads"))
    en = lambda c: ui.i18n.translate(world.key(c), "en")  # noqa: E731
    store = st.session_state.setdefault("_country_reports", {})
    k = (iso3, ui.lang(), w.meta.get("live", {}).get("fetched_at"))
    if store.get("key") != k:
        store.clear()
        store.update(key=k, pdf=report.country_pdf(w, iso3, en),
                     html=report.country_html(w, iso3, ui.ind_label, ui.lang(), t),
                     csv=report.country_csv(w, [iso3]))
    slug = name.replace(" ", "_")
    d1, d2, d3 = st.columns(3)
    d1.download_button("📄 " + t("dl_pdf"), store["pdf"], f"{slug}_profile.pdf", "application/pdf")
    d2.download_button("🌐 " + t("dl_html"), store["html"], f"{slug}_profile.html", "text/html")
    d3.download_button("📊 " + t("dl_csv"), store["csv"], f"{slug}_all_years.csv", "text/csv")
    st.caption(t("world_note"))


render()
