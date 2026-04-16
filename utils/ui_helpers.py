"""Shared UI helpers used across all pages."""
import streamlit as st

# ── Status helpers ────────────────────────────────────────────────────────────

STATUS_BADGE = {
    "Green":   '<span style="background:#00875a;color:#fff;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:.4px">● HEALTHY</span>',
    "Yellow":  '<span style="background:#ff8b00;color:#fff;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:.4px">▲ DEGRADED</span>',
    "Red":     '<span style="background:#de350b;color:#fff;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:.4px">✕ UNHEALTHY</span>',
    "Grey":    '<span style="background:#42526e;color:#fff;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:.4px">— UNKNOWN</span>',
    "Unknown": '<span style="background:#42526e;color:#fff;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:.4px">— UNKNOWN</span>',
}

STATUS_ICON = {
    "Green": "🟢", "Yellow": "🟡", "Red": "🔴", "Grey": "⚫", "Unknown": "⚪",
}

SEVERITY_BADGE = {
    "Critical": '<span style="background:#de350b;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Critical</span>',
    "High":     '<span style="background:#ff5630;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">High</span>',
    "Medium":   '<span style="background:#ff8b00;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Medium</span>',
    "Low":      '<span style="background:#0065ff;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Low</span>',
}

EXPIRY_BADGE = {
    "expired":            '<span style="background:#de350b;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Expired</span>',
    "expiring_one_week":  '<span style="background:#de350b;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Expires &lt;7 days</span>',
    "expiring_two_weeks": '<span style="background:#ff8b00;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Expires &lt;15 days</span>',
    "expiring_one_month": '<span style="background:#ff8b00;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Expires &lt;30 days</span>',
    "valid":              '<span style="background:#00875a;color:#fff;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700">Valid ✓</span>',
}

def status_badge(status: str) -> str:
    return STATUS_BADGE.get(status, STATUS_BADGE["Unknown"])

def status_icon(status: str) -> str:
    return f"{STATUS_ICON.get(status,'⚪')} {status}"

def severity_badge(severity: str) -> str:
    return SEVERITY_BADGE.get(severity, severity)

def expiry_badge(status: str) -> str:
    return EXPIRY_BADGE.get(status, status)


# ── Page config + shared CSS ──────────────────────────────────────────────────

