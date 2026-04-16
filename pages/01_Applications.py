import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup, status_badge, status_icon
from utils.mock_data import APPLICATIONS, DATABASES, DevOps_PIPELINES, SECRETS, HEALTH_CHECK_RESULTS

page_setup("Applications", "🖥️")

st.markdown("## 🖥️ Applications")
st.caption("Overview of all registered applications and their health status")

# ── Filter bar ────────────────────────────────────────────────────────────────
col_search, col_filter = st.columns([3, 1])
with col_search:
    search = st.text_input("Search", placeholder="Filter by name or type…", label_visibility="collapsed")
with col_filter:
    status_filter = st.selectbox("Status", ["All", "Green", "Yellow", "Red"], label_visibility="collapsed")

filtered = [
    a for a in APPLICATIONS
    if (not search or search.lower() in a["applicationName"].lower() or search.lower() in a["type"].lower())
    and (status_filter == "All" or a["status"] == status_filter)
]

st.caption(f"Showing {len(filtered)} of {len(APPLICATIONS)} applications")
st.markdown("---")

# ── Application cards (grid) ──────────────────────────────────────────────────
STATUS_BADGE_MAP = {
    "Green":  '<span style="background:#28a745;color:#fff;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">HEALTHY ✓</span>',
    "Yellow": '<span style="background:#ffc107;color:#000;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">DEGRADED ⚠</span>',
    "Red":    '<span style="background:#dc3545;color:#fff;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">UNHEALTHY ✕</span>',
}

cards_html = """
<style>
  .app-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 16px;
  }
  .app-card {
    display: flex;
    flex-direction: column;
    border-radius: 8px;
    padding: 14px 16px;
    background: #fff;
    box-shadow: 0 1px 3px rgba(0,0,0,.08);
    box-sizing: border-box;
  }
  .app-card-name  { font-weight: 700; font-size: 15px; margin-bottom: 4px; color: #212529; }
  .app-card-type  { font-size: 12px; color: #6c757d; margin-bottom: 8px; }
  .app-card-badge { margin-bottom: 8px; }
  .app-card-user  { font-size: 12px; color: #495057; margin-bottom: 4px; }
  .app-card-desc  {
    font-size: 11px; color: #6c757d; margin-top: auto;
    display: -webkit-box; -webkit-line-clamp: 3;
    -webkit-box-orient: vertical; overflow: hidden;
  }
</style>
<div class="app-grid">
"""

for app in filtered:
    s = app["status"]
    border_color = "#28a745" if s == "Green" else "#ffc107" if s == "Yellow" else "#dc3545"
    badge = STATUS_BADGE_MAP.get(s, "")
    cards_html += f"""
  <div class="app-card" style="border:1px solid {border_color};border-left:4px solid {border_color}">
    <div class="app-card-name">{app['applicationName']}</div>
    <div class="app-card-type">{app['type']}</div>
    <div class="app-card-badge">{badge}</div>
    <div class="app-card-user">👥 {app['used_by']}</div>
    <div class="app-card-desc">{app['description']}</div>
  </div>"""

cards_html += "\n</div>"
st.html(cards_html)

st.markdown("---")

# ── Application detail ────────────────────────────────────────────────────────
st.markdown("#### Application Detail")
app_names = [a["applicationName"] for a in APPLICATIONS]
selected = st.selectbox("Select application", app_names)
app = next(a for a in APPLICATIONS if a["applicationName"] == selected)

c1, c2, c3 = st.columns(3)
c1.markdown(f"**Status:** {status_badge(app['status'])}", unsafe_allow_html=True)
c2.markdown(f"**Type:** {app['type']}")
c3.markdown(f"**Used by:** {app['used_by']}")

tab_inf, tab_db, tab_secrets, tab_health = st.tabs(
    ["🏗️ Infrastructure", "🗄️ Databases", "🔑 Secrets", "✅ Health"])

with tab_inf:
    st.markdown(f"Infrastructure dependencies for **{selected}**")
    infra = [
        {"Component": "App Service",        "Type": "Azure App Service", "Status": status_icon(app["status"]), "Region": "West Europe"},
        {"Component": "Application Insights","Type": "Monitoring",        "Status": status_icon("Green"),       "Region": "West Europe"},
        {"Component": "Key Vault",           "Type": "Security",          "Status": status_icon("Green"),       "Region": "West Europe"},
    ]
    st.dataframe(pd.DataFrame(infra), use_container_width=True, hide_index=True)

with tab_db:
    app_dbs = [d for d in DATABASES if selected.lower() in d["used_by"].lower()]
    if app_dbs:
        df = pd.DataFrame(app_dbs)
        df["Status"]  = df["status"].map(status_icon)
        df["Storage"] = df["storagePercent"].map(lambda x: f"{x}%")
        df["Errors"]  = df["databaseErrorsCount"].map(lambda x: f"🔴 {x}" if x > 0 else "✅ 0")
        df = df.rename(columns={"databaseName": "Database", "type": "Type"})
        st.dataframe(df[["Status","Database","Type","Storage","Errors"]], use_container_width=True, hide_index=True)
    else:
        st.info("No databases directly mapped to this application in demo data.")

with tab_secrets:
    app_secrets = [s for s in SECRETS if s["application"] == selected]
    if app_secrets:
        for sec in app_secrets:
            expiry_colors = {"expired": "🔴", "expiring_one_week": "🔴", "expiring_two_weeks": "🟡",
                             "expiring_one_month": "🟡", "valid": "🟢"}
            icon = expiry_colors.get(sec["status"], "⚪")
            st.markdown(f"{icon} **{sec['name']}** — expires `{sec['expiryDate']}` ({sec['daysUntilExpiry']} days) | Vault: `{sec['vault']}`")
    else:
        st.info("No secrets linked to this application in demo data.")

with tab_health:
    hc = next((h for h in HEALTH_CHECK_RESULTS if h["application"] == selected), None)
    if hc:
        h1, h2, h3 = st.columns(3)
        h1.metric("HTTP Status", hc["httpStatus"])
        h2.metric("Response Time", f"{hc['responseTime']} ms" if hc["responseTime"] else "Timeout")
        h3.metric("Last Checked", hc["lastChecked"])
        st.markdown(f"**Endpoint:** `{hc['endpoint']}`   **Status:** {status_badge(hc['status'])}", unsafe_allow_html=True)
    else:
        st.info("No health check data for this application.")
