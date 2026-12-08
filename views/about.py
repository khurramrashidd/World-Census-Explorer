import streamlit as st

from core import branding, ui, world

t = ui.t


def render():
    st.title("ℹ️ " + t("about_title"))
    w = ui.world_data()
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.write(t("about_app"))
        st.subheader("🗓️ " + t("years_title"))
        st.markdown("\n".join(f"- {t(f'years_{i}')}" for i in range(1, 5)))

        st.subheader("🔄 " + t("refresh_title"))
        status = ui.live_status(w)
        if status:
            st.success(t("refresh_ok", n=status["updated"], at=status["fetched_at"], year=status["newest_year"]))
        else:
            st.info(t("refresh_bundled", date=w.meta.get("snapshot", "?")))

        st.subheader("📚 " + t("sources_title"))
        st.markdown("\n".join(f"- {t(f'source_{i}')}" for i in range(1, 5)))
        with st.expander(t("indicator_list")):
            rows = []
            for code, (cat, unit) in world.INDICATORS.items():
                first, last, n = w.coverage(code)
                rows.append({t("indicator"): ui.ind_label(code), "code": code.upper(), t("category"): t("cat_" + cat),
                             t("years_col"): f"{first}–{last}", t("countries"): n})
            st.dataframe(rows, hide_index=True)

        st.subheader("🧭 " + t("map_disclaimer_title"))
        st.write(t("boundary_disclaimer"))
        st.subheader("✨ " + t("whats_new"))
        st.markdown("\n".join(f"- {t(f'new_{i}')}" for i in range(1, 7)))
        st.subheader("🔒 " + t("privacy_t"))
        st.write(t("privacy_b"))
        st.caption("📘 " + t("learning_note"))
    with right:
        st.markdown(
            f"""<div class="as-card"><h4>🏢 {branding.COMPANY}</h4>
            <p>{t('about_company')}</p><br>
            <p><b>{t('developer')}:</b> {branding.DEVELOPER}<br>
            <b>{t('contact')}:</b> <a href="mailto:{branding.COMPANY_EMAIL}">{branding.COMPANY_EMAIL}</a><br>
            🌐 <a href="{branding.COMPANY_SITE}" target="_blank">ibtidaatech.com</a><br>
            <b>{t('version')}:</b> {branding.APP_NAME} v{branding.APP_VERSION}<br>
            <b>{t('source_code')}:</b> <a href="{branding.SOURCE_URL}" target="_blank">GitHub</a></p>
            </div>""",
            unsafe_allow_html=True,
        )
        st.write("")
        st.markdown(ui.sdg_badges(branding.CORE_SDGS + branding.SUPPORTING_SDGS), unsafe_allow_html=True)


render()
