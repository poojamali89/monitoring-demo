import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from utils.ui_helpers import page_setup, status_badge, severity_badge, expiry_badge
from utils.mock_data import (
    APPLICATIONS, DATABASES, DevOps_PIPELINES, SERVICE_PLANS,
    BACKGROUND_PROCESSES, ACTIVE_ALERTS, DATA_SOURCES, SECRETS,
)

page_setup("KPI app Status", "📊")

st.markdown("## 📊 KPIs Status")
st.caption("Platform health at a glance — all services, pipelines, databases and secrets")

# ── Top-level KPI metrics ──────────────────────────────────────────────────────
apps_red    = sum(1 for a in APPLICATIONS      if a["status"] == "Red")
apps_yellow = sum(1 for a in APPLICATIONS      if a["status"] == "Yellow")
dbs_red     = sum(1 for d in DATABASES         if d["status"] == "Red")
pipes_red   = sum(1 for p in DevOps_PIPELINES  if p["status"] == "Red")
alerts_crit = sum(1 for a in ACTIVE_ALERTS     if a["severity"] == "Critical")
secrets_exp = sum(1 for s in SECRETS           if s["status"] in ("expired", "expiring_one_week"))

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("🔴 Apps Down",         apps_red,    delta=f"+{apps_yellow} degraded" if apps_yellow else "0 degraded")
c2.metric("🗄️ DB Issues",         dbs_red,     delta="databases in error")
c3.metric("🚀 Pipeline Failures", pipes_red,   delta="failed pipelines")
c4.metric("🚨 Critical Alerts",   alerts_crit, delta=f"{len(ACTIVE_ALERTS)} total active")
c5.metric("📡 Data Sources",      len(DATA_SOURCES), delta="monitored")
c6.metric("🔑 Secrets Expiring",  secrets_exp, delta="critical attention needed" if secrets_exp > 0 else "all ok")

st.markdown("---")

STATUS_BADGE_MAP = {
    "Green":  '<span style="background:#28a745;color:#fff;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">HEALTHY ✓</span>',
    "Yellow": '<span style="background:#ffc107;color:#000;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">DEGRADED ⚠</span>',
    "Red":    '<span style="background:#dc3545;color:#fff;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">UNHEALTHY ✕</span>',
    "Grey":   '<span style="background:#adb5bd;color:#fff;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:600">UNKNOWN</span>',
}

# ── Detailed tabs ──────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "🖥️ Applications",
    "🗄️ SQL Databases",
    "🚀 DevOps Pipelines",
    "🔑 Secrets",
    "📋 Service Plans",
    "⚙️ Background Processes",
    "🚨 Active Alerts",
    "📡 Data Sources",
])

# ── Tab 1: Applications ────────────────────────────────────────────────────────
with tab1:
    st.markdown("#### Applications")
    app_html = """
    <style>
      .app-table { width:100%; border-collapse:collapse; font-size:14px; }
      .app-table th { background:#f8f9fa; padding:9px 14px; border-bottom:2px solid #dee2e6;
                      text-align:left; color:#495057; font-weight:600; }
      .app-table td { padding:9px 14px; border-bottom:1px solid #dee2e6; vertical-align:middle; }
      .app-table tr:hover td { background:#f8f9fa; }
    </style>
    <table class="app-table">
      <thead><tr><th>Application</th><th>Type</th><th>Used By</th><th>Status</th><th>Description</th></tr></thead>
      <tbody>
    """
    for a in APPLICATIONS:
        s = a["status"]
        rc = "row-red" if s=="Red" else "row-yellow" if s=="Yellow" else ""
        badge = STATUS_BADGE_MAP.get(s, STATUS_BADGE_MAP["Grey"])
        app_html += f"""
        <tr class="{rc}">
          <td><strong>{a['applicationName']}</strong></td>
          <td>{a['type']}</td>
          <td>{a['used_by']}</td>
          <td>{badge}</td>
          <td style="color:#6c757d;font-size:13px">{a['description']}</td>
        </tr>"""
    app_html += "</tbody></table>"
    st.html(app_html)

