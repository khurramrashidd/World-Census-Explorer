import streamlit as st

from core import report, ui, us, viz

t = ui.t

BY = ["education", "occupation", "workclass", "marital_status", "relationship", "race", "gender"]


def render():
    st.title("🇺🇸 " + t("us_title"))
    st.caption(t("us_intro"))
    st.warning("🗓️ " + t("us_year_disclaimer"))
    df = ui.us_data()

    with st.expander("🔍 " + t("filters"), expanded=True):
        a, b, c = st.columns(3)
        ages = a.slider(t("us_age"), 17, 90, (17, 90), key="us_age")
        hours = a.slider(t("us_hours"), 1, 99, (1, 99), key="us_hours")
        gender = b.multiselect(t("us_gender"), sorted(df["gender"].unique()), key="us_gender")
        race = b.multiselect(t("us_race"), sorted(df["race"].unique()), key="us_race")
        edu = c.multiselect(t("us_education"), [e for e in us.EDUCATION_ORDER if e in set(df["education"])],
                            key="us_edu")
        work = c.multiselect(t("us_workclass"), sorted(df["workclass"].unique()), key="us_work")
    f = df[df["age"].between(*ages) & df["hours_per_week"].between(*hours)]
    for col, sel in (("gender", gender), ("race", race), ("education", edu), ("workclass", work)):
        if sel:
            f = f[f[col].isin(sel)]
    if f.empty:
        st.info(t("no_rows"))
        return

    ui.stat_cards([(t("people_in_sample"), f"{len(f):,}", 1994),
                   (t("us_high_share"), ui.pct(f["high_income"].mean(), 1), 1994),
                   (t("us_median_age"), f"{f['age'].median():.0f}", 1994),
                   (t("us_median_hours"), f"{f['hours_per_week'].median():.0f}", 1994)])

    by = ui.choice("selectbox", t("us_group_by"), BY, "us_by", default="education", format_func=lambda c: t("us_" + c))
    st.plotly_chart(viz.share_bars(us.share_high(f, by), by, t("us_share_by", by=t("us_" + by)), t("us_high_share")),
                    key="us_share")
    labels = {"age": t("us_age"), "hours_per_week": t("us_hours"), "income": t("us_income"), "gender": t("us_gender")}
    l, r = st.columns(2)
    with l:
        st.plotly_chart(viz.histogram(f, "age", "income", t("us_age_by_income"), labels), key="us_hist")
    with r:
        st.plotly_chart(viz.box(f, "gender", "hours_per_week", "income", t("us_hours_by"), labels), key="us_box")
    st.caption("⚖️ " + t("us_bias_note"))
    st.download_button("📊 " + t("dl_csv"), report.table_csv(f), "us_1994_filtered.csv", "text/csv")


render()
