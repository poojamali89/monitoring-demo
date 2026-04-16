import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup, severity_badge
from utils.mock_data import RCA_REPORTS, APPLICATIONS

page_setup("Root Cause Analysis", "🔍")

st.markdown("## 🔍 Root Cause Analysis")
st.caption("Incident reports — create, view and track resolution of production issues")

# ── Tabs: List / Create ────────────────────────────────────────────────────────
tab_list, tab_create = st.tabs(["📋 All Reports", "➕ Create Report"])

SEV_COLORS = {"Critical": "#dc3545", "High": "#fd7e14", "Medium": "#ffc107", "Low": "#0dcaf0"}
STAT_COLORS = {"Resolved": "#28a745", "In Progress": "#ffc107", "Open": "#dc3545"}

# ── Report list ───────────────────────────────────────────────────────────────
with tab_list:
    col_sf, col_ss = st.columns(2)
    with col_sf:
        sev_f  = st.selectbox("Severity", ["All","Critical","High","Medium","Low"], key="rca_sev")
    with col_ss:
        stat_f = st.selectbox("Status",   ["All","Resolved","In Progress","Open"],  key="rca_stat")

    filtered = [
        r for r in RCA_REPORTS
        if (sev_f  == "All" or r["severity"] == sev_f)
        and (stat_f == "All" or r["status"] == stat_f)
    ]

    st.caption(f"{len(filtered)} report(s)")
    st.markdown("---")

    for rca in filtered:
        sev_c  = SEV_COLORS.get(rca["severity"], "#6c757d")
        stat_c = STAT_COLORS.get(rca["status"],  "#6c757d")
        border = sev_c

        # Card header
        col_hdr, col_status = st.columns([5, 1])
        with col_hdr:
            st.markdown(f"""
            <div style="border-left:4px solid {border};padding:2px 12px;margin-bottom:4px">
              <span style="font-size:17px;font-weight:700">{rca['title']}</span><br>
              <span style="font-size:12px;color:#6c757d">#{rca['id']} &nbsp;|&nbsp; Created: {rca['createdDate']}
              &nbsp;|&nbsp; Affected: {rca['affectedApplications']}</span>
            </div>""", unsafe_allow_html=True)
        with col_status:
            st.markdown(f"""
            <div style="margin-top:6px;text-align:right">
              <span style="background:{sev_c};color:{'#000' if rca['severity']=='Medium' else '#fff'};
                           padding:3px 10px;border-radius:4px;font-size:12px;font-weight:600">{rca['severity']}</span><br><br>
              <span style="background:{stat_c};color:{'#000' if rca['status']=='In Progress' else '#fff'};
                           padding:3px 10px;border-radius:4px;font-size:12px;font-weight:600">{rca['status']}</span>
            </div>""", unsafe_allow_html=True)

        with st.expander("View full report"):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Incident Start:** {rca['incidentStart']}")
                st.markdown(f"**Incident End:** {rca['incidentEnd'] or '— ongoing'}")
            with c2:
                st.markdown(f"**Resolved:** {rca['resolvedDate'] or '— pending'}")
                st.markdown(f"**Recipients:** {rca['recipients']}")

            st.markdown("**Root Cause**")
            st.info(rca["rootCause"])

            st.markdown("**Impact**")
            st.warning(rca["impact"])

            st.markdown("**Resolution**")
            st.success(rca["resolution"])

            st.markdown("**Prevention Actions**")
            st.markdown(rca["preventionActions"])

        st.markdown('<div style="border-top:1px solid #f0f2f6;margin:8px 0 16px 0"></div>',
                    unsafe_allow_html=True)

# ── Create new report ─────────────────────────────────────────────────────────
with tab_create:
    st.markdown("#### New Root Cause Analysis Report")
    with st.form("rca_form"):
        title = st.text_input("Incident Title *", placeholder="e.g. Opralog Login Outage")
        col_sev, col_stat = st.columns(2)
        with col_sev:
            severity = st.selectbox("Severity", ["Critical","High","Medium","Low"])
        with col_stat:
            status = st.selectbox("Status", ["Open","In Progress","Resolved"])

        col_s, col_e = st.columns(2)
        with col_s:
            inc_start = st.text_input("Incident Start", placeholder="2026-04-15 09:00")
        with col_e:
            inc_end = st.text_input("Incident End", placeholder="leave blank if ongoing")

        app_list = [a["applicationName"] for a in APPLICATIONS]
        affected = st.multiselect("Affected Applications *", app_list)
        recipients = st.text_input("Recipients (comma-separated email)", placeholder="team@company.com")

        root_cause = st.text_area("Root Cause *", height=100,
                                   placeholder="Describe the root cause of the incident…")
        impact = st.text_area("Impact", height=80,
                               placeholder="Describe the user / business impact…")
        resolution = st.text_area("Resolution", height=80,
                                   placeholder="Steps taken to resolve the incident…")
        prevention = st.text_area("Prevention Actions", height=80,
                                   placeholder="Actions to prevent recurrence…")

        submitted = st.form_submit_button("💾 Create Report", type="primary")
        if submitted:
            if not title or not affected or not root_cause:
                st.error("Please fill in Title, Affected Applications, and Root Cause.")
            else:
                st.success(f"✅ RCA report **'{title}'** created successfully! (demo — not persisted)")