# ── Tab 2: SQL Databases ───────────────────────────────────────────────────────
with tab2:
    st.markdown("#### SQL Databases")
    db_html = """
    <table class="app-table">
      <thead><tr><th>Database</th><th>Type</th><th>Used By</th><th>Storage %</th><th>Errors</th><th>Status</th></tr></thead>
      <tbody>
    """
    for d in DATABASES:
        s = d["status"]
        rc = "row-red" if s=="Red" else "row-yellow" if s=="Yellow" else ""
        badge = STATUS_BADGE_MAP.get(s, STATUS_BADGE_MAP["Grey"])
        storage_color = "#dc3545" if d["storagePercent"] > 85 else "#ffc107" if d["storagePercent"] > 70 else "#28a745"
        db_html += f"""
        <tr class="{rc}">
          <td><strong>{d['databaseName']}</strong></td>
          <td>{d['type']}</td>
          <td>{d['used_by']}</td>
          <td><span style="color:{storage_color};font-weight:600">{d['storagePercent']}%</span></td>
          <td>{'<span style="color:#dc3545;font-weight:600">' + str(d['databaseErrorsCount']) + '</span>' if d['databaseErrorsCount'] > 0 else '<span style="color:#28a745">0</span>'}</td>
          <td>{badge}</td>
        </tr>"""
    db_html += "</tbody></table>"
    st.html(db_html)

# ── Tab 3: DevOps Pipelines ────────────────────────────────────────────────────
with tab3:
    st.markdown("#### DevOps Pipelines")
    pipe_html = """
    <table class="app-table">
      <thead><tr><th>Pipeline</th><th>Overall</th><th>Process</th><th>Quality</th><th>Last Run</th></tr></thead>
      <tbody>
    """
    for p in DevOps_PIPELINES:
        s = p["status"]
        rc = "row-red" if s=="Red" else "row-yellow" if s=="Yellow" else ""
        pipe_html += f"""
        <tr class="{rc}">
          <td><strong>{p['pipelineName']}</strong></td>
          <td>{STATUS_BADGE_MAP.get(s, STATUS_BADGE_MAP['Grey'])}</td>
          <td>{STATUS_BADGE_MAP.get(p['statusProcess'], STATUS_BADGE_MAP['Grey'])}</td>
          <td>{STATUS_BADGE_MAP.get(p['statusQuality'], STATUS_BADGE_MAP['Grey'])}</td>
          <td style="color:#6c757d;font-size:13px">{p['lastRun']}</td>
        </tr>"""
    pipe_html += "</tbody></table>"
    st.html(pipe_html)

# ── Tab 4: Secrets ─────────────────────────────────────────────────────────────
with tab4:
    st.markdown("#### Secrets Management")
    EXPIRY_BADGE_MAP = {
        "expired":            '<span style="background:#dc3545;color:#fff;padding:2px 8px;border-radius:4px;font-size:12px">Expired</span>',
        "expiring_one_week":  '<span style="background:#dc3545;color:#fff;padding:2px 8px;border-radius:4px;font-size:12px">Expires &lt;7 days</span>',
        "expiring_two_weeks": '<span style="background:#ffc107;color:#000;padding:2px 8px;border-radius:4px;font-size:12px">Expires &lt;15 days</span>',
        "expiring_one_month": '<span style="background:#ffc107;color:#000;padding:2px 8px;border-radius:4px;font-size:12px">Expires &lt;30 days</span>',
        "valid":              '<span style="background:#28a745;color:#fff;padding:2px 8px;border-radius:4px;font-size:12px">Valid ✓</span>',
    }
    sec_html = """
    <table class="app-table">
      <thead><tr><th>Expiry Status</th><th>Secret</th><th>Application</th><th>Vault</th><th>Expiry Date</th><th>Days</th></tr></thead>
      <tbody>
    """
    for s in sorted(SECRETS, key=lambda x: x["daysUntilExpiry"]):
        status = s["status"]
        rc = "row-red" if status in ("expired", "expiring_one_week") else "row-yellow" if status in ("expiring_two_weeks", "expiring_one_month") else ""
        days_color = "#dc3545" if s["daysUntilExpiry"] <= 7 else "#ffc107" if s["daysUntilExpiry"] <= 30 else "#28a745"
        days_str = str(s["daysUntilExpiry"])
        sec_html += f"""
        <tr class="{rc}">
          <td>{EXPIRY_BADGE_MAP.get(status, status)}</td>
          <td><strong>{s['name']}</strong></td>
          <td>{s['application']}</td>
          <td><code>{s['vault']}</code></td>
          <td style="color:#6c757d">{s['expiryDate']}</td>
          <td style="color:{days_color};font-weight:600">{days_str}</td>
        </tr>"""
    sec_html += "</tbody></table>"
    st.html(sec_html)

