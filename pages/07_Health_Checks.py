import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup
from utils.mock_data import DIGICERT_CERTIFICATES, AZURE_CERTIFICATES

page_setup("Certificates", "🔐")

st.markdown("## 🔐 Certificates")
st.caption("SSL/TLS certificate inventory — DigiCert & Azure managed certificates across all applications")

EXPIRY_BADGE = {
    "expiring_one_week":  '<span style="background:#dc3545;color:#fff;padding:3px 10px;border-radius:4px;font-size:12px;font-weight:600">Expires &lt;7 days</span>',
    "expiring_two_weeks": '<span style="background:#ffc107;color:#000;padding:3px 10px;border-radius:4px;font-size:12px;font-weight:600">Expires &lt;15 days</span>',
    "expiring_one_month": '<span style="background:#ffc107;color:#000;padding:3px 10px;border-radius:4px;font-size:12px;font-weight:600">Expires &lt;30 days</span>',
    "valid":              '<span style="background:#28a745;color:#fff;padding:3px 10px;border-radius:4px;font-size:12px;font-weight:600">Valid ✓</span>',
}

TABLE_CSS = """<style>
  .cert-table { width:100%; border-collapse:collapse; font-size:13.5px; }
  .cert-table th { background:#f8f9fa; padding:10px 14px; border-bottom:2px solid #dee2e6; text-align:left; color:#495057; font-weight:600; }
  .cert-table td { padding:9px 14px; border-bottom:1px solid #dee2e6; vertical-align:middle; }
  .cert-table tr:hover td { background:#fafafa; }
  .row-red    td { background:#fff0f0; }
  .row-yellow td { background:#fffbf0; }
  .days-critical { color:#dc3545; font-weight:700; }
  .days-warn     { color:#e67e00; font-weight:700; }
  .days-ok       { color:#28a745; font-weight:600; }
  .pill-auto   { background:#e3f0ff;color:#0d6efd;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600 }
  .pill-manual { background:#f8f9fa;color:#6c757d;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600 }
</style>"""

def _days_html(days):
    if days <= 14:
        return f'<span class="days-critical">{days}d</span>'
    elif days <= 30:
        return f'<span class="days-warn">{days}d</span>'
    else:
        return f'<span class="days-ok">{days}d</span>'

def _row_cls(status):
    return "row-red" if status == "expiring_one_week" else \
           "row-yellow" if status in ("expiring_two_weeks", "expiring_one_month") else ""

# ── Summary KPIs ───────────────────────────────────────────────────────────────
all_certs    = DIGICERT_CERTIFICATES + AZURE_CERTIFICATES
total        = len(all_certs)
critical     = sum(1 for c in all_certs if c["status"] == "expiring_one_week")
warning      = sum(1 for c in all_certs if c["status"] in ("expiring_two_weeks", "expiring_one_month"))
healthy      = sum(1 for c in all_certs if c["status"] == "valid")
critical_certs = [c for c in all_certs if c["status"] == "expiring_one_week"]

if "show_critical_panel" not in st.session_state:
    st.session_state["show_critical_panel"] = False

