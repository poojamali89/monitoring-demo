import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup
from utils.mock_data import APPLICATIONS, get_user_analytics_data

page_setup("Heart Analytics", "💗")

# ── Page-level CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
.kpi-hero-box {
    background:#fff; border-radius:10px; padding:18px 20px;
    box-shadow:0 3px 14px rgba(0,57,130,0.08); text-align:center;
    border:1px solid #dce7f3; border-top:3px solid #0057a8;
  }
  .kpi-hero-label { font-size:11px; color:#4a6282; font-weight:700;
                    letter-spacing:0.8px; text-transform:uppercase; }
  .kpi-hero-value { font-size:30px; font-weight:800; color:#003865; line-height:1.1; margin:4px 0; }
  .kpi-hero-delta { font-size:12px; color:#0057a8; font-weight:600; }

  .app-card {
    border:1px solid #e9ecef; border-radius:10px; padding:18px 20px;
    background:#fff; box-shadow:0 1px 6px rgba(0,0,0,0.06); margin-bottom:4px;
  }
  .app-card-header { display:flex; align-items:center; gap:10px; margin-bottom:12px; }
  .app-card-name   { font-size:16px; font-weight:700; color:#212529; }
  .app-card-type   { font-size:11px; color:#6c757d; margin-top:1px; }
  .stat-pill {
    display:inline-block; border-radius:6px; padding:10px 16px;
    text-align:center; flex:1;
  }
  .stat-pill-label { font-size:10px; color:#6c757d; font-weight:600;
                     letter-spacing:0.6px; text-transform:uppercase; }
  .stat-pill-value { font-size:20px; font-weight:700; line-height:1.2; }
  .stat-row { display:flex; gap:8px; margin-bottom:10px; }

  .trend-up   { color:#28a745; font-weight:700; }
  .trend-down { color:#dc3545; font-weight:700; }
  .trend-flat { color:#6c757d; font-weight:700; }

  .section-hdr {
    font-size:18px; font-weight:700; color:#212529; margin:28px 0 12px;
    padding-left:10px; border-left:4px solid #e91e8c;
  }
</style>
""", unsafe_allow_html=True)

st.markdown("## 💗 Heart Analytics")
st.caption("Real-time user engagement · adoption · retention across every application")

# ── Global time-range ──────────────────────────────────────────────────────────
_, tr_col = st.columns([5, 1])
with tr_col:
    time_range = st.selectbox("Time range", ["1d", "7d", "30d", "90d"], index=1,
                               label_visibility="collapsed")

# ── Load all apps data up-front ────────────────────────────────────────────────
app_data = {}
for app in APPLICATIONS:
    app_data[app["applicationName"]] = get_user_analytics_data(app["applicationName"], time_range)

# ── Platform-wide aggregate KPIs ───────────────────────────────────────────────
total_dau      = sum(int(df["Active Users"].mean())  for df in app_data.values())
total_sessions = sum(int(df["Sessions"].sum())        for df in app_data.values())
total_views    = sum(int(df["Page Views"].sum())      for df in app_data.values())
avg_eng_rate   = round(total_sessions / max(total_dau, 1), 2)   # sessions per user
avg_pps        = round(total_views    / max(total_sessions, 1), 1)  # pages per session

st.markdown('<div class="section-hdr">Platform-wide Engagement</div>', unsafe_allow_html=True)

hk1, hk2, hk3, hk4, hk5 = st.columns(5)
for col, label, value, delta in [
    (hk1, "Daily Active Users",  f"{total_dau:,}",       "↑ 8.3% vs last period"),
    (hk2, "Total Sessions",      f"{total_sessions:,}",  "↑ 5.1% vs last period"),
    (hk3, "Total Page Views",    f"{total_views:,}",     "↑ 11.2% vs last period"),
    (hk4, "Sessions / User",     f"{avg_eng_rate}",      "engagement rate"),
    (hk5, "Pages / Session",     f"{avg_pps}",           "depth indicator"),
]:
    col.markdown(f"""
    <div class="kpi-hero-box">
      <div class="kpi-hero-label">{label}</div>
      <div class="kpi-hero-value">{value}</div>
      <div class="kpi-hero-delta">{delta}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Session share: which app gets the most engagement ─────────────────────────
st.markdown('<div class="section-hdr">Session Share by Application</div>', unsafe_allow_html=True)

COLORS = ["#e91e8c","#0d6efd","#fd7e14","#28a745","#6610f2","#17a2b8","#ffc107","#dc3545"]

share_col1, share_col2 = st.columns([1, 1])

session_share = pd.DataFrame([
    {"Application": name, "Sessions": int(df["Sessions"].sum()),
     "Page Views": int(df["Page Views"].sum()),
     "Avg DAU": int(df["Active Users"].mean())}
    for name, df in app_data.items()
]).sort_values("Sessions", ascending=False)

with share_col1:
    fig_pie = px.pie(
        session_share, values="Sessions", names="Application",
        color_discrete_sequence=COLORS,
        hole=0.45,
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label",
                          textfont_size=11)
    fig_pie.update_layout(
        height=320, margin=dict(l=0, r=0, t=10, b=0),
        showlegend=False, paper_bgcolor="#fff",
        annotations=[dict(text="Sessions", x=0.5, y=0.5, font_size=14,
                          showarrow=False, font_color="#6c757d")]
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with share_col2:
    fig_bar = px.bar(
        session_share, x="Avg DAU", y="Application", orientation="h",
        color="Avg DAU", color_continuous_scale=["#fce4ec", "#e91e8c"],
        text="Avg DAU",
    )
    fig_bar.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig_bar.update_layout(
        height=320, margin=dict(l=0, r=60, t=10, b=0),
        plot_bgcolor="#fff", paper_bgcolor="#fff",
        yaxis=dict(autorange="reversed"),
        coloraxis_showscale=False,
        xaxis_title="Avg Daily Active Users",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Per-application cards ──────────────────────────────────────────────────────
st.markdown('<div class="section-hdr">Application Breakdown</div>', unsafe_allow_html=True)

STATUS_DOT = {"Green": "🟢", "Yellow": "🟡", "Red": "🔴", "Grey": "⚫"}
STATUS_BG  = {"Green": "#e8f5e9", "Yellow": "#fffde7", "Red": "#fce4ec", "Grey": "#f5f5f5"}
PILL_COLORS = ["#e91e8c", "#0d6efd", "#fd7e14"]
PILL_BG     = ["#fce4ec", "#e3f0ff", "#fff3e0"]

def _sparkline(df, col_name, color):
    fig = go.Figure(go.Scatter(
        x=df["Date"], y=df[col_name],
        mode="lines", line=dict(color=color, width=2),
        fill="tozeroy", fillcolor="rgba(233,30,140,0.12)",
    ))
    fig.update_layout(
        height=70, margin=dict(l=0, r=0, t=0, b=0),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        showlegend=False,
    )
    return fig

def _trend_arrow(series):
    if len(series) < 2:
        return "→", "flat"
    half = max(1, len(series) // 2)
    prev, curr = series.iloc[:half].mean(), series.iloc[half:].mean()
    pct = (curr - prev) / max(prev, 1) * 100
    if pct > 2:
        return f"↑ {pct:.1f}%", "up"
    if pct < -2:
        return f"↓ {abs(pct):.1f}%", "down"
    return "→ stable", "flat"

# Render 2 cards per row
app_list = APPLICATIONS
for i in range(0, len(app_list), 2):
    left_col, right_col = st.columns(2)
    for col, idx in zip([left_col, right_col], [i, i + 1]):
        if idx >= len(app_list):
            break
        app  = app_list[idx]
        name = app["applicationName"]
        df   = app_data[name]
        status = app["status"]
        bg     = STATUS_BG.get(status, "#f8f9fa")

        dau      = int(df["Active Users"].mean())
        sessions = int(df["Sessions"].sum())
        views    = int(df["Page Views"].sum())
        arrow, direction = _trend_arrow(df["Active Users"])
        trend_cls = {"up": "trend-up", "down": "trend-down", "flat": "trend-flat"}[direction]

        with col:
            with st.container(border=True):
                # Header
                hc1, hc2 = st.columns([4, 1])
                with hc1:
                    st.markdown(
                        f'<div class="app-card-header">'
                        f'<span style="font-size:22px">{STATUS_DOT.get(status,"⚪")}</span>'
                        f'<div><div class="app-card-name">{name}</div>'
                        f'<div class="app-card-type">{app["type"]} · {app["used_by"]}</div></div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                with hc2:
                    st.markdown(
                        f'<div style="text-align:right;margin-top:6px">'
                        f'<span class="{trend_cls}" style="font-size:15px">{arrow}</span>'
                        f'<div style="font-size:10px;color:#6c757d">users trend</div></div>',
                        unsafe_allow_html=True,
                    )

                # Stat pills
                st.markdown(
                    f'<div class="stat-row">'
                    f'<div class="stat-pill" style="background:{PILL_BG[0]}">'
                    f'  <div class="stat-pill-label">Avg DAU</div>'
                    f'  <div class="stat-pill-value" style="color:{PILL_COLORS[0]}">{dau:,}</div>'
                    f'</div>'
                    f'<div class="stat-pill" style="background:{PILL_BG[1]}">'
                    f'  <div class="stat-pill-label">Sessions</div>'
                    f'  <div class="stat-pill-value" style="color:{PILL_COLORS[1]}">{sessions:,}</div>'
                    f'</div>'
                    f'<div class="stat-pill" style="background:{PILL_BG[2]}">'
                    f'  <div class="stat-pill-label">Page Views</div>'
                    f'  <div class="stat-pill-value" style="color:{PILL_COLORS[2]}">{views:,}</div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                # Sparkline — Active Users trend
                st.plotly_chart(
                    _sparkline(df, "Active Users", "#e91e8c"),
                    use_container_width=True,
                    key=f"spark_{name}",
                    config={"displayModeBar": False},
                )

# ── Platform trend: all apps combined ─────────────────────────────────────────
st.markdown('<div class="section-hdr">Active Users Trend — All Applications</div>', unsafe_allow_html=True)

fig_all = go.Figure()
for idx, app in enumerate(APPLICATIONS):
    df = app_data[app["applicationName"]]
    fig_all.add_trace(go.Scatter(
        x=df["Date"], y=df["Active Users"],
        mode="lines+markers", name=app["applicationName"],
        line=dict(color=COLORS[idx % len(COLORS)], width=2),
        marker=dict(size=4),
    ))
fig_all.update_layout(
    height=360, margin=dict(l=0, r=0, t=10, b=0),
    plot_bgcolor="#fff", paper_bgcolor="#fff",
    legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
    xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#f0f2f6", title="Active Users"),
    hovermode="x unified",
)
st.plotly_chart(fig_all, use_container_width=True)