# ── Tab 5: Service Plans ───────────────────────────────────────────────────────
with tab5:
    st.markdown("#### App Service Plans")
    sp_html = """
    <table class="app-table">
      <thead><tr><th>Plan Name</th><th>Type</th><th>Used By</th><th>Status</th></tr></thead>
      <tbody>
    """
    for p in SERVICE_PLANS:
        s = p["status"]
        rc = "row-red" if s=="Red" else "row-yellow" if s=="Yellow" else ""
        sp_html += f"""
        <tr class="{rc}">
          <td><strong>{p['appServicePlanName']}</strong></td>
          <td>{p['type']}</td>
          <td>{p['used_by']}</td>
          <td>{STATUS_BADGE_MAP.get(s, STATUS_BADGE_MAP['Grey'])}</td>
        </tr>"""
    sp_html += "</tbody></table>"
    st.html(sp_html)

# ── Tab 6: Background Processes ───────────────────────────────────────────────
with tab6:
    st.markdown("#### Background Processes")
    bp_html = """
    <table class="app-table">
      <thead><tr><th>Process</th><th>Schedule</th><th>Last Run</th><th>Used By</th><th>Status</th></tr></thead>
      <tbody>
    """
    for p in BACKGROUND_PROCESSES:
        s = p["status"]
        rc = "row-red" if s=="Red" else "row-yellow" if s=="Yellow" else ""
        bp_html += f"""
        <tr class="{rc}">
          <td><strong>{p['name']}</strong></td>
          <td>{p['schedule']}</td>
          <td style="color:#6c757d">{p['lastRun']}</td>
          <td>{p['used_by']}</td>
          <td>{STATUS_BADGE_MAP.get(s, STATUS_BADGE_MAP['Grey'])}</td>
        </tr>"""
    bp_html += "</tbody></table>"
    st.html(bp_html)

# ── Tab 7: Active Alerts ───────────────────────────────────────────────────────
with tab7:
    st.markdown("#### Active Alerts")
    SEVERITY_BADGE_MAP = {
        "Critical": '<span style="background:#dc3545;color:#fff;padding:2px 8px;border-radius:4px;font-size:12px;font-weight:600">Critical</span>',
        "High":     '<span style="background:#fd7e14;color:#fff;padding:2px 8px;border-radius:4px;font-size:12px;font-weight:600">High</span>',
        "Medium":   '<span style="background:#ffc107;color:#000;padding:2px 8px;border-radius:4px;font-size:12px;font-weight:600">Medium</span>',
        "Low":      '<span style="background:#0dcaf0;color:#000;padding:2px 8px;border-radius:4px;font-size:12px;font-weight:600">Low</span>',
    }
    al_html = """
    <table class="app-table">
      <thead><tr><th>Service</th><th>Alert</th><th>Severity</th><th>Used By</th><th>Since</th></tr></thead>
      <tbody>
    """
    for a in ACTIVE_ALERTS:
        sev = a["severity"]
        rc = "row-red" if sev == "Critical" else "row-yellow" if sev == "High" else ""
        al_html += f"""
        <tr class="{rc}">
          <td><strong>{a['serviceName']}</strong></td>
          <td>{a['alertName']}</td>
          <td>{SEVERITY_BADGE_MAP.get(sev, sev)}</td>
          <td>{a['used_by']}</td>
          <td style="color:#6c757d;font-size:13px">{a['startDateTime']}</td>
        </tr>"""
    al_html += "</tbody></table>"
    st.html(al_html)

# ── Tab 8: Data Sources ────────────────────────────────────────────────────────
with tab8:
    st.markdown("#### Data Sources")
    ds_html = """
    <table class="app-table">
      <thead><tr><th>Name</th><th>Type</th><th>Used By</th><th>Status</th></tr></thead>
      <tbody>
    """
    for d in DATA_SOURCES:
        s = d["status"]
        rc = "row-red" if s=="Red" else "row-yellow" if s=="Yellow" else ""
        ds_html += f"""
        <tr class="{rc}">
          <td><strong>{d['name']}</strong></td>
          <td>{d['type']}</td>
          <td>{d['used_by']}</td>
          <td>{STATUS_BADGE_MAP.get(s, STATUS_BADGE_MAP['Grey'])}</td>
        </tr>"""
    ds_html += "</tbody></table>"
    st.html(ds_html)
