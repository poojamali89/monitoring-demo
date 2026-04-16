import streamlit as st
import plotly.graph_objects as go
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup, status_badge
from utils.mock_data import APPLICATIONS, get_infrastructure_data

page_setup("Infrastructure", "📡")

st.markdown("## 📡 Infrastructure Metrics")
st.caption("Availability, response time, requests and exceptions — all applications at a glance")

# ── Global time-range selector ─────────────────────────────────────────────────
_, col_range = st.columns([5, 1])
with col_range:
    time_range = st.selectbox("Time range", ["1h", "6h", "24h", "7d", "30d"], index=2,
                               label_visibility="collapsed")

st.markdown("---")

# ── Status colour helpers ──────────────────────────────────────────────────────
STATUS_COLOR = {"Green": "#28a745", "Yellow": "#ffc107", "Red": "#dc3545", "Grey": "#adb5bd"}
STATUS_BG    = {"Green": "#f0fff4", "Yellow": "#fffbf0", "Red": "#fff0f0", "Grey": "#f8f9fa"}
STATUS_LABEL = {"Green": "🟢 HEALTHY", "Yellow": "🟡 DEGRADED", "Red": "🔴 UNHEALTHY", "Grey": "⚫ UNKNOWN"}

def _make_chart(df, y_col, title, color, fill_color, hline=None, hline_label="", bar=False):
    fig = go.Figure()
    if bar:
        fig.add_trace(go.Bar(x=df["Timestamp"], y=df[y_col],
                             name=y_col, marker_color=color, opacity=0.75))
    else:
        fig.add_trace(go.Scatter(x=df["Timestamp"], y=df[y_col],
                                 mode="lines", name=y_col,
                                 line=dict(color=color, width=2),
                                 fill="tozeroy", fillcolor=fill_color))
    if hline is not None:
        fig.add_hline(y=hline, line_dash="dash", line_color="#ffc107",
                      annotation_text=hline_label, annotation_position="bottom right")
    fig.update_layout(
        title=title, height=220,
        margin=dict(l=0, r=0, t=36, b=0),
        plot_bgcolor="#fff", paper_bgcolor="#fff",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#f0f2f6"),
        showlegend=False,
    )
    return fig

# ── One card per application ───────────────────────────────────────────────────
for app in APPLICATIONS:
    name    = app["applicationName"]
    status  = app["status"]
    bd_color = STATUS_COLOR.get(status, "#adb5bd")
    bg_color = STATUS_BG.get(status, "#f8f9fa")

    df = get_infrastructure_data(name, time_range)

    avg_avail = df["Availability (%)"].mean()
    avg_rt    = df["Response Time (ms)"].mean()
    total_req = int(df["Requests"].sum())
    total_exc = int(df["Exceptions"].sum())

    # ── Card container ──────────────────────────────────────────────────────────
    with st.container(border=True):
        # Header row
        h_left, h_right = st.columns([5, 1])
        with h_left:
            st.markdown(
                f"### {name} &nbsp;&nbsp;"
                f'<span style="background:{bd_color};color:#fff;padding:3px 12px;'
                f'border-radius:4px;font-size:13px;font-weight:600;vertical-align:middle">'
                f'{STATUS_LABEL.get(status, status)}</span>',
                unsafe_allow_html=True,
            )
            st.caption(f"**Type:** {app['type']}  |  **Used by:** {app['used_by']}")
        with h_right:
            st.markdown(
                f'<div style="background:{bd_color};border-radius:8px;height:10px;margin-top:18px"></div>',
                unsafe_allow_html=True,
            )

        # KPI metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Avg Availability",
                  f"{avg_avail:.2f}%",
                  delta=f"{avg_avail - 99.5:.2f}%" if avg_avail < 99.5 else "+healthy")
        m2.metric("Avg Response Time",
                  f"{avg_rt:.0f} ms",
                  delta=f"+{avg_rt - 200:.0f} ms" if avg_rt > 200 else "normal")
        m3.metric("Total Requests", f"{total_req:,}")
        m4.metric("Total Exceptions",
                  f"{total_exc}",
                  delta=f"{total_exc} errors" if total_exc > 0 else "0 errors")

        # Charts inside expander so the page stays scannable
        with st.expander("📊 View charts"):
            c1, c2 = st.columns(2)
            c3, c4 = st.columns(2)

            with c1:
                st.plotly_chart(
                    _make_chart(df, "Availability (%)", "Availability (%)",
                                "#28a745", "rgba(40,167,69,0.08)",
                                hline=99.0, hline_label="SLA 99%"),
                    use_container_width=True, key=f"avail_{name}"
                )
            with c2:
                st.plotly_chart(
                    _make_chart(df, "Response Time (ms)", "Response Time (ms)",
                                "#0d6efd", "rgba(13,110,253,0.06)",
                                hline=500, hline_label="500ms threshold"),
                    use_container_width=True, key=f"rt_{name}"
                )
            with c3:
                st.plotly_chart(
                    _make_chart(df, "Requests", "Requests per Interval",
                                "#6610f2", "rgba(102,16,242,0.06)", bar=True),
                    use_container_width=True, key=f"req_{name}"
                )
            with c4:
                exc_color = "#dc3545" if total_exc > 5 else "#fd7e14" if total_exc > 0 else "#28a745"
                st.plotly_chart(
                    _make_chart(df, "Exceptions", "Exceptions per Interval",
                                exc_color, f"rgba(220,53,69,0.06)", bar=True),
                    use_container_width=True, key=f"exc_{name}"
                )