# CSS: invisible button overlay on the critical metric column
panel_open = st.session_state["show_critical_panel"]
st.markdown(f"""
<style>
  /* Give the 2nd column a stacking context */
  div[data-testid="column"]:nth-child(2) > div:first-child {{
      position: relative;
  }}
  /* Highlight the metric area when panel is open */
  div[data-testid="column"]:nth-child(2) [data-testid="stMetric"] {{
      border: {"2px solid #dc3545" if panel_open else "2px solid transparent"};
      border-radius: 8px;
      padding: 6px;
      cursor: pointer;
      transition: border-color 0.15s;
  }}
  div[data-testid="column"]:nth-child(2) [data-testid="stMetric"]:hover {{
      border-color: #dc3545 !important;
      background: rgba(220,53,69,0.03);
  }}
  /* Make the button invisible and stretch it over the metric */
  div[data-testid="column"]:nth-child(2) div[data-testid="stButton"] {{
      position: absolute;
      top: 0; left: 0; right: 0; bottom: 0;
      z-index: 10;
  }}
  div[data-testid="column"]:nth-child(2) div[data-testid="stButton"] button {{
      width: 100% !important;
      height: 100% !important;
      background: transparent !important;
      border: none !important;
      box-shadow: none !important;
      opacity: 0.001 !important;
      cursor: pointer !important;
  }}
</style>
""", unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Certificates", total)

with k2:
    st.metric("🔴 Critical (<7d)", critical, delta="renew urgently" if critical else None)
    if st.button("critical_overlay", key="btn_critical"):
        st.session_state["show_critical_panel"] = not st.session_state["show_critical_panel"]
        st.rerun()

k3.metric("🟡 Warning (<30d)", warning)
k4.metric("🟢 Healthy",        healthy)

# ── Critical certs panel ───────────────────────────────────────────────────────
if st.session_state["show_critical_panel"] and critical_certs:
    with st.container(border=True):
        st.markdown(
            '<div style="background:#fff0f0;border-left:4px solid #dc3545;padding:10px 16px;'
            'border-radius:6px;margin-bottom:12px">'
            '<span style="color:#dc3545;font-weight:700;font-size:15px">🚨 Certificates Expiring Within 7 Days</span>'
            '<span style="color:#6c757d;font-size:13px;margin-left:12px">Immediate renewal required</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        panel_html = TABLE_CSS + """<table class="cert-table">
  <thead><tr>
    <th>Source</th><th>Application</th><th>Certificate</th>
    <th>Expires</th><th>Days Left</th><th>Auto-Renew</th>
  </tr></thead><tbody>"""
        for c in sorted(critical_certs, key=lambda x: x["daysUntilExpiry"]):
            is_azure = "certName" in c
            source = '<span style="background:#e3f0ff;color:#0d6efd;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600">Azure</span>' if is_azure \
                else '<span style="background:#fff3cd;color:#856404;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600">DigiCert</span>'
            cert_name = c.get("certName", c.get("commonName", ""))
            auto = c.get("autoRenew")
            auto_html = '<span style="background:#e3f0ff;color:#0d6efd;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600">✓ Auto</span>' if auto is True \
                else '<span style="background:#f8f9fa;color:#6c757d;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600">Manual</span>' if auto is False \
                else '<span style="color:#6c757d;font-size:12px">N/A</span>'
            panel_html += f"""<tr class="row-red">
      <td>{source}</td>
      <td><strong>{c['application']}</strong></td>
      <td><code style="font-size:12px">{cert_name}</code></td>
      <td style="color:#dc3545;font-weight:600">{c['expiryDate']}</td>
      <td><span style="color:#dc3545;font-weight:800;font-size:15px">{c['daysUntilExpiry']}d</span></td>
      <td>{auto_html}</td>
    </tr>"""
        panel_html += "</tbody></table>"
        st.html(panel_html)

st.markdown("---")

tab_dc, tab_az = st.tabs(["🏢 DigiCert Certificates", "☁️ Azure Certificates"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — DigiCert
# ══════════════════════════════════════════════════════════════════════════════
with tab_dc:
    st.markdown("### 🏢 DigiCert SSL/TLS Certificates")
    st.caption("Public-facing certificates issued by DigiCert — covering Eclipse, Winshuttle, Mode and VMS domains")

    dc_crit = sum(1 for c in DIGICERT_CERTIFICATES if c["status"] == "expiring_one_week")
    dc_warn = sum(1 for c in DIGICERT_CERTIFICATES if c["status"] in ("expiring_two_weeks", "expiring_one_month"))
    dc_ok   = sum(1 for c in DIGICERT_CERTIFICATES if c["status"] == "valid")

    d1, d2, d3 = st.columns(3)
    d1.metric("Critical <7d",  dc_crit, delta="renew now" if dc_crit else None)
    d2.metric("Warning <30d",  dc_warn)
    d3.metric("Valid",         dc_ok)

    dc_sorted = sorted(DIGICERT_CERTIFICATES, key=lambda x: x["daysUntilExpiry"])

    html = TABLE_CSS + """<table class="cert-table">
  <thead><tr>
    <th>Application</th><th>Common Name</th><th>SAN</th><th>Issuer CA</th>
    <th>Key</th><th>Issued</th><th>Expires</th><th>Days Left</th><th>Status</th><th>Thumbprint</th>
  </tr></thead><tbody>"""
    for c in dc_sorted:
        rc = _row_cls(c["status"])
        html += f"""<tr class="{rc}">
      <td><strong>{c['application']}</strong></td>
      <td><code style="font-size:12px">{c['commonName']}</code></td>
      <td style="font-size:12px;color:#6c757d">{c['san']}</td>
      <td style="font-size:12px;color:#495057">{c['issuer']}</td>
      <td style="font-size:12px">{c['keySize']}-bit · {c['signatureAlg']}</td>
      <td style="color:#6c757d;font-size:12px">{c['issuedDate']}</td>
      <td style="color:#6c757d;font-size:12px">{c['expiryDate']}</td>
      <td>{_days_html(c['daysUntilExpiry'])}</td>
      <td>{EXPIRY_BADGE.get(c['status'], c['status'])}</td>
      <td><code style="font-size:11px;color:#6c757d">{c['thumbprint']}</code></td>
    </tr>"""
    html += "</tbody></table>"
    st.html(html)

    st.markdown("#### Expiry Overview")
    card_cols = st.columns(len(DIGICERT_CERTIFICATES))
    for col, c in zip(card_cols, dc_sorted):
        days = c["daysUntilExpiry"]
        if days <= 14:
            bar_color, bar_pct = "#dc3545", 90
        elif days <= 30:
            bar_color, bar_pct = "#ffc107", 70
        elif days <= 90:
            bar_color, bar_pct = "#fd7e14", 45
        else:
            bar_color, bar_pct = "#28a745", 20
        col.markdown(f"""
        <div style="border:1px solid #dee2e6;border-radius:8px;padding:12px;text-align:center;background:#fff">
          <div style="font-size:11px;font-weight:700;color:#495057;margin-bottom:4px">{c['application']}</div>
          <div style="font-size:10px;color:#6c757d;margin-bottom:6px;word-break:break-all">{c['commonName']}</div>
          <div style="font-size:20px;font-weight:800;color:{bar_color}">{days}d</div>
          <div style="background:#f0f2f6;border-radius:4px;height:6px;margin-top:6px">
            <div style="background:{bar_color};width:{bar_pct}%;height:6px;border-radius:4px"></div>
          </div>
          <div style="font-size:10px;color:#6c757d;margin-top:4px">{c['expiryDate']}</div>
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Azure Certificates
# ══════════════════════════════════════════════════════════════════════════════
with tab_az:
    st.markdown("### ☁️ Azure Managed Certificates")
    st.caption("Certificates managed through Azure — App Service, App Gateway, Front Door and Key Vault for Opralog, Aveva PI, React and UP Tool")

    az_crit = sum(1 for c in AZURE_CERTIFICATES if c["status"] == "expiring_one_week")
    az_warn = sum(1 for c in AZURE_CERTIFICATES if c["status"] in ("expiring_two_weeks", "expiring_one_month"))
    az_ok   = sum(1 for c in AZURE_CERTIFICATES if c["status"] == "valid")

    a1, a2, a3 = st.columns(3)
    a1.metric("Critical <7d",  az_crit, delta="renew now" if az_crit else None)
    a2.metric("Warning <30d",  az_warn)
    a3.metric("Valid",         az_ok)

    az_sorted = sorted(AZURE_CERTIFICATES, key=lambda x: x["daysUntilExpiry"])

    html2 = TABLE_CSS + """<table class="cert-table">
  <thead><tr>
    <th>Application</th><th>Certificate Name</th><th>Azure Resource</th><th>Type</th>
    <th>Issuer</th><th>Issued</th><th>Expires</th><th>Days Left</th><th>Auto-Renew</th><th>Key Vault</th><th>Status</th>
  </tr></thead><tbody>"""
    for c in az_sorted:
        rc = _row_cls(c["status"])
        auto = '<span class="pill-auto">✓ Auto</span>' if c["autoRenew"] else '<span class="pill-manual">Manual</span>'
        html2 += f"""<tr class="{rc}">
      <td><strong>{c['application']}</strong></td>
      <td><code style="font-size:12px">{c['certName']}</code></td>
      <td style="font-size:12px;color:#495057">{c['resource']}</td>
      <td><span style="background:#f0f2f6;padding:2px 7px;border-radius:4px;font-size:11px;color:#495057">{c['type']}</span></td>
      <td style="font-size:12px;color:#6c757d">{c['issuer']}</td>
      <td style="color:#6c757d;font-size:12px">{c['issuedDate']}</td>
      <td style="color:#6c757d;font-size:12px">{c['expiryDate']}</td>
      <td>{_days_html(c['daysUntilExpiry'])}</td>
      <td>{auto}</td>
      <td><code style="font-size:11px;color:#6c757d">{c['keyVault']}</code></td>
      <td>{EXPIRY_BADGE.get(c['status'], c['status'])}</td>
    </tr>"""
    html2 += "</tbody></table>"
    st.html(html2)

    st.markdown("#### Certificates by Type")
    type_counts = {}
    for c in AZURE_CERTIFICATES:
        type_counts[c["type"]] = type_counts.get(c["type"], 0) + 1
    type_colors = {
        "App Service Managed":  "#0d6efd",
        "PFX / App Gateway":    "#6610f2",
        "Key Vault Certificate":"#fd7e14",
        "Front Door Managed":   "#17a2b8",
    }
    tc_cols = st.columns(len(type_counts))
    for col, (t, count) in zip(tc_cols, type_counts.items()):
        color = type_colors.get(t, "#6c757d")
        col.markdown(f"""
        <div style="border-left:4px solid {color};background:#fff;border-radius:6px;padding:14px 16px;box-shadow:0 1px 4px rgba(0,0,0,.06)">
          <div style="font-size:11px;color:#6c757d;font-weight:600;text-transform:uppercase;letter-spacing:.5px">{t}</div>
          <div style="font-size:28px;font-weight:800;color:{color}">{count}</div>
          <div style="font-size:11px;color:#6c757d">certificate{"s" if count>1 else ""}</div>
        </div>""", unsafe_allow_html=True)
