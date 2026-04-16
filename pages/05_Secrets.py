import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup, expiry_badge
from utils.mock_data import SECRETS

page_setup("Secrets Management", "🔑")

st.markdown("## 🔑 Secrets Management")
st.caption("Track credential and secret expiry across all applications and key vaults")

# ── Summary cards ─────────────────────────────────────────────────────────────
expired  = sum(1 for s in SECRETS if s["status"] == "expired")
week     = sum(1 for s in SECRETS if s["status"] == "expiring_one_week")
two_week = sum(1 for s in SECRETS if s["status"] == "expiring_two_weeks")
month    = sum(1 for s in SECRETS if s["status"] == "expiring_one_month")
valid    = sum(1 for s in SECRETS if s["status"] == "valid")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("🔴 Expired",         expired,  delta="Immediate action!" if expired else None)
c2.metric("🔴 Expires < 7 days", week,    delta="Urgent" if week else None)
c3.metric("🟡 Expires < 15 days", two_week)
c4.metric("🟡 Expires < 30 days", month)
c5.metric("🟢 Valid",            valid)

st.markdown("---")

# ── Filter bar ────────────────────────────────────────────────────────────────
col_s, col_f, col_v = st.columns([3, 1, 1])
with col_s:
    search = st.text_input("Search secrets", placeholder="Filter by name or application…", label_visibility="collapsed")
with col_f:
    status_filter = st.selectbox("Status", ["All","expired","expiring_one_week","expiring_two_weeks","expiring_one_month","valid"], label_visibility="collapsed")
with col_v:
    vaults = ["All"] + sorted({s["vault"] for s in SECRETS})
    vault_filter = st.selectbox("Vault", vaults, label_visibility="collapsed")

filtered = [
    s for s in SECRETS
    if (not search or search.lower() in s["name"].lower() or search.lower() in s["application"].lower())
    and (status_filter == "All" or s["status"] == status_filter)
    and (vault_filter == "All" or s["vault"] == vault_filter)
]

# Sort: expired first, then by days until expiry
filtered.sort(key=lambda x: x["daysUntilExpiry"])

st.caption(f"Showing {len(filtered)} of {len(SECRETS)} secrets")

# ── Secrets table (HTML for coloured rows) ────────────────────────────────────
EXPIRY_LABELS = {
    "expired":            ("🔴 Expired",         "#fff0f0"),
    "expiring_one_week":  ("🔴 Expires < 7 days", "#fff0f0"),
    "expiring_two_weeks": ("🟡 Expires < 15 days","#fffbf0"),
    "expiring_one_month": ("🟡 Expires < 30 days","#fffbf0"),
    "valid":              ("🟢 Valid",             "#f0fff4"),
}

table_html = """
<style>
  .sec-table { width:100%;border-collapse:collapse;font-size:14px }
  .sec-table th { background:#f8f9fa;padding:10px 14px;border-bottom:2px solid #dee2e6;
                  text-align:left;color:#495057;font-weight:600 }
  .sec-table td { padding:10px 14px;border-bottom:1px solid #dee2e6;vertical-align:middle }
  .sec-table tr:hover td { filter:brightness(0.97) }
  code { background:#f3f4f6;padding:2px 6px;border-radius:4px;font-size:12px }
</style>
<table class="sec-table">
  <thead>
    <tr>
      <th>Secret Name</th>
      <th>Application</th>
      <th>Vault</th>
      <th>Expiry Date</th>
      <th>Days</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
"""

for s in filtered:
    label, bg = EXPIRY_LABELS.get(s["status"], ("⚪ Unknown", "#fff"))
    days_str = str(s["daysUntilExpiry"]) if s["daysUntilExpiry"] >= 0 else f'<span style="color:#dc3545;font-weight:700">{s["daysUntilExpiry"]}</span>'
    table_html += f"""
    <tr style="background:{bg}">
      <td><code>{s['name']}</code></td>
      <td>{s['application']}</td>
      <td><code>{s['vault']}</code></td>
      <td>{s['expiryDate']}</td>
      <td style="text-align:center">{days_str}</td>
      <td>{label}</td>
    </tr>"""

table_html += "</tbody></table>"
st.html(table_html)
