import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup
from utils.mock_data import APPLICATIONS, LOGS_EXCEPTIONS, LOGS_TRACES

page_setup("Logs", "📋")

# ── Page CSS ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* ── Compact log rows ─────────────────────────────────────────────────────── */
  .log-row {
    display: flex; align-items: baseline; gap: 8px;
    padding: 6px 12px; border-left: 3px solid transparent;
    font-size: 13px; line-height: 1.4; background: #fff;
    border-bottom: 1px solid #f0f2f6;
  }
  .log-row:hover { background: #f8f9fa; }
  .log-row-error   { border-left-color: #dc3545; background: #fffafa; }
  .log-row-warning { border-left-color: #ffc107; background: #fffef5; }
  .log-row-info    { border-left-color: #0d6efd; background: #f8fbff; }
  .log-ts   { color: #868e96; font-size: 11px; white-space: nowrap; min-width: 130px; }
  .log-lvl  { font-size: 10px; font-weight: 700; padding: 1px 6px;
              border-radius: 3px; white-space: nowrap; }
  .lvl-err  { background: #dc3545; color: #fff; }
  .lvl-warn { background: #ffc107; color: #000; }
  .lvl-info { background: #0d6efd; color: #fff; }
  .log-app  { font-weight: 700; color: #212529; white-space: nowrap; }
  .log-op   { color: #6c757d; font-size: 11px; white-space: nowrap;
              background: #f3f4f6; padding: 1px 5px; border-radius: 3px; }
  .log-msg  { color: #495057; flex: 1; overflow: hidden;
              text-overflow: ellipsis; white-space: nowrap; }

  /* ── Tighten Streamlit gaps between widgets ───────────────────────────────── */
  div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"],
  div[data-testid="stVerticalBlock"] > div[data-testid="element-container"] {
    margin-bottom: 0 !important;
  }
  /* Tighten expander */
  details > summary { padding: 4px 10px !important; font-size: 12px !important; }
  .streamlit-expanderContent { padding: 10px 12px !important; }

  /* ── AI insight card ──────────────────────────────────────────────────────── */
  .ai-insight-card {
    border: 1px solid #dee2e6; border-radius: 10px;
    overflow: hidden; margin-top: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
  }
  .ai-insight-header {
    background: linear-gradient(90deg, #1a1a2e 0%, #16213e 60%, #0f3460 100%);
    padding: 8px 14px; display: flex; align-items: center; gap: 10px;
  }
  .ai-badge {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: #fff; font-size: 10px; font-weight: 700;
    padding: 2px 8px; border-radius: 10px;
    letter-spacing: 0.8px; text-transform: uppercase;
  }
  .ai-agent-label { color: #a8b2d8; font-size: 12px; font-weight: 600; }
  .ai-model-tag   { color: #64ffda; font-size: 11px; font-weight: 600; margin-left: auto; }
  .ai-insight-body { background: #f8f9ff; padding: 14px 16px; }
  .ai-section-title {
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.8px; margin-bottom: 5px; margin-top: 12px;
  }
  .ai-section-title:first-child { margin-top: 0; }
  .ai-meaning { color: #0f3460; }
  .ai-rca     { color: #c0392b; }
  .ai-rec     { color: #e67e22; }
  .ai-summary { color: #1a6634; }
  .ai-meaning-text {
    font-size: 13px; color: #212529; background: #fff;
    border-left: 3px solid #667eea; padding: 7px 11px;
    border-radius: 0 6px 6px 0; line-height: 1.55;
  }
  .ai-rca-list, .ai-rec-list {
    font-size: 12.5px; color: #212529; background: #fff;
    padding: 7px 11px; border-radius: 0 6px 6px 0; line-height: 1.7;
  }
  .ai-rca-list { border-left: 3px solid #e74c3c; }
  .ai-rec-list { border-left: 3px solid #e67e22; }
  .ai-summary-text {
    font-size: 13px; color: #1a6634; background: #eafaf1;
    border: 1px solid #b7e4c7; padding: 7px 11px;
    border-radius: 6px; font-weight: 600;
  }
</style>
""", unsafe_allow_html=True)

# ── AI Insights data (rca = causes, recommendations = actions) ─────────────────
AI_INSIGHTS = {
    "AzureSQLLoad": {
        "meaning": (
            "A <strong>connection timeout</strong> to Azure SQL Server occurs when the application "
            "cannot establish a database connection within the configured timeout window (30 000 ms). "
            "Caused by connection pool exhaustion, Azure SQL DTU/vCore throttling, or a firewall rule "
            "blocking the outbound connection."
        ),
        "rca": [
            "<strong>Connection pool saturation</strong> — too many concurrent requests exhausted all available pool slots.",
            "<strong>DTU/vCore throttling</strong> — Azure SQL metrics show CPU or IO near 100%, causing new connections to queue and time out.",
            "<strong>Long-running transactions</strong> — blocking queries holding locks prevented new connections from completing.",
        ],
        "recommendations": [
            "Increase <code>Max Pool Size</code> in the connection string and tune <code>Connection Timeout</code>.",
            "Scale up the Azure SQL service tier or enable serverless auto-scale to handle load spikes.",
            "Implement retry logic with exponential back-off using Polly or <code>SqlRetryLogicProvider</code>.",
            "Run <code>sys.dm_exec_requests</code> to identify and kill long-running blocking queries.",
        ],
        "summary": "Azure SQL connection timeout — likely pool exhaustion or DTU throttling. Add retry logic and review connection pool settings immediately.",
    },
    "SendEmail": {
        "meaning": (
            "An <strong>SMTP connection refused</strong> error means the mail server actively rejected "
            "the TCP connection on port 587/465. The SMTP host is unreachable, the port is blocked "
            "by an NSG/firewall rule, or the SMTP service itself is down."
        ),
        "rca": [
            "<strong>NSG blocking outbound SMTP</strong> — outbound port 587 is not permitted from the App Service subnet.",
            "<strong>SMTP relay service outage</strong> — the downstream mail relay (SendGrid / Azure Communication Services) may have an active incident.",
            "<strong>Expired SMTP credentials</strong> — the secret stored in <code>prod-kv-01</code> may have been rotated or invalidated.",
        ],
        "recommendations": [
            "Add an NSG outbound rule explicitly allowing port 587 (STARTTLS) from the App Service subnet.",
            "Check the SendGrid / Azure Communication Services status page and subscribe to incident alerts.",
            "Rotate SMTP credentials in <code>prod-kv-01</code> and redeploy the app configuration.",
            "Verify the SMTP hostname resolves correctly from within the VNet using <code>nslookup</code>.",
        ],
        "summary": "SMTP connection refused — check NSG outbound rules for port 587 and verify the SMTP relay service is operational.",
    },
    "GenerateReport": {
        "meaning": (
            "A <strong>SQL execution timeout</strong> means the query ran longer than the configured "
            "command timeout (30 s). The report generation query likely performs a full table scan or "
            "large aggregation without suitable indexes, causing it to exceed the limit under normal volumes."
        ),
        "rca": [
            "<strong>Missing index on reporting table</strong> — the query performs a full scan because no index covers the WHERE/JOIN predicates.",
            "<strong>Stale statistics</strong> — outdated cardinality estimates cause the optimiser to choose an inefficient execution plan.",
            "<strong>Unbounded result set</strong> — the query fetches all rows without date-range or pagination constraints.",
        ],
        "recommendations": [
            "Run <code>sys.dm_db_missing_index_details</code> and create the recommended covering indexes.",
            "Execute <code>UPDATE STATISTICS</code> on the affected tables to refresh query plans.",
            "Raise <code>CommandTimeout</code> to 120 s for reporting queries as a short-term mitigation.",
            "Move heavy reports to an async background job (Azure Functions / Batch) to avoid HTTP timeouts.",
        ],
        "summary": "SQL timeout in report generation — add indexes, update statistics, and move large reports to a background job.",
    },
    "UploadFile": {
        "meaning": (
            "A <strong>Blob Storage 403 Forbidden</strong> means the requesting identity does not have "
            "the <em>Storage Blob Data Contributor</em> role on the target container, or the SAS token / "
            "managed identity has expired or been revoked."
        ),
        "rca": [
            "<strong>Missing RBAC role assignment</strong> — the VMS app's managed identity lacks <em>Storage Blob Data Contributor</em> on the target container.",
            "<strong>Expired SAS token</strong> — the SAS token stored in <code>prod-kv-02</code> has passed its expiry date.",
            "<strong>Storage account firewall change</strong> — a recent network policy update is blocking the App Service's outbound IPs.",
        ],
        "recommendations": [
            "Assign <em>Storage Blob Data Contributor</em> to the managed identity via Azure Portal &rarr; IAM.",
            "Regenerate the SAS token and update the secret in <code>prod-kv-02</code>.",
            "Add the App Service outbound IP range to the storage account network allowlist.",
            "Allow up to 10 minutes for RBAC propagation after assignment before retrying.",
        ],
        "summary": "Blob Storage 403 — managed identity missing Storage Blob Data Contributor role or SAS token expired.",
    },
    "ValidateData": {
        "meaning": (
            "A <strong>schema validation failure</strong> occurs when incoming data does not conform to "
            "the expected schema. Column <code>customer_id</code> received a <code>VARCHAR</code> where "
            "an <code>INT</code> was expected — a breaking change from the upstream data source."
        ),
        "rca": [
            "<strong>Upstream schema change</strong> — the source system (CRM/ERP) altered the <code>customer_id</code> column type without a versioned contract.",
            "<strong>Missing type-cast in ETL</strong> — the transformation step does not explicitly cast <code>customer_id</code> to <code>INT</code>.",
            "<strong>No schema drift detection</strong> — there is no automated check that catches breaking changes before they reach production.",
        ],
        "recommendations": [
            "Add an explicit <code>CAST(customer_id AS INT)</code> in the ETL transformation step.",
            "Implement a schema registry (Azure Schema Registry or Great Expectations) to enforce version contracts.",
            "Add a pre-load validation gate that rejects and quarantines non-conforming records.",
            "Configure schema-drift alerts in Azure Data Factory or the pipeline orchestrator.",
        ],
        "summary": "Schema mismatch — customer_id type changed upstream. Add type-cast in pipeline and implement a schema registry contract.",
    },
    "QueryDB": {
        "meaning": (
            "A <strong>slow query warning (&gt;5 s)</strong> signals that a database query is taking "
            "significantly longer than expected (7 342 ms observed). This is a leading indicator of future "
            "timeouts, caused by missing indexes, stale statistics, or inefficient JOIN patterns."
        ),
        "rca": [
            "<strong>Missing covering index</strong> — the JOIN between <code>reports</code> and <code>users</code> on <code>r.user_id</code> has no index, causing a full table scan.",
            "<strong>Stale statistics</strong> — outdated estimates lead the optimiser to choose a nested-loop join instead of a hash join.",
            "<strong>SELECT * anti-pattern</strong> — fetching all columns forces full row reads and significantly increases I/O.",
        ],
        "recommendations": [
            "Create a covering index: <code>CREATE INDEX ix_reports_userid ON reports(user_id) INCLUDE (needed_cols)</code>.",
            "Run <code>UPDATE STATISTICS reports; UPDATE STATISTICS users;</code> to refresh execution plans.",
            "Replace <code>SELECT r.*</code> with explicit column projections to reduce I/O.",
            "Offload reporting queries to a read-only replica to protect OLTP workloads.",
        ],
        "summary": "Slow query at 7.3 s — add a covering index on reports.user_id and project specific columns instead of SELECT *.",
    },
    "APIGateway": {
        "meaning": (
            "A <strong>rate limit warning at 80%</strong> means the API Gateway is processing "
            "800 req/min against a 1 000 req/min ceiling. Throttling will activate shortly, "
            "caused by traffic spikes, missing caching, or insufficient quota."
        ),
        "rca": [
            "<strong>Traffic spike at peak hours</strong> — request volume surged without a corresponding API tier scale-out.",
            "<strong>No response caching</strong> — high-frequency read endpoints hit the backend on every request, amplifying load.",
            "<strong>Clients lacking back-off logic</strong> — consumers retry aggressively on failure, compounding rate pressure.",
        ],
        "recommendations": [
            "Enable Azure API Management caching policy on high-frequency read endpoints.",
            "Configure autoscale rules to scale out the API tier proactively during known peak windows.",
            "Request a rate limit quota increase in Azure API Management or upgrade the pricing tier.",
            "Add <code>Retry-After</code> headers and exponential back-off in all API consumers.",
        ],
        "summary": "API rate limit at 80% — enable response caching and plan for a quota increase before throttling activates.",
    },
    "EventHubConsumer": {
        "meaning": (
            "An <strong>Event Hub checkpoint conflict (HTTP 409)</strong> occurs when two or more consumer "
            "instances attempt to update the same partition checkpoint simultaneously. Typically happens "
            "after a scale-out event or when a consumer group has not been cleanly restarted."
        ),
        "rca": [
            "<strong>Multiple consumers racing on the same partition</strong> — a scale-out spawned new instances before old leases expired.",
            "<strong>Stale lease not released</strong> — a previously crashed instance still holds an expired partition lease in the checkpoint blob.",
            "<strong>Outdated SDK</strong> — older versions of <code>Azure.Messaging.EventHubs</code> have a known checkpoint race condition.",
        ],
        "recommendations": [
            "Wait for the default lease expiry (30 s) or manually delete stale checkpoint blobs.",
            "Wrap checkpoint updates in a retry loop with <code>EventHubsRetryOptions</code> and exponential back-off.",
            "Upgrade <code>Azure.Messaging.EventHubs</code> to the latest stable version.",
            "Add Azure Monitor alerts on <em>Consumer Group Lag</em> to detect partition imbalance early.",
        ],
        "summary": "Event Hub checkpoint conflict (409) — lease contention after scale-out. Fix partition ownership and upgrade the SDK.",
    },
}


def _render_ai_insight(log):
    """Render the GPT-4o AI insight card for a log entry using st.html()."""
    insight = AI_INSIGHTS.get(log["operation"])
    if not insight:
        st.info("No AI insight available for this operation type.")
        return

    rca_items = "".join(
        f"<li style='margin-bottom:7px'>{r}</li>" for r in insight["rca"]
    )
    rec_items = "".join(
        f"<li style='margin-bottom:7px'>{r}</li>" for r in insight["recommendations"]
    )

    st.html(f"""
    <div class="ai-insight-card">
      <div class="ai-insight-header">
        <span style="font-size:18px">&#x1F916;</span>
        <span class="ai-badge">AI Agent</span>
        <span class="ai-agent-label">PulseOps AI Search Agent</span>
        <span class="ai-model-tag">&#x26A1; GPT-4o</span>
      </div>
      <div class="ai-insight-body">

        <div class="ai-section-title ai-meaning">&#x1F50E; What This Error Means</div>
        <div class="ai-meaning-text">{insight["meaning"]}</div>

        <div class="ai-section-title ai-rca">&#x1F6A8; Root Cause Analysis</div>
        <div class="ai-rca-list">
          <ul style="margin:0;padding-left:20px">{rca_items}</ul>
        </div>

        <div class="ai-section-title ai-rec">&#x1F6E0; Recommendations</div>
        <div class="ai-rec-list">
          <ul style="margin:0;padding-left:20px">{rec_items}</ul>
        </div>

        <div class="ai-section-title ai-summary">&#x2705; Summary</div>
        <div class="ai-summary-text">{insight["summary"]}</div>

      </div>
    </div>
    """)


# ── Page header ────────────────────────────────────────────────────────────────
st.markdown("## 📋 Application Logs")
st.caption("Exceptions and traces from Application Insights")

# ── Single compact filter bar ──────────────────────────────────────────────────
fc1, fc2, fc3, fc4 = st.columns([3, 2, 2, 2])
with fc1:
    all_apps = ["All Applications"] + [a["applicationName"] for a in APPLICATIONS]
    selected_app = st.selectbox("App", all_apps, label_visibility="collapsed")
with fc2:
    time_range = st.selectbox("Range", ["Last 1h", "Last 6h", "Last 24h", "Last 7d"],
                               index=2, label_visibility="collapsed")
with fc3:
    level_f = st.selectbox("Level", ["All Levels", "Error", "Warning", "Info"],
                            label_visibility="collapsed")
with fc4:
    app_f2 = st.selectbox("App2", ["All Apps"] + [a["applicationName"] for a in APPLICATIONS],
                           label_visibility="collapsed")

st.markdown("---")

# ── Filter helpers ─────────────────────────────────────────────────────────────
def filter_logs(logs):
    return logs if selected_app == "All Applications" else [l for l in logs if l["application"] == selected_app]

exceptions = filter_logs(LOGS_EXCEPTIONS)
traces      = filter_logs(LOGS_TRACES)

tab_exc, tab_traces = st.tabs([f"❌ Exceptions ({len(exceptions)})", f"ℹ️ Traces ({len(traces)})"])

# ── Row CSS classes ────────────────────────────────────────────────────────────
ROW_CLS  = {"Error": "log-row-error",   "Warning": "log-row-warning", "Info": "log-row-info"}
LVL_CLS  = {"Error": "lvl-err",         "Warning": "lvl-warn",        "Info": "lvl-info"}
LVL_ICON = {"Error": "✕ Error",         "Warning": "⚠ Warning",       "Info": "ℹ Info"}


def render_log_table(logs, show_expand=True):
    if not logs:
        st.info("No log entries for the selected filters.")
        return

    for log in logs:
        row_cls = ROW_CLS.get(log["level"], "")
        lvl_cls = LVL_CLS.get(log["level"], "")
        lvl_lbl = LVL_ICON.get(log["level"], log["level"])

        # ── Compact single-line row ────────────────────────────────────────────
        st.html(f"""
        <div class="log-row {row_cls}">
          <span class="log-ts">{log['timestamp']}</span>
          <span class="log-lvl {lvl_cls}">{lvl_lbl}</span>
          <span class="log-app">{log['application']}</span>
          <span class="log-op">{log['operation']}</span>
          <span class="log-msg">{log['message']}</span>
        </div>
        """)

        # ── Expandable detail panel ────────────────────────────────────────────
        if show_expand and log.get("details"):
            with st.expander("🔍 Stack trace & AI insight"):
                st.code(log["details"], language="text")

                key = ("ai_" + log["timestamp"].replace(" ", "_").replace(":", "")
                       + "_" + log["operation"])
                if key not in st.session_state:
                    st.session_state[key] = False

                label    = "🤖 Hide AI Insight" if st.session_state[key] else "🤖 AI Insight"
                btn_type = "secondary"           if st.session_state[key] else "primary"

                if st.button(label, key=f"btn_{key}", type=btn_type,
                             help="Powered by PulseOps AI Search Agent · GPT-4o"):
                    st.session_state[key] = not st.session_state[key]
                    st.rerun()

                if st.session_state[key]:
                    _render_ai_insight(log)


with tab_exc:
    shown = [
        l for l in exceptions
        if (level_f in ("All Levels", l["level"]))
        and (app_f2 in ("All Apps", l["application"]))
    ]
    st.caption(f"{len(shown)} entries")
    render_log_table(shown)

with tab_traces:
    st.caption(f"{len(traces)} entries")
    render_log_table(traces, show_expand=False)
