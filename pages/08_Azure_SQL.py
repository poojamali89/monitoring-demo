import streamlit as st
import plotly.graph_objects as go
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup
from utils.mock_data import APPLICATIONS, DATABASES, get_db_procedure_history

page_setup("Databases", "💾")

# ── Page CSS ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  .db-grid { display:grid; grid-template-columns:repeat(5,1fr); gap:12px; margin-bottom:4px; }
  .db-card {
    border-radius:10px; padding:14px 16px; background:#fff;
    box-shadow:0 2px 10px rgba(0,40,100,.07);
    border:1px solid #dce7f3; box-sizing:border-box;
    display:flex; flex-direction:column; gap:6px;
  }
  .db-card-name  { font-size:14px; font-weight:700; color:#003865; }
  .db-card-used  { font-size:11px; color:#5a738e; }
  .db-storage-bar-track { background:#eef2f7; border-radius:4px; height:7px; width:100%; }
  .db-storage-bar-fill  { height:7px; border-radius:4px; transition:width .4s; }
  .db-storage-label { font-size:11px; font-weight:600; }
  .db-err-pill {
    display:inline-block; font-size:11px; font-weight:700;
    padding:2px 10px; border-radius:20px;
  }
  .db-context-box {
    background:#f4f8fd; border-left:4px solid #0057a8;
    border-radius:0 8px 8px 0; padding:10px 14px;
    font-size:13px; color:#003865; margin-bottom:4px;
  }
  .db-context-app { font-weight:700; font-size:14px; margin-bottom:3px; color:#003865; }
  .db-context-desc { color:#4a6282; font-size:12.5px; line-height:1.5; }
  .fail-card {
    background:#fff5f3; border:1px solid #fbbcb0;
    border-left:4px solid #de350b; border-radius:8px;
    padding:12px 14px; margin-bottom:6px;
  }
  .fail-proc  { font-size:13px; font-weight:700; color:#de350b; margin-bottom:4px; }
  .fail-meta  { font-size:11px; color:#7a3025; margin-bottom:6px; }
  .fail-error { font-size:12px; color:#5c2017; background:#fdecea;
                border-radius:5px; padding:6px 10px; font-family:monospace; line-height:1.5; }
  .proc-table { width:100%; border-collapse:collapse; font-size:13px; }
  .proc-table th {
    background:linear-gradient(90deg,#003865,#0057a8); color:#fff;
    padding:9px 12px; font-weight:600; font-size:12px; letter-spacing:.3px; text-align:left;
  }
  .proc-table td { padding:8px 12px; border-bottom:1px solid #eef2f7; vertical-align:middle; }
  .proc-table tr:hover td { background:#f4f8fd; }
  .proc-table tr.row-fail td { background:#fff5f3; }
  .s-ok   { color:#00875a; font-weight:700; font-size:12px; }
  .s-fail { color:#de350b; font-weight:700; font-size:12px; }
  .dur-ok   { color:#003865; }
  .dur-warn { color:#ff8b00; font-weight:600; }
  .dur-slow { color:#de350b; font-weight:700; }

  /* ── AI insight card ───────────────────────────────────────── */
  .ai-insight-card {
    border:1px solid #dee2e6; border-radius:10px;
    overflow:hidden; margin-top:10px;
    box-shadow:0 2px 8px rgba(0,0,0,0.07);
  }
  .ai-insight-header {
    background:linear-gradient(90deg,#1a1a2e 0%,#16213e 60%,#0f3460 100%);
    padding:8px 14px; display:flex; align-items:center; gap:10px;
  }
  .ai-badge      { background:linear-gradient(135deg,#667eea,#764ba2); color:#fff;
                   font-size:10px; font-weight:700; padding:2px 8px; border-radius:10px;
                   letter-spacing:.8px; text-transform:uppercase; }
  .ai-agent-label { color:#a8b2d8; font-size:12px; font-weight:600; }
  .ai-model-tag   { color:#64ffda; font-size:11px; font-weight:600; margin-left:auto; }
  .ai-insight-body { background:#f8f9ff; padding:14px 16px; }
  .ai-section-title { font-size:11px; font-weight:700; text-transform:uppercase;
                      letter-spacing:.8px; margin-bottom:5px; margin-top:12px; }
  .ai-section-title:first-child { margin-top:0; }
  .ai-meaning { color:#0f3460; }
  .ai-rca     { color:#c0392b; }
  .ai-rec     { color:#e67e22; }
  .ai-summary { color:#1a6634; }
  .ai-meaning-text { font-size:13px; color:#212529; background:#fff;
    border-left:3px solid #667eea; padding:7px 11px; border-radius:0 6px 6px 0; line-height:1.55; }
  .ai-rca-list, .ai-rec-list { font-size:12.5px; color:#212529; background:#fff;
    padding:7px 11px; border-radius:0 6px 6px 0; line-height:1.7; }
  .ai-rca-list { border-left:3px solid #e74c3c; }
  .ai-rec-list { border-left:3px solid #e67e22; }
  .ai-summary-text { font-size:13px; color:#1a6634; background:#eafaf1;
    border:1px solid #b7e4c7; padding:7px 11px; border-radius:6px; font-weight:600; }
</style>
""", unsafe_allow_html=True)

# ── AI Insights keyed by error pattern ────────────────────────────────────────
DB_AI_INSIGHTS = {
    "Timeout": {
        "meaning": "The stored procedure exceeded the configured <strong>command timeout</strong> before the server returned a response. This indicates the query is taking longer than expected, typically due to missing indexes, lock contention, or an oversized result set.",
        "rca": [
            "<strong>Missing index on a join or filter column</strong> — the execution plan is performing a full table scan on a large table instead of an index seek.",
            "<strong>Lock contention / blocking</strong> — another transaction is holding a lock on a resource this procedure needs, causing it to wait until timeout.",
            "<strong>Oversized result set</strong> — the procedure is returning or processing far more rows than expected due to missing WHERE clause filters or bad parameter sniffing.",
        ],
        "recommendations": [
            "Run <code>SELECT * FROM sys.dm_exec_requests WHERE blocking_session_id &lt;&gt; 0</code> to identify blocking chains.",
            "Use <strong>SQL Server Query Store</strong> or <strong>Execution Plan</strong> to find full table scans and add covering indexes.",
            "Increase the command timeout temporarily as a workaround while the root cause is addressed.",
            "Consider breaking long-running procedures into smaller batches using <code>TOP(N)</code> or pagination logic.",
        ],
        "summary": "Procedure timed out — likely caused by a missing index, blocking transaction, or oversized result set. Investigate execution plan and blocking sessions immediately.",
    },
    "PRIMARY KEY": {
        "meaning": "A <strong>primary key constraint violation</strong> occurred — the procedure attempted to insert a row with a key value that already exists in the table. This is a data integrity error caused by duplicate record processing.",
        "rca": [
            "<strong>Duplicate data in source system</strong> — the upstream data feed or ETL job is sending the same record more than once without deduplication.",
            "<strong>Procedure called multiple times concurrently</strong> — concurrent executions are racing to insert the same key, with the second failing the constraint check.",
            "<strong>Missing UPSERT (MERGE) logic</strong> — the procedure uses a plain <code>INSERT</code> instead of <code>MERGE</code> or <code>INSERT ... ON CONFLICT</code>, which doesn't handle re-runs.",
        ],
        "recommendations": [
            "Replace <code>INSERT INTO</code> with a <code>MERGE</code> statement or <code>INSERT ... WHERE NOT EXISTS</code> pattern to handle duplicates gracefully.",
            "Add deduplication logic in the ETL pipeline before records reach this procedure.",
            "Add a try-catch block to handle constraint violations and log duplicates for audit rather than failing the batch.",
            "Check for concurrent executions using <code>sys.dm_exec_sessions</code> and add an application-level mutex if needed.",
        ],
        "summary": "Primary key violation — duplicate record being inserted. Replace INSERT with MERGE/upsert logic and add deduplication in the upstream ETL pipeline.",
    },
    "transaction log": {
        "meaning": "The <strong>database transaction log is full</strong>. SQL Server cannot commit any more transactions until the log is truncated or expanded. This is typically caused by a log backup not running, an open long-running transaction, or a log file not configured for auto-growth.",
        "rca": [
            "<strong>Log backup job not running</strong> — in FULL recovery model, the transaction log grows until a log backup truncates it. A missed backup fills the log.",
            "<strong>Long-running open transaction</strong> — an uncommitted transaction is holding the active log portion, preventing truncation even after a backup.",
            "<strong>Log file auto-growth disabled or too small</strong> — the log file has no room to grow and auto-growth is either disabled or set to an inadequate increment.",
        ],
        "recommendations": [
            "Run a manual log backup immediately: <code>BACKUP LOG [dbname] TO DISK = 'nul'</code> (or to a backup device) to free log space.",
            "Identify open transactions: <code>DBCC OPENTRAN</code> and commit or roll back the oldest active transaction.",
            "Increase the log file size or enable auto-growth: <code>ALTER DATABASE [dbname] MODIFY FILE (NAME=log, SIZE=2GB, FILEGROWTH=256MB)</code>.",
            "Set up an automated log backup schedule (every 15–30 min in FULL recovery) and monitor log space via <code>sys.dm_db_log_space_usage</code>.",
        ],
        "summary": "Transaction log full — run an immediate log backup, identify and close any open transactions, and ensure the log backup schedule is running every 15–30 minutes.",
    },
    "deadlock": {
        "meaning": "A <strong>deadlock</strong> occurred — two concurrent transactions were each waiting for a lock held by the other, causing SQL Server to terminate one of them as the deadlock victim. This procedure was chosen as the victim and rolled back.",
        "rca": [
            "<strong>Inconsistent lock acquisition order</strong> — two procedures access the same tables in a different order, creating a circular lock dependency.",
            "<strong>Long-running transactions holding row-level locks</strong> — large update/delete operations hold locks for an extended time, increasing deadlock probability.",
            "<strong>Missing indexes forcing table scans</strong> — without row-level index seeks, SQL Server escalates to page or table locks, widening the deadlock window.",
        ],
        "recommendations": [
            "Enable <strong>Read Committed Snapshot Isolation (RCSI)</strong> on the database to eliminate most read/write deadlocks: <code>ALTER DATABASE [dbname] SET READ_COMMITTED_SNAPSHOT ON</code>.",
            "Standardise the order in which all procedures acquire locks on shared tables.",
            "Add a <strong>retry loop</strong> in the application or procedure: catch error 1205 and rerun up to 3 times with a short delay.",
            "Analyse the deadlock XML from <code>sys.event_log</code> or Extended Events to identify the exact lock chains.",
        ],
        "summary": "Deadlock — procedure was the victim of a circular lock dependency. Enable RCSI, standardise lock order across procedures, and add a retry loop for error 1205.",
    },
    "NULL": {
        "meaning": "A <strong>NOT NULL constraint violation</strong> — the procedure attempted to insert a NULL value into a column that does not allow nulls. This is a data quality issue where a required field is missing from the input data.",
        "rca": [
            "<strong>Missing required field in source data</strong> — the upstream system or ETL job is not populating a mandatory column, sending NULL instead of a valid value.",
            "<strong>No input validation in the procedure</strong> — the procedure does not validate input parameters before attempting the insert, allowing NULLs to reach the constraint.",
            "<strong>Schema change not propagated</strong> — a column was made NOT NULL in production but the application or ETL mapping was not updated to supply a value.",
        ],
        "recommendations": [
            "Add a <code>COALESCE</code> or <code>ISNULL</code> guard in the procedure to substitute a default value for NULL inputs.",
            "Add a pre-insert validation block: <code>IF @param IS NULL RAISERROR('Required field missing', 16, 1)</code> with a meaningful message.",
            "Audit the upstream data source to identify why the field is arriving as NULL and fix the source mapping.",
            "Consider adding a default constraint to the column if a business-meaningful default value exists.",
        ],
        "summary": "NULL constraint violation — a required column is receiving NULL from upstream. Add COALESCE defaults in the procedure and fix the source data mapping.",
    },
    "Conversion failed": {
        "meaning": "A <strong>data type conversion failure</strong> occurred — the procedure received a value (e.g. a string) that cannot be cast to the expected column type (e.g. INT). This indicates a schema mismatch between the source data and the database table.",
        "rca": [
            "<strong>Upstream schema change</strong> — a source system changed the data type or format of a field (e.g. from integer ID to a string GUID) without coordinating with downstream consumers.",
            "<strong>Invalid characters in numeric fields</strong> — source data contains non-numeric characters (commas, currency symbols, empty strings) in fields mapped to numeric columns.",
            "<strong>Implicit conversion in T-SQL</strong> — the procedure relies on SQL Server's implicit conversion which fails when the string is not a valid number.",
        ],
        "recommendations": [
            "Add explicit <code>TRY_CAST</code> or <code>TRY_CONVERT</code> with a fallback: <code>TRY_CAST(@val AS INT)</code> returns NULL instead of throwing.",
            "Add a data validation step before the insert to filter or quarantine records with non-convertible values.",
            "Coordinate with the upstream team to enforce a typed schema contract and reject invalid formats at source.",
            "Log failed conversions to an audit table rather than failing the whole batch.",
        ],
        "summary": "Type conversion failure — source data contains a value incompatible with the target column type. Use TRY_CAST for safety and fix the upstream schema mapping.",
    },
    "Invalid object": {
        "meaning": "The procedure references a <strong>table, view, or object that does not exist</strong> in the database. This is typically caused by a missing migration, an object renamed or dropped, or the procedure running against the wrong database context.",
        "rca": [
            "<strong>Missing database migration</strong> — a schema migration that creates or renames the referenced object was not applied to this environment.",
            "<strong>Object renamed or dropped</strong> — a refactoring change renamed or removed the table/view but did not update all stored procedures that reference it.",
            "<strong>Wrong database context</strong> — the procedure is executing in the wrong database (e.g., master or a dev database) due to a misconfigured connection string.",
        ],
        "recommendations": [
            "Verify the object exists: <code>SELECT * FROM sys.objects WHERE name = 'object_name'</code>.",
            "Check whether a pending migration script needs to be applied: review the migration history table.",
            "Confirm the connection string points to the correct database and the procedure is not using an unqualified reference.",
            "Add schema validation tests to the CI/CD pipeline to catch missing objects before deployment.",
        ],
        "summary": "Invalid object reference — the table or view does not exist. Check for missing migrations, renamed objects, or a wrong database context in the connection string.",
    },
    "Arithmetic overflow": {
        "meaning": "An <strong>arithmetic overflow</strong> occurred — a calculated value exceeded the maximum range of the target data type (e.g. INT max is ~2.1 billion). The procedure needs to be updated to use a wider data type.",
        "rca": [
            "<strong>INT column storing values exceeding 2,147,483,647</strong> — a counter, ID, or aggregation has grown beyond the INT range.",
            "<strong>Multiplication or aggregation overflowing</strong> — the procedure performs arithmetic on INT columns without casting to BIGINT first, overflowing the intermediate result.",
            "<strong>Implicit narrowing cast</strong> — a result computed as BIGINT is being inserted into an INT column without an explicit cast check.",
        ],
        "recommendations": [
            "Alter the overflowing column to <code>BIGINT</code>: <code>ALTER TABLE dbo.tablename ALTER COLUMN col BIGINT</code>.",
            "Wrap arithmetic operations in explicit casts: <code>CAST(col1 AS BIGINT) * CAST(col2 AS BIGINT)</code>.",
            "Add a data range check alert when values approach 80% of INT max (~1.7 billion).",
            "Review all INT identity columns — if they're approaching the limit, migrate to BIGINT or SEQUENCE.",
        ],
        "summary": "Arithmetic overflow — a value exceeded INT range. Alter affected columns to BIGINT and add explicit casts around arithmetic expressions.",
    },
}

def _get_db_insight(error_msg: str) -> dict | None:
    """Match an error message to the closest AI insight by keyword."""
    keywords = {
        "Timeout":          "Timeout",
        "PRIMARY KEY":      "PRIMARY KEY",
        "transaction log":  "transaction log",
        "deadlock":         "deadlock",
        "NULL":             "NULL",
        "Conversion failed":"Conversion failed",
        "Invalid object":   "Invalid object",
        "Arithmetic overflow": "Arithmetic overflow",
    }
    for kw, key in keywords.items():
        if kw.lower() in error_msg.lower():
            return DB_AI_INSIGHTS.get(key)
    return None

def _render_db_ai_insight(error_msg: str, proc_name: str):
    insight = _get_db_insight(error_msg)
    if not insight:
        st.info("No AI insight available for this error type.")
        return
    rca_items = "".join(f"<li style='margin-bottom:7px'>{r}</li>" for r in insight["rca"])
    rec_items = "".join(f"<li style='margin-bottom:7px'>{r}</li>" for r in insight["recommendations"])
    st.html(f"""
    <div class="ai-insight-card">
      <div class="ai-insight-header">
        <span style="font-size:18px">&#x1F916;</span>
        <span class="ai-badge">AI Agent</span>
        <span class="ai-agent-label">PulseOps AI — {proc_name}</span>
        <span class="ai-model-tag">&#x26A1; GPT-4o</span>
      </div>
      <div class="ai-insight-body">
        <div class="ai-section-title ai-meaning">&#x1F50E; What This Error Means</div>
        <div class="ai-meaning-text">{insight["meaning"]}</div>
        <div class="ai-section-title ai-rca">&#x1F6A8; Root Cause Analysis</div>
        <div class="ai-rca-list"><ul style="margin:0;padding-left:20px">{rca_items}</ul></div>
        <div class="ai-section-title ai-rec">&#x1F6E0; Recommendations</div>
        <div class="ai-rec-list"><ul style="margin:0;padding-left:20px">{rec_items}</ul></div>
        <div class="ai-section-title ai-summary">&#x2705; Summary</div>
        <div class="ai-summary-text">{insight["summary"]}</div>
      </div>
    </div>
    """)

# ── Helpers ────────────────────────────────────────────────────────────────────
STATUS_COLOR  = {"Green": "#00875a", "Yellow": "#ff8b00", "Red": "#de350b", "Grey": "#42526e"}
STATUS_LABEL  = {"Green": "● Healthy", "Yellow": "▲ Degraded", "Red": "✕ Critical", "Grey": "— Unknown"}
STORAGE_COLOR = lambda p: "#de350b" if p >= 85 else "#ff8b00" if p >= 70 else "#0057a8"

def app_context(used_by: str):
    """Find application records whose name appears in used_by string."""
    matches = [a for a in APPLICATIONS
               if a["applicationName"].lower() in used_by.lower()
               or used_by.lower() in a["applicationName"].lower()
               or used_by.lower() in ("all iaas apps", "all web apps", "all teams")]
    if "all iaas apps" in used_by.lower():
        matches = [a for a in APPLICATIONS if a["type"] == "IaaS Platform"]
    elif "all web apps" in used_by.lower() or "all teams" in used_by.lower():
        matches = [a for a in APPLICATIONS if a["type"] == "Web App"]
    return matches[:3]  # cap at 3

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("## 💾 Databases")
st.caption("Stored procedure execution monitoring · failed query diagnostics · per-database health")

# ── Platform KPIs ──────────────────────────────────────────────────────────────
total_dbs   = len(DATABASES)
critical_db = sum(1 for d in DATABASES if d["status"] == "Red")
degraded_db = sum(1 for d in DATABASES if d["status"] == "Yellow")
total_errs  = sum(d["databaseErrorsCount"] for d in DATABASES)
high_stor   = sum(1 for d in DATABASES if d["storagePercent"] >= 85)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Databases",         total_dbs)
k2.metric("🔴 Critical",       critical_db, delta="immediate action" if critical_db else None)
k3.metric("🟡 Degraded",       degraded_db)
k4.metric("⚠️ DB Errors",      total_errs,  delta="active errors" if total_errs else None)
k5.metric("💾 High Storage",   high_stor,   delta="≥85% capacity" if high_stor else None)

st.markdown("---")

# ── Database health grid ───────────────────────────────────────────────────────
st.markdown("#### Database Health Overview")

grid_html = '<div class="db-grid">'
for db in DATABASES:
    s      = db["status"]
    sc     = STATUS_COLOR.get(s, "#42526e")
    sp     = db["storagePercent"]
    fc     = STORAGE_COLOR(sp)
    errs   = db["databaseErrorsCount"]
    err_bg = "#fdecea" if errs > 5 else "#fff4e0" if errs > 0 else "#e6f4ea"
    err_cl = "#de350b" if errs > 5 else "#ff8b00" if errs > 0 else "#00875a"
    grid_html += f"""
  <div class="db-card" style="border-top:3px solid {sc}">
    <div class="db-card-name">{db['databaseName']}</div>
    <div class="db-card-used">Used by: {db['used_by']}</div>
    <div style="font-size:11px;font-weight:700;color:{sc}">{STATUS_LABEL.get(s,'')}</div>
    <div>
      <div style="display:flex;justify-content:space-between;margin-bottom:3px">
        <span class="db-storage-label" style="color:{fc}">Storage</span>
        <span class="db-storage-label" style="color:{fc}">{sp}%</span>
      </div>
      <div class="db-storage-bar-track">
        <div class="db-storage-bar-fill" style="width:{sp}%;background:{fc}"></div>
      </div>
    </div>
    <div>
      <span class="db-err-pill" style="background:{err_bg};color:{err_cl}">
        {errs} error{"s" if errs != 1 else ""}
      </span>
    </div>
  </div>"""
grid_html += "</div>"
st.html(grid_html)

st.markdown("---")

# ── Per-database detail ────────────────────────────────────────────────────────
st.markdown("#### Database Detail — Procedure Execution Monitor")

selected_db = st.selectbox(
    "Select database",
    [d["databaseName"] for d in DATABASES],
    label_visibility="collapsed",
)

db_rec = next(d for d in DATABASES if d["databaseName"] == selected_db)
df     = get_db_procedure_history(selected_db)

total_runs  = len(df)
success_cnt = int((df["Status"] == "Success").sum())
failed_cnt  = int((df["Status"] == "Failed").sum())
avg_dur     = int(df["Duration (ms)"].mean())
max_dur     = int(df["Duration (ms)"].max())
fail_rate   = round(failed_cnt / max(total_runs, 1) * 100, 1)

# ── App context banner ─────────────────────────────────────────────────────────
ctx_apps = app_context(db_rec["used_by"])
if ctx_apps:
    ctx_parts = " &nbsp;|&nbsp; ".join(
        f'<strong>{a["applicationName"]}</strong> <span style="color:#5a738e;font-size:12px">'
        f'({a["type"]})</span> — {a["description"].strip()}'
        for a in ctx_apps
    )
    st.markdown(
        f'<div class="db-context-box">'
        f'<div class="db-context-app">Application Context</div>'
        f'<div class="db-context-desc">{ctx_parts}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

# ── DB sub-KPIs ────────────────────────────────────────────────────────────────
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Total Runs",    total_runs)
m2.metric("✅ Success",    success_cnt)
m3.metric("❌ Failed",     failed_cnt,  delta=f"{fail_rate}% fail rate" if failed_cnt else None)
m4.metric("Avg Duration",  f"{avg_dur:,} ms")
m5.metric("Peak Duration", f"{max_dur:,} ms")

# ── Tabs: Failed | All history | Duration chart ────────────────────────────────
tab_fail, tab_all, tab_chart = st.tabs([
    f"🔴 Failed Procedures ({failed_cnt})",
    f"📋 All Executions ({total_runs})",
    "📈 Duration Trend",
])

# ── Failed tab ─────────────────────────────────────────────────────────────────
with tab_fail:
    failed_df = df[df["Status"] == "Failed"].reset_index(drop=True)
    if failed_df.empty:
        st.success("No failed procedure executions recorded for this database.")
    else:
        st.markdown(
            f'<div style="background:#fdecea;border:1px solid #fbbcb0;border-radius:8px;'
            f'padding:10px 14px;margin-bottom:12px;font-size:13px;color:#7a2019">'
            f'⚠️ &nbsp;<strong>{len(failed_df)} failed execution{"s" if len(failed_df)>1 else ""}</strong>'
            f' detected — review errors and queries below</div>',
            unsafe_allow_html=True,
        )
        for idx, row in failed_df.iterrows():
            st.markdown(f"""
            <div class="fail-card">
              <div class="fail-proc">✕ {row['Procedure']}</div>
              <div class="fail-meta">
                🕐 {row['Timestamp']} &nbsp;·&nbsp;
                ⏱ {row['Duration (ms)']:,} ms &nbsp;·&nbsp;
                👤 {row['Executed By']}
              </div>
              <div class="fail-error">{row['Error Message']}</div>
            </div>
            """, unsafe_allow_html=True)

            col_sql, col_ai = st.columns([1, 1])
            with col_sql:
                with st.expander("📄 View full SQL query"):
                    st.code(row["Query"], language="sql")

            ai_key = f"db_ai_{selected_db}_{idx}"
            if ai_key not in st.session_state:
                st.session_state[ai_key] = False

            with col_ai:
                label    = "🤖 Hide AI Insight" if st.session_state[ai_key] else "🤖 AI Insight"
                btn_type = "secondary"           if st.session_state[ai_key] else "primary"
                if st.button(label, key=f"btn_{ai_key}", type=btn_type,
                             help="Powered by PulseOps AI · GPT-4o"):
                    st.session_state[ai_key] = not st.session_state[ai_key]
                    st.rerun()

            if st.session_state[ai_key]:
                _render_db_ai_insight(row["Error Message"], row["Procedure"])

# ── All executions tab ─────────────────────────────────────────────────────────
with tab_all:
    def dur_cls(d):
        return "dur-slow" if d > 10000 else "dur-warn" if d > 3000 else "dur-ok"

    tbl = '<table class="proc-table"><thead><tr>'
    tbl += "<th>Timestamp</th><th>Procedure</th><th>Status</th>"
    tbl += "<th>Duration</th><th>Rows Affected</th><th>Executed By</th></tr></thead><tbody>"

    for _, row in df.iterrows():
        is_fail  = row["Status"] == "Failed"
        row_cls  = "row-fail" if is_fail else ""
        s_cls    = "s-fail" if is_fail else "s-ok"
        s_lbl    = "✕ Failed" if is_fail else "✓ Success"
        d_cls    = dur_cls(row["Duration (ms)"])
        rows_fmt = "—" if is_fail else f"{int(row['Rows Affected']):,}"
        tbl += f"""<tr class="{row_cls}">
          <td style="color:#5a738e;font-size:12px">{row['Timestamp']}</td>
          <td><code style="font-size:12px;color:#003865">{row['Procedure']}</code></td>
          <td><span class="{s_cls}">{s_lbl}</span></td>
          <td><span class="{d_cls}">{int(row['Duration (ms)']):,} ms</span></td>
          <td style="color:#4a6282">{rows_fmt}</td>
          <td style="color:#5a738e;font-size:12px">{row['Executed By']}</td>
        </tr>"""
        if is_fail and row.get("Error Message"):
            tbl += f"""<tr class="row-fail">
              <td colspan="6" style="padding:4px 12px 10px;font-size:11px;color:#7a2019;
                                     font-family:monospace;background:#fff5f3">
                ↳ {row['Error Message']}</td></tr>"""

    tbl += "</tbody></table>"
    st.html(tbl)

# ── Duration chart tab ─────────────────────────────────────────────────────────
with tab_chart:
    df_sorted = df.sort_values("Timestamp").reset_index(drop=True)
    colors = ["#de350b" if s == "Failed" else "#0057a8"
              for s in df_sorted["Status"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_sorted["Timestamp"],
        y=df_sorted["Duration (ms)"],
        marker_color=colors,
        text=df_sorted["Procedure"].str.replace("sp_", "", regex=False),
        textposition="outside",
        textfont=dict(size=9),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Duration: %{y:,} ms<br>"
            "Time: %{x}<extra></extra>"
        ),
    ))
    fig.add_hline(y=3000, line_dash="dot", line_color="#ff8b00",
                  annotation_text="3 s warning", annotation_position="top right",
                  annotation_font_size=11)
    fig.add_hline(y=10000, line_dash="dash", line_color="#de350b",
                  annotation_text="10 s critical", annotation_position="top right",
                  annotation_font_size=11)
    fig.update_layout(
        height=340,
        margin=dict(l=0, r=0, t=30, b=0),
        plot_bgcolor="#fff", paper_bgcolor="#fff",
        xaxis=dict(showgrid=False, title=""),
        yaxis=dict(gridcolor="#f0f4f8", title="Duration (ms)"),
        showlegend=False,
        title=dict(
            text=f"Procedure Execution Duration — {selected_db}",
            font=dict(size=13, color="#003865"), x=0,
        ),
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Procedure breakdown summary ────────────────────────────────────────────
    st.markdown("#### Procedure Summary")
    proc_summary = (
        df.groupby("Procedure")
        .agg(Runs=("Status", "count"),
             Failed=("Status", lambda x: (x == "Failed").sum()),
             Avg_ms=("Duration (ms)", "mean"),
             Max_ms=("Duration (ms)", "max"))
        .reset_index()
        .sort_values("Failed", ascending=False)
    )

    summary_html = """<table class="proc-table">
  <thead><tr>
    <th>Procedure</th><th>Total Runs</th><th>Failed</th>
    <th>Avg Duration</th><th>Peak Duration</th><th>Health</th>
  </tr></thead><tbody>"""
    for _, r in proc_summary.iterrows():
        health_color = "#de350b" if r.Failed > 0 else "#00875a"
        health_label = f"✕ {int(r.Failed)} fail{'s' if r.Failed>1 else ''}" if r.Failed > 0 else "✓ Clean"
        summary_html += f"""<tr>
      <td><code style="font-size:12px;color:#003865">{r['Procedure']}</code></td>
      <td style="color:#4a6282">{int(r.Runs)}</td>
      <td style="color:{'#de350b' if r.Failed>0 else '#00875a'};font-weight:700">{int(r.Failed)}</td>
      <td class="{dur_cls(int(r.Avg_ms))}">{int(r.Avg_ms):,} ms</td>
      <td class="{dur_cls(int(r.Max_ms))}">{int(r.Max_ms):,} ms</td>
      <td style="color:{health_color};font-weight:700;font-size:12px">{health_label}</td>
    </tr>"""
    summary_html += "</tbody></table>"
    st.html(summary_html)
