import pandas as pd
import streamlit as st

from core import india, report, ui, viz

t = ui.t


def _metric_options():
    return [m for m in india.METRICS]


def render():
    st.title("🇮🇳 " + t("india_title"))
    st.caption(t("india_intro"))
    st.warning("🗓️ " + t("india_year_disclaimer"))
    dist, states, nat = ui.india_tables()

    ui.stat_cards([(ui.metric_label(m), india.fmt(nat[m], m), 2011)
                   for m in ["population", "households", "sex_ratio", "literates", "workers"]])
    st.caption("ℹ️ " + t("literacy_note"))

    tabs = st.tabs(["🏛️ " + t("tab_states"), "📍 " + t("tab_districts"), "🔎 " + t("tab_profile")])

    # ---------------- states
    with tabs[0]:
        m = ui.choice("selectbox", t("measure"), _metric_options(), "india_state_metric", default="literates",
                      format_func=ui.metric_label)
        s = states.sort_values(m, ascending=False)
        st.plotly_chart(viz.rank_bars(s, "state", m, f"{ui.metric_label(m)} · {t('by_state')}",
                                      text=[india.fmt(v, m) for v in s[m]]), key="in_states")
        st.caption(t("national_value", value=india.fmt(nat[m], m)))
        show = s[["state", "districts", "population", m]].copy()
        show[m] = show[m].round(2)
        st.dataframe(show.rename(columns={"state": t("state"), "districts": t("districts"),
                                          "population": ui.metric_label("population"), m: ui.metric_label(m)}),
                     hide_index=True)
        st.download_button("📊 " + t("dl_csv"), report.table_csv(states.round(3)), "india_2011_states.csv", "text/csv")

    # ---------------- districts
    with tabs[1]:
        a, b = st.columns(2)
        state = ui.choice("selectbox", t("state"), sorted(states["state"]), "india_district_state",
                          default="Bihar", container=a)
        m2 = ui.choice("selectbox", t("measure"), _metric_options(), "india_district_metric", default="literates",
                       format_func=ui.metric_label, container=b)
        d = dist[dist["state"] == state].sort_values(m2, ascending=False)
        st.plotly_chart(viz.rank_bars(d, "district", m2, f"{ui.metric_label(m2)} · {state}",
                                      text=[india.fmt(v, m2) for v in d[m2]]), key="in_dist")
        st.caption(t("state_value", state=state,
                     value=india.fmt(states.set_index("state").loc[state, m2], m2),
                     national=india.fmt(nat[m2], m2)))
        st.download_button("📊 " + t("dl_csv"), report.table_csv(d.round(3)),
                           f"india_2011_{state.replace(' ', '_')}_districts.csv", "text/csv")

    # ---------------- profile
    with tabs[2]:
        level = ui.choice("radio", t("profile_of"), ["state", "district"], "india_profile_level", horizontal=True,
                          format_func=lambda x: t("state") if x == "state" else t("district"))
        a, b = st.columns(2)
        st_name = ui.choice("selectbox", t("state"), sorted(states["state"]), "india_profile_state",
                            default="Maharashtra", container=a)
        if level == "district":
            opts = sorted(dist.loc[dist["state"] == st_name, "district"])
            dname = ui.choice("selectbox", t("district"), opts, f"india_profile_district_{st_name}", container=b)
            area = dist[(dist["state"] == st_name) & (dist["district"] == dname)].iloc[0]
            title = f"{dname}, {st_name}"
        else:
            area = states.set_index("state").loc[st_name]
            title = st_name
        st.subheader(title)
        ui.stat_cards([(ui.metric_label(m), india.fmt(area[m], m), f"{t('india')}: {india.fmt(nat[m], m)}")
                       for m in ["population", "sex_ratio", "literates", "workers", "electricity"]])
        p1, p2 = st.columns(2)
        hh = [m for m, v in india.METRICS.items() if v[3] == "households"]
        with p1:
            st.plotly_chart(viz.profile_bars([ui.metric_label(m) for m in hh], [area[m] for m in hh],
                                             [nat[m] for m in hh], title, t("india"), t("amenities_title")),
                            key="in_hh")
        with p2:
            rel = [m for m, v in india.METRICS.items() if v[3] == "religion"]
            st.plotly_chart(viz.composition([ui.metric_label(m) for m in rel], [area[m] for m in rel],
                                            t("religion_title")), key="in_rel")
            soc = [m for m, v in india.METRICS.items() if v[3] in ("social", "education", "work")]
            st.plotly_chart(viz.profile_bars([ui.metric_label(m) for m in soc], [area[m] for m in soc],
                                             [nat[m] for m in soc], title, t("india"), t("social_title")),
                            key="in_soc")
        table = pd.DataFrame(report.india_rows(area, nat, ui.metric_label),
                             columns=[t("measure"), title, t("india")])
        st.dataframe(table, hide_index=True)

        en = lambda m: ui.i18n.translate("in_" + m, "en")  # noqa: E731
        store = st.session_state.setdefault("_india_reports", {})
        key = (title, ui.lang())
        if store.get("key") != key:
            store.clear()
            store.update(key=key, pdf=report.india_pdf(title, area, nat, en),
                         html=report.india_html(title, area, nat, ui.metric_label, ui.lang(), t))
        slug = title.replace(", ", "_").replace(" ", "_")
        d1, d2 = st.columns(2)
        d1.download_button("📄 " + t("dl_pdf"), store["pdf"], f"census2011_{slug}.pdf", "application/pdf")
        d2.download_button("🌐 " + t("dl_html"), store["html"], f"census2011_{slug}.html", "text/html")
    st.caption(t("india_note"))


render()