COMMON_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Inter:wght@400;500;600;700&display=swap');

  /* ── Hide auto-generated sidebar nav ──────────────────────────── */
  [data-testid="stSidebarNav"] { display: none !important; }

  /* ── Hide keyboard shortcut hints on page links ─────────────── */
  [data-testid="stSidebar"] kbd { display: none !important; }
  [data-testid="stSidebar"] [data-testid="stPageLinkShortcut"] { display: none !important; }

  /* ── App-level background — AI grid pattern ───────────────────── */
  .stApp, [data-testid="stAppViewContainer"] {
    background-color: #eef2f7 !important;
    background-image:
      radial-gradient(circle, rgba(0,87,168,0.18) 1.5px, transparent 1.5px),
      radial-gradient(circle, rgba(0,87,168,0.07) 1px,   transparent 1px),
      linear-gradient(rgba(0,87,168,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,87,168,0.03) 1px, transparent 1px) !important;
    background-size:
      80px 80px,
      40px 40px,
      40px 40px,
      40px 40px !important;
    background-position:
      0 0,
      20px 20px,
      0 0,
      0 0 !important;
  }
  [data-testid="stMain"] > div {
    background: transparent !important;
  }

  /* ── Sidebar — deep navy command panel ─────────────────────────── */
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #040d1a 0%, #071428 50%, #0a1e3d 100%) !important;
    border-right: 1px solid rgba(0,100,255,0.18) !important;
  }
  [data-testid="stSidebar"] * { color: #8fa8c8 !important; font-family: 'Inter', sans-serif !important; }
  [data-testid="stSidebar"] hr { border-color: rgba(0,100,255,0.18) !important; margin: 8px 0 !important; }
  [data-testid="stSidebar"] a {
    display: flex !important; align-items: center !important;
    padding: 7px 10px !important; border-radius: 7px !important;
    font-size: 13px !important; font-weight: 500 !important;
    transition: all 0.18s ease !important; text-decoration: none !important;
  }
  [data-testid="stSidebar"] a:hover {
    background: rgba(0,100,255,0.15) !important;
    color: #e0eeff !important;
    transform: translateX(3px) !important;
  }
  [data-testid="stSidebar"] [aria-current="page"] a,
  [data-testid="stSidebar"] a[aria-current="page"] {
    background: rgba(0,100,255,0.25) !important;
    color: #7ec8ff !important;
    border-left: 3px solid #0065ff !important;
  }

  /* ── Headings ──────────────────────────────────────────────────── */
  h1, h2 {
    font-family: 'Inter', sans-serif !important;
    color: #003865 !important;
    font-weight: 700 !important;
    border-left: 4px solid #0057a8 !important;
    padding-left: 12px !important;
    margin-bottom: 2px !important;
    line-height: 1.3 !important;
  }
  h3 {
    font-family: 'Inter', sans-serif !important;
    color: #0057a8 !important;
    font-weight: 600 !important;
    margin-bottom: 4px !important;
    padding-left: 2px !important;
  }
  h4 {
    font-family: 'Inter', sans-serif !important;
    color: #003865 !important;
    font-weight: 600 !important;
    border-bottom: 2px solid #dce7f3 !important;
    padding-bottom: 5px !important;
    margin-bottom: 6px !important;
  }

  /* ── Metric cards ──────────────────────────────────────────────── */
  [data-testid="stMetric"] {
    background: #ffffff !important;
    border-radius: 10px !important;
    padding: 14px 16px 12px !important;
    border: 1px solid #dce7f3 !important;
    border-top: 3px solid #0057a8 !important;
    box-shadow: 0 3px 14px rgba(0,57,130,0.07) !important;
  }
  [data-testid="stMetricLabel"] > div {
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.6px !important;
    color: #4a6282 !important;
  }
  [data-testid="stMetricValue"] > div {
    font-family: 'Inter', sans-serif !important;
    color: #003865 !important;
    font-weight: 700 !important;
    font-size: 2rem !important;
  }
  [data-testid="stMetricDelta"] svg { display: none; }
  [data-testid="stMetricDelta"] > div {
    font-size: 11px !important;
    font-weight: 600 !important;
  }

  /* ── Tabs ──────────────────────────────────────────────────────── */
  .stTabs [data-testid="stTabBar"] {
    background: #dce7f3;
    border-radius: 8px;
    padding: 4px;
    gap: 4px;
    border-bottom: none !important;
  }
  .stTabs [data-testid="stTab"] {
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    color: #4a6282 !important;
    padding: 6px 14px !important;
    border: none !important;
    transition: all 0.15s !important;
  }
  .stTabs [data-testid="stTab"][aria-selected="true"] {
    background: linear-gradient(135deg, #003865, #0057a8) !important;
    color: #ffffff !important;
    box-shadow: 0 2px 8px rgba(0,57,130,0.25) !important;
  }
  .stTabs [data-testid="stTab"]:hover:not([aria-selected="true"]) {
    background: rgba(0,87,168,0.1) !important;
    color: #003865 !important;
  }
  .stTabs [data-testid="stTabPanel"] {
    padding-top: 16px !important;
  }

  /* ── Dataframes / tables ───────────────────────────────────────── */
  thead th {
    background: linear-gradient(90deg, #003865 0%, #0057a8 100%) !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 12px !important;
    letter-spacing: 0.3px !important;
    padding: 10px 14px !important;
  }

  /* ── Bordered containers ───────────────────────────────────────── */
  [data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border: 1px solid #dce7f3 !important;
    border-radius: 12px !important;
    box-shadow: 0 2px 12px rgba(0,40,100,0.06) !important;
    padding: 4px !important;
  }

  /* ── Expanders ─────────────────────────────────────────────────── */
  [data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #dce7f3 !important;
    border-radius: 8px !important;
    box-shadow: 0 1px 6px rgba(0,40,100,0.05) !important;
  }
  [data-testid="stExpander"] summary {
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    color: #003865 !important;
    background: #f4f8fd !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
  }
  [data-testid="stExpander"] summary:hover {
    background: #e8f0fa !important;
  }

  /* ── Buttons ───────────────────────────────────────────────────── */
  button[kind="primary"] {
    background: linear-gradient(135deg, #003865 0%, #0057a8 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 7px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    letter-spacing: 0.2px !important;
    box-shadow: 0 3px 10px rgba(0,87,168,0.35) !important;
    transition: all 0.15s !important;
  }
  button[kind="primary"]:hover {
    background: linear-gradient(135deg, #0057a8 0%, #0078d4 100%) !important;
    box-shadow: 0 4px 16px rgba(0,87,168,0.45) !important;
    transform: translateY(-1px) !important;
  }
  button[kind="secondary"] {
    border: 1.5px solid #0057a8 !important;
    color: #0057a8 !important;
    border-radius: 7px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    background: transparent !important;
  }
  button[kind="secondary"]:hover {
    background: rgba(0,87,168,0.06) !important;
  }

  /* ── Inputs & selects ──────────────────────────────────────────── */
  [data-testid="stSelectbox"] > div > div,
  [data-testid="stTextInput"] input {
    border-color: #c4d4e8 !important;
    border-radius: 7px !important;
    font-family: 'Inter', sans-serif !important;
    background: #ffffff !important;
  }
  [data-testid="stSelectbox"] > div > div:focus-within,
  [data-testid="stTextInput"] input:focus {
    border-color: #0057a8 !important;
    box-shadow: 0 0 0 3px rgba(0,87,168,0.12) !important;
  }

  /* ── Dividers ──────────────────────────────────────────────────── */
  hr {
    border: none !important;
    border-top: 1px solid #dce7f3 !important;
    margin: 10px 0 !important;
  }

  /* ── Captions ──────────────────────────────────────────────────── */
  [data-testid="stCaptionContainer"] p {
    font-family: 'Inter', sans-serif !important;
    color: #5a738e !important;
    font-size: 13px !important;
  }

  /* ── Row highlight (HTML tables) ───────────────────────────────── */
  .row-red    { background: #fff0ec; }
  .row-yellow { background: #fff8ec; }

  /* ── Section title helpers ─────────────────────────────────────── */
  .section-title { font-size: 20px; font-weight: 700; margin-bottom: 4px; color: #003865; }
  .section-sub   { font-size: 13px; color: #5a738e; margin-bottom: 16px; }
  .section-hdr {
    font-size: 15px !important; font-weight: 700 !important; color: #003865 !important;
    margin: 20px 0 10px !important; padding-left: 10px !important;
    border-left: 4px solid #0057a8 !important;
  }

  /* ── PulseOps banner ───────────────────────────────────────────── */
  .pulseops-banner {
    display: flex; align-items: center; justify-content: space-between;
    background: linear-gradient(135deg, #020e1f 0%, #003865 45%, #0057a8 100%);
    border-radius: 14px; padding: 22px 32px;
    margin-top: -12px; margin-bottom: 18px;
    box-shadow: 0 6px 32px rgba(0,40,120,0.22);
    position: relative; overflow: hidden;
  }
  .pulseops-banner::before {
    content: '';
    position: absolute; inset: 0;
    background: repeating-linear-gradient(
      90deg,
      transparent, transparent 60px,
      rgba(255,255,255,0.02) 60px, rgba(255,255,255,0.02) 61px
    );
    pointer-events: none;
  }
  .pulseops-banner-left  { display: flex; align-items: center; gap: 18px; }
  .pulseops-banner-icon  { font-size: 44px; line-height: 1; filter: drop-shadow(0 0 8px rgba(0,180,255,0.6)); }
  .pulseops-banner-title {
    font-family: 'Orbitron', sans-serif !important;
    font-size: 32px !important; font-weight: 900 !important;
    color: #ffffff !important; letter-spacing: 3px;
    text-shadow: 0 0 20px rgba(0,150,255,0.4);
  }
  .pulseops-banner-sub {
    font-family: 'Inter', sans-serif !important;
    font-size: 12px !important; color: #7ec8ff !important;
    letter-spacing: 0.8px; margin-top: 5px;
    text-transform: uppercase;
  }
  .pulseops-banner-right { text-align: right; }
  .pulseops-live-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,200,100,0.15); border: 1px solid rgba(0,220,120,0.4);
    color: #00e676; font-size: 11px; font-weight: 700;
    padding: 4px 12px; border-radius: 20px; letter-spacing: 0.8px;
    text-transform: uppercase; margin-bottom: 8px;
  }
  .pulseops-live-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #00e676;
    box-shadow: 0 0 6px #00e676, 0 0 12px #00e676;
    animation: pulse-dot 1.4s ease-in-out infinite;
  }
  @keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.5; transform: scale(0.7); }
  }
  .pulseops-stats {
    display: flex; gap: 16px; justify-content: flex-end; flex-wrap: wrap;
  }
  .pulseops-stat {
    text-align: center;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 8px; padding: 6px 14px;
  }
  .pulseops-stat-num  { font-size: 18px; font-weight: 700; color: #ffffff; line-height: 1; }
  .pulseops-stat-lbl  { font-size: 10px; color: #7ec8ff; letter-spacing: .5px; text-transform: uppercase; margin-top: 2px; }
</style>
"""

TOP_BANNER_HTML = """
<div class="pulseops-banner">
  <div class="pulseops-banner-left">
    <div class="pulseops-banner-icon">⚡</div>
    <div>
      <div class="pulseops-banner-title">COOIT PulseOps</div>
      <div class="pulseops-banner-sub">AI-Powered · Real-time Health, Operations &amp; Platform Monitoring</div>
    </div>
  </div>
  <div class="pulseops-banner-right">
    <div class="pulseops-live-badge">
      <div class="pulseops-live-dot"></div>
      Live
    </div>
    <div class="pulseops-stats">
      <div class="pulseops-stat">
        <div class="pulseops-stat-num">8</div>
        <div class="pulseops-stat-lbl">Apps</div>
      </div>
      <div class="pulseops-stat">
        <div class="pulseops-stat-num">11</div>
        <div class="pulseops-stat-lbl">Pages</div>
      </div>
      <div class="pulseops-stat">
        <div class="pulseops-stat-num">GPT-4o</div>
        <div class="pulseops-stat-lbl">AI Engine</div>
      </div>
    </div>
  </div>
</div>
"""

def page_setup(title: str, icon: str = "⚡", layout: str = "wide"):
    st.set_page_config(page_title=f"{title} | PulseOps", page_icon=icon, layout=layout)
    st.markdown(COMMON_CSS, unsafe_allow_html=True)
    st.markdown(TOP_BANNER_HTML, unsafe_allow_html=True)
    _sidebar_nav()

def _sidebar_nav():
    with st.sidebar:
        st.markdown("""
        <div style="padding:16px 12px 4px;font-family:'Inter',sans-serif">
          <div style="font-size:10px;font-weight:700;color:#3d6a9e;letter-spacing:1.2px;
                      text-transform:uppercase;margin-bottom:12px">Navigation</div>
        </div>
        """, unsafe_allow_html=True)

        st.page_link("app.py",                        label="📊  KPIs Status")
        st.page_link("pages/01_Applications.py",      label="🖥️  Applications")
        st.page_link("pages/02_DevOps_Pipelines.py",  label="🚀  DevOps Pipelines")
        st.page_link("pages/03_Infrastructure.py",    label="📡  Infrastructure")
        st.page_link("pages/04_Heart_Analytics.py",   label="💗  Heart Analytics")
        st.page_link("pages/05_Secrets.py",           label="🔑  Secrets Management")
        st.page_link("pages/06_Logs.py",              label="📋  Logs")
        st.page_link("pages/07_Health_Checks.py",     label="🔐  Certificates")
        st.page_link("pages/08_Azure_SQL.py",         label="💾  Databases")
        st.page_link("pages/09_Vulnerability.py",     label="🛡️  Vulnerability")
        st.page_link("pages/10_RCA.py",               label="🔍  Root Cause Analysis")
        st.page_link("pages/11_Incidents.py",         label="🚨  Incidents")

        st.markdown("""
        <div style="padding:8px 12px 4px;font-family:'Inter',sans-serif">
          <div style="font-size:10px;font-weight:700;color:#3d6a9e;letter-spacing:1.2px;
                      text-transform:uppercase;margin:8px 0 10px">Support</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('<div style="padding:0 4px"><a href="#" style="font-size:13px">📣 &nbsp;Send Feedback</a></div>', unsafe_allow_html=True)
        st.markdown('<div style="padding:4px 4px 0"><a href="#" style="font-size:13px">🚨 &nbsp;Raise an Incident</a></div>', unsafe_allow_html=True)

        st.markdown("""
        <div style="padding:20px 12px 10px;font-family:'Inter',sans-serif;border-top:1px solid rgba(0,100,255,0.15);margin-top:16px">
          <div style="font-size:10px;color:#2d4f70;letter-spacing:.5px">COOIT PulseOps v2.0</div>
          <div style="font-size:10px;color:#2d4f70;margin-top:2px">Powered by GPT-4o · Azure AI</div>
        </div>
        """, unsafe_allow_html=True)
