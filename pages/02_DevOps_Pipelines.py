import streamlit as st
import pandas as pd
import sys, os
from datetime import datetime, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup, status_badge, status_icon
from utils.mock_data import DevOps_PIPELINES

page_setup("DevOps Pipelines", "🚀")

st.markdown("## 🚀 DevOps Pipelines")
st.caption("Overview of all DevOps pipeline process and quality statuses")

# ── Summary metrics ───────────────────────────────────────────────────────────
total   = len(DevOps_PIPELINES)
healthy = sum(1 for p in DevOps_PIPELINES if p["status"] == "Green")
degraded= sum(1 for p in DevOps_PIPELINES if p["status"] == "Yellow")
failed  = sum(1 for p in DevOps_PIPELINES if p["status"] == "Red")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Pipelines", total)
c2.metric("🟢 Healthy",  healthy)
c3.metric("🟡 Degraded", degraded)
c4.metric("🔴 Failed",   failed)

st.markdown("---")

# ── Filter ─────────────────────────────────────────────────────────────────────
col_s, col_f = st.columns([3, 1])
with col_s:
    search = st.text_input("Search pipelines", placeholder="Filter by name…", label_visibility="collapsed")
with col_f:
    sf = st.selectbox("Status filter", ["All","Green","Yellow","Red"], label_visibility="collapsed")

filtered = [
    p for p in DevOps_PIPELINES
    if (not search or search.lower() in p["pipelineName"].lower())
    and (sf == "All" or p["status"] == sf)
]

# ── Main table ─────────────────────────────────────────────────────────────────
def fmt_history_badge(day_statuses: list[str]) -> str:
    icons = {"Green": "🟢", "Yellow": "🟡", "Red": "🔴", "Grey": "⚫"}
    return " ".join(icons.get(s, "⚪") for s in day_statuses)

# Simulate 5-day history for each pipeline
import random
for p in filtered:
    rng = random.Random(hash(p["pipelineId"]))
    days = []
    for _ in range(5):
        w = [7, 1, 1] if p["status"] == "Green" else [2, 3, 2]
        days.append(rng.choices(["Green","Yellow","Red"], weights=w)[0])
    p["_history"] = days

st.markdown(f"#### Pipelines ({len(filtered)})")

table_html = """
<style>
  .DevOps-table { width:100%; border-collapse:collapse; font-size:14px; }
  .DevOps-table th { background:#f8f9fa; padding:10px 14px; border-bottom:2px solid #dee2e6;
                  text-align:left; color:#495057; font-weight:600; }
  .DevOps-table td { padding:10px 14px; border-bottom:1px solid #dee2e6; vertical-align:middle; }
  .DevOps-table tr:hover td { background:#f8f9fa; }
  .row-red td    { background:#fff0f0; }
  .row-yellow td { background:#fffbf0; }
  .b-green  { background:#28a745;color:#fff;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600 }
  .b-yellow { background:#ffc107;color:#000;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600 }
  .b-red    { background:#dc3545;color:#fff;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600 }
  .b-grey   { background:#adb5bd;color:#fff;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600 }
</style>
<table class="DevOps-table">
  <thead>
    <tr>
      <th>Pipeline</th>
      <th>Overall Status</th>
      <th>Process</th>
      <th>Quality</th>
      <th>Last Run</th>
      <th>5-Day History</th>
    </tr>
  </thead>
  <tbody>
"""

def _badge(s):
    cls = {"Green":"b-green","Yellow":"b-yellow","Red":"b-red","Grey":"b-grey"}.get(s,"b-grey")
    label = {"Green":"HEALTHY ✓","Yellow":"DEGRADED ⚠","Red":"FAILED ✕","Grey":"N/A"}.get(s,s)
    return f'<span class="{cls}">{label}</span>'

history_icons = {"Green":"🟢","Yellow":"🟡","Red":"🔴","Grey":"⚫"}

for p in filtered:
    row_cls = "row-red" if p["status"]=="Red" else "row-yellow" if p["status"]=="Yellow" else ""
    hist = " ".join(history_icons.get(s,"⚪") for s in p["_history"])
    table_html += f"""
    <tr class="{row_cls}">
      <td><strong>{p['pipelineName']}</strong></td>
      <td>{_badge(p['status'])}</td>
      <td>{_badge(p['statusProcess'])}</td>
      <td>{_badge(p['statusQuality'])}</td>
      <td style="color:#6c757d;font-size:13px">{p['lastRun']}</td>
      <td style="letter-spacing:2px">{hist}</td>
    </tr>"""

table_html += "</tbody></table>"
st.html(table_html)

# ── Pipeline detail ───────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("#### Pipeline Detail")
pipeline_names = [p["pipelineName"] for p in DevOps_PIPELINES]
sel = st.selectbox("Select pipeline", pipeline_names)
pipe = next(p for p in DevOps_PIPELINES if p["pipelineName"] == sel)

c1, c2, c3 = st.columns(3)
c1.markdown(f"**Overall:** {status_badge(pipe['status'])}", unsafe_allow_html=True)
c2.markdown(f"**Process:** {status_badge(pipe['statusProcess'])}", unsafe_allow_html=True)
c3.markdown(f"**Quality:** {status_badge(pipe['statusQuality'])}", unsafe_allow_html=True)

st.markdown("##### Recent Job Runs")
rng = random.Random(hash(pipe["pipelineId"]) + 1)
job_rows = []
for i in range(8):
    ts_offset = i * 6
    ts = (datetime(2026, 4, 15, 9, 0) - timedelta(hours=ts_offset)).strftime("%Y-%m-%d %H:%M")
    w = [7,1,1] if pipe["status"]=="Green" else [3,3,2]
    status = rng.choices(["Green","Yellow","Red"], weights=w)[0]
    job_rows.append({
        "Run #": f"#{100 - i}",
        "Timestamp": ts,
        "Mode": rng.choice(["PROCESS","QUALITY"]),
        "Status": status_icon(status),
        "Duration": f"{rng.randint(30, 900)}s",
        "Records": rng.randint(1000, 500000),
        "Comments": "Completed successfully" if status=="Green" else "Quality check threshold breached" if status=="Yellow" else "Pipeline execution failed",
    })
st.dataframe(pd.DataFrame(job_rows), use_container_width=True, hide_index=True)
