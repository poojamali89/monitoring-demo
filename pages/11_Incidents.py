import streamlit as st
import plotly.graph_objects as go
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.ui_helpers import page_setup
from utils.mock_data import APPLICATIONS, INCIDENTS

page_setup("Incidents", "🚨")

# ── Page CSS ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Incident row */
  .inc-row {
    display: flex; align-items: baseline; gap: 8px;
    padding: 7px 12px; border-left: 3px solid transparent;
    font-size: 13px; line-height: 1.4; background: #fff;
    border-bottom: 1px solid #f0f2f6;
  }
  .inc-row:hover { background: #f8f9fa; }
  .inc-row-critical { border-left-color: #dc3545; background: #fffafa; }
  .inc-row-high     { border-left-color: #fd7e14; background: #fffcf8; }
  .inc-row-medium   { border-left-color: #ffc107; background: #fffef5; }
  .inc-row-low      { border-left-color: #0dcaf0; background: #f8feff; }

  .inc-id   { color: #6c757d; font-size: 11px; white-space: nowrap; min-width: 76px; font-family: monospace; }
  .inc-ts   { color: #868e96; font-size: 11px; white-space: nowrap; min-width: 120px; }
  .inc-app  { font-weight: 700; color: #212529; white-space: nowrap; min-width: 90px; }
  .inc-cat  { color: #6c757d; font-size: 11px; white-space: nowrap;
              background: #f3f4f6; padding: 1px 5px; border-radius: 3px; }
  .inc-msg  { color: #495057; flex: 1; overflow: hidden;
              text-overflow: ellipsis; white-space: nowrap; }
  .inc-who  { color: #6c757d; font-size: 11px; white-space: nowrap; }

  .sev-badge { font-size: 10px; font-weight: 700; padding: 1px 7px;
               border-radius: 3px; white-space: nowrap; }
  .sev-critical { background:#dc3545; color:#fff; }
  .sev-high     { background:#fd7e14; color:#fff; }
  .sev-medium   { background:#ffc107; color:#000; }
  .sev-low      { background:#0dcaf0; color:#000; }

  /* Tighten gaps */
  div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"],
  div[data-testid="stVerticalBlock"] > div[data-testid="element-container"] {
    margin-bottom: 0 !important;
  }
  details > summary { padding: 4px 10px !important; font-size: 12px !important; }
  .streamlit-expanderContent { padding: 10px 12px !important; }

  /* AI insight card (same as Logs page) */
  .ai-insight-card {
    border: 1px solid #dee2e6; border-radius: 10px;
    overflow: hidden; margin-top: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
  }
  .ai-insight-header {
    background: linear-gradient(90deg, #1a1a2e 0%, #16213e 60%, #0f3460 100%);
    padding: 8px 14px; display: flex; align-items: center; gap: 10px;
  }
  .ai-badge      { background: linear-gradient(135deg,#667eea,#764ba2); color:#fff;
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

# ── AI Insights ────────────────────────────────────────────────────────────────
INCIDENT_AI_INSIGHTS = {
    "NewAccessRequest": {
        "meaning": "A user has raised a <strong>new access request</strong> in ServiceNow. The request has manager approval and is pending fulfilment by the Access Management team. Delay in provisioning blocks the user from performing their job role.",
        "rca": [
            "<strong>Manual provisioning queue</strong> — access requests are processed manually, causing delays during high-volume periods.",
            "<strong>Missing automation</strong> — no automated role assignment workflow exists for this application, requiring human intervention.",
            "<strong>Approval routing delay</strong> — manager approval was received but the ticket was not auto-assigned to the fulfilment group.",
        ],
        "recommendations": [
            "Check the ServiceNow fulfilment queue and assign the ticket to the correct provisioning engineer.",
            "Add the user to the requested Azure AD group via <strong>Azure Portal → Groups → Members → Add</strong>.",
            "Verify the user can access the application and close the ticket with a resolution note.",
            "Consider automating access provisioning using Azure AD entitlement management or Logic Apps for future requests.",
        ],
        "summary": "New access request pending fulfilment — manager has approved. Add user to the Azure AD group and confirm access before closing the ticket.",
    },
    "AccessDenied": {
        "meaning": "A user is receiving <strong>Access Denied (403)</strong> on an application they previously had access to. This is typically caused by accidental removal from an Azure AD security group during a cleanup or role review cycle.",
        "rca": [
            "<strong>Inadvertent group removal</strong> — a scheduled AD group cleanup or offboarding job removed the user from the required security group.",
            "<strong>Role review revoking access</strong> — a periodic access certification may have removed the role without notifying the user.",
            "<strong>Group policy change</strong> — the group's membership rules or conditional access policy may have been updated, excluding the user.",
        ],
        "recommendations": [
            "Check Azure AD group membership for the user and compare against the required group (e.g., <code>VMS_Admin</code>).",
            "Re-add the user to the appropriate group and allow 5–10 minutes for propagation.",
            "Review the group's audit log in Azure AD to identify what removed the user and when.",
            "Raise a change request to prevent future inadvertent removal (e.g., mark user as excluded from cleanup scripts).",
        ],
        "summary": "User lost access due to probable inadvertent group removal. Re-add to the Azure AD group and review the group audit log to prevent recurrence.",
    },
    "VPNIssue": {
        "meaning": "Multiple users are experiencing <strong>intermittent VPN disconnections</strong>, preventing access to internal applications and services. This is a network-level incident likely caused by circuit instability or a gateway configuration issue.",
        "rca": [
            "<strong>WAN circuit instability</strong> — the MPLS or internet circuit serving the affected office may have packet loss or flapping.",
            "<strong>VPN gateway keep-alive timeout</strong> — the gateway idle timeout is too short, dropping sessions with low traffic during certain intervals.",
            "<strong>Firmware or config drift</strong> — a recent update to the VPN gateway or network device may have changed session handling behaviour.",
        ],
        "recommendations": [
            "Check circuit health on the network monitoring portal and open a fault with the ISP if packet loss is detected.",
            "Increase the Cisco AnyConnect <strong>keep-alive interval</strong> and <strong>dead peer detection</strong> timeout on the gateway.",
            "Review gateway logs for <em>Reason 412</em> events and correlate with circuit utilisation graphs.",
            "If the issue persists, failover affected users to the secondary VPN gateway while the primary is investigated.",
        ],
        "summary": "Intermittent VPN disconnections in London office. Check WAN circuit health and increase keep-alive timeout on the gateway. Open ISP fault if packet loss is confirmed.",
    },
    "SSOFailure": {
        "meaning": "All users are receiving <strong>AADSTS50020 — SSO login failure</strong>, indicating that federated user accounts cannot be resolved in the Azure AD tenant. This is a full authentication outage for the affected application.",
        "rca": [
            "<strong>ADFS federation metadata out of sync</strong> — the ADFS token signing certificate may have been renewed without updating Azure AD's federation settings.",
            "<strong>Azure AD Connect sync failure</strong> — the identity synchronisation job may have failed, causing user objects to become stale or missing in Azure AD.",
            "<strong>Conditional access policy change</strong> — a new policy may be blocking federated sign-ins from the ADFS claim.",
        ],
        "recommendations": [
            "Run <code>Get-MsolFederationProperty -DomainName uniperapps.com</code> to check if ADFS token signing certificates are aligned with Azure AD.",
            "In Azure AD Connect, check the sync status and run <code>Start-ADSyncSyncCycle -PolicyType Delta</code> to force a sync.",
            "Review Azure AD Sign-in logs for the specific failure code and correlate with any recent Conditional Access policy changes.",
            "If ADFS certificates have been renewed, update them in Azure AD via <code>Update-MsolFederatedDomain -DomainName uniperapps.com</code>.",
        ],
        "summary": "SSO failure (AADSTS50020) — likely ADFS token certificate mismatch or AAD Connect sync issue. Check federation metadata and force a sync cycle immediately.",
    },
    "SlowApp": {
        "meaning": "Users are experiencing <strong>severely degraded application performance</strong> with page load times 7–10× above the normal baseline. This suggests server-side resource contention, a slow database query, or an infrastructure bottleneck.",
        "rca": [
            "<strong>High CPU on app server</strong> — server CPU at 78% indicates a resource-intensive operation (e.g., a report job or migration) is consuming capacity.",
            "<strong>Unusual session spike</strong> — 312 concurrent sessions at 08:00 is atypical and may indicate a runaway process or bot-like traffic pattern.",
            "<strong>Slow background job competing for resources</strong> — a scheduled job (ETL, report generation) may have started overnight and not yet completed.",
        ],
        "recommendations": [
            "Check Azure App Service metrics for CPU, memory, and request queue length — scale out if CPU is sustained above 70%.",
            "Review Application Insights for slow dependency calls (database, external APIs) using the <strong>Performance</strong> blade.",
            "Identify any scheduled jobs or batch processes running concurrently and reschedule them to off-peak hours.",
            "Enable auto-scale rules on the App Service plan to handle morning traffic ramp-up automatically.",
        ],
        "summary": "Application slow due to high server CPU and unusual session count. Check for runaway background jobs, review dependency traces in App Insights, and scale out if needed.",
    },
    "NewUserOnboarding": {
        "meaning": "A <strong>new employee onboarding access request</strong> has been raised ahead of their start date. Timely provisioning ensures the user is productive from day one and avoids first-day access escalations.",
        "rca": [
            "<strong>No automated onboarding workflow</strong> — access provisioning is initiated manually after HR submits the ticket, introducing delays.",
            "<strong>Multiple systems to provision</strong> — the user requires access to app roles, shared drives, and potentially licensed software — each handled by different teams.",
            "<strong>Pre-start provisioning window</strong> — access should be set up 24–48 hours before the start date to allow time for propagation and testing.",
        ],
        "recommendations": [
            "Create the Azure AD user account and add them to the required groups: <code>React_DataAnalyst_Prod</code> and <code>React_Dashboard_Viewer</code>.",
            "Grant shared drive access to <code>/data/analytics/</code> via the appropriate file server security group.",
            "Send a welcome email with login instructions, MFA setup guide, and IT helpdesk contact.",
            "Consider implementing an automated onboarding workflow via Azure Logic Apps or ServiceNow flow triggered by HR system events.",
        ],
        "summary": "New joiner onboarding pending — provision Azure AD account, app group memberships, and shared drive access before 2026-04-17 start date.",
    },
    "StaleData": {
        "meaning": "Users are seeing <strong>stale data in reports</strong> because the overnight ETL job silently failed to run. This is a data freshness incident — no errors were surfaced, but no data was loaded, leaving reports 32+ hours behind.",
        "rca": [
            "<strong>Silent ETL failure</strong> — the Azure Data Factory pipeline did not generate a failure alert, suggesting it may have been skipped or timed out without logging.",
            "<strong>Missing pipeline monitoring alerts</strong> — no alert is configured on the ADF pipeline for missed runs or zero-record loads.",
            "<strong>Upstream data source unavailable</strong> — the source system may have been offline during the scheduled run window, causing a silent skip.",
        ],
        "recommendations": [
            "Open Azure Data Factory and manually trigger the <code>opralog-daily-refresh</code> pipeline to load the missing data immediately.",
            "Review the pipeline run history and activity logs for the 2026-04-15 01:00 window to identify why no log entry was created.",
            "Add an ADF <strong>failure alert rule</strong> and a <strong>zero-rows alert</strong> to catch silent failures proactively.",
            "Implement a data freshness check in the Opralog app that warns users when the last load exceeds 26 hours.",
        ],
        "summary": "ETL silently failed — 32 hours of missing data. Manually trigger the ADF pipeline, investigate why the run was skipped, and add failure + zero-row alerting.",
    },
    "PasswordReset": {
        "meaning": "A user has been <strong>locked out of their account</strong> due to repeated failed login attempts. This is a standard account lockout incident, typically resolved quickly via self-service password reset (SSPR) or Service Desk intervention.",
        "rca": [
            "<strong>Forgotten password</strong> — most common cause; user attempted login multiple times after forgetting their password.",
            "<strong>Cached credentials on another device</strong> — an old device or browser may be repeatedly sending incorrect credentials, triggering lockout.",
            "<strong>Password recently rotated</strong> — a forced password rotation may not have been applied to all logged-in sessions.",
        ],
        "recommendations": [
            "Unlock the account in Active Directory: <code>Unlock-ADAccount -Identity username</code> and guide the user through SSPR.",
            "Check for <strong>other signed-in sessions</strong> (mobile, cached browser) sending stale credentials and clear them.",
            "Verify the user has enrolled in SSPR to handle future lockouts without Service Desk involvement.",
            "If lockouts are recurring, check for scripts or applications using the account with hard-coded credentials.",
        ],
        "summary": "Account lockout from repeated failed attempts. Unlock via AD or SSPR, check for cached credentials on other devices, and confirm SSPR enrollment.",
    },
    "RoleChange": {
        "meaning": "A user requires a <strong>role upgrade</strong> within an application — typically from read-only to an edit or admin role. The request has manager approval and is awaiting fulfilment.",
        "rca": [
            "<strong>Business requirement change</strong> — the user has taken on new responsibilities requiring elevated access.",
            "<strong>Project assignment</strong> — the user has been added to a project requiring write or administrative permissions.",
            "<strong>Role misconfiguration at onboarding</strong> — the user was provisioned with a lower-privilege role than their job function requires.",
        ],
        "recommendations": [
            "Verify manager approval is recorded in the ServiceNow ticket before making any changes.",
            "Remove the user from the old role group and add them to the new role group in Azure AD.",
            "Confirm with the user that the new permissions are working correctly and close the ticket.",
            "Log the change in the access audit trail as required by security policy.",
        ],
        "summary": "Role upgrade request with manager approval. Remove from old group, add to new group in Azure AD, confirm access, and close ticket with audit note.",
    },
    "NetworkDrive": {
        "meaning": "Users cannot access a <strong>shared network drive or DFS namespace</strong>. This is usually caused by a DNS misconfiguration, a DFS referral failure, or a file server being unreachable.",
        "rca": [
            "<strong>DNS record pointing to wrong IP</strong> — after a server migration, the DNS A record may not have been updated, directing users to the old server.",
            "<strong>DFS namespace server offline</strong> — if the DFS namespace server is down, all referrals to the shares it manages will fail.",
            "<strong>SMB port blocked by firewall</strong> — a firewall or NSG change may have blocked TCP port 445 between user subnets and the file server.",
        ],
        "recommendations": [
            "Run <code>nslookup fileserver-uk</code> from an affected machine to verify the DNS resolution is correct.",
            "Check the DFS Management console to verify the namespace server is online and referrals are active.",
            "Confirm TCP 445 is open between the affected subnet and the file server in any applicable firewall or NSG rules.",
            "If a migration just occurred, update the DNS A record to the new server IP and flush DNS on affected machines.",
        ],
        "summary": "Shared drive inaccessible — check DNS resolution, DFS namespace health, and firewall rules for TCP 445. Most likely a stale DNS record after migration.",
    },
    "MFAIssue": {
        "meaning": "Users are <strong>not receiving MFA codes</strong> via SMS, preventing them from completing login. This is typically caused by an SMS gateway quota being exhausted or a delivery issue with the SMS provider.",
        "rca": [
            "<strong>SMS quota exhausted</strong> — the monthly message allowance on the SMS provider account has been used up.",
            "<strong>SMS provider outage</strong> — the downstream provider (e.g., Twilio) may have an active service disruption.",
            "<strong>Phone number format issue</strong> — users' phone numbers may be stored without country code prefix, causing delivery failures.",
        ],
        "recommendations": [
            "Check the SMS provider dashboard for remaining quota and active incidents. Upgrade the plan or top up credits immediately.",
            "As an interim measure, enable <strong>authenticator app MFA</strong> for affected users to unblock them without SMS.",
            "Verify all phone numbers in Azure AD include the correct international dialling code.",
            "Set up quota alerts on the SMS provider account to notify the team before the limit is reached next month.",
        ],
        "summary": "MFA SMS not delivering — check provider quota and active incidents. Enable authenticator app as fallback. Upgrade SMS plan and add quota alerting.",
    },
    "AppCrash": {
        "meaning": "The application is <strong>crashing during a specific user operation</strong>, typically caused by an unhandled exception in a resource-intensive code path (e.g., large data export, report generation).",
        "rca": [
            "<strong>Memory limit exceeded</strong> — the operation attempts to load a large dataset into memory, exceeding the available heap size.",
            "<strong>No input validation on record size</strong> — the application does not restrict the size of exports or reports, allowing users to trigger the crash.",
            "<strong>Synchronous large operation on a web request</strong> — the operation runs in-process on the web server rather than as an async background job.",
        ],
        "recommendations": [
            "Implement <strong>streaming or chunked processing</strong> for large exports so the full dataset is never held in memory simultaneously.",
            "Add a <strong>row limit validation</strong> before processing starts, with a user-friendly warning message.",
            "Move large export jobs to an <strong>async background queue</strong> (e.g., Azure Service Bus + Azure Function) and notify the user when ready.",
            "Add Application Insights exception tracking on the export endpoint to alert on future crashes proactively.",
        ],
        "summary": "App crashing on large exports due to memory overflow. Implement chunked streaming, add row limit validation, and move large jobs to async background processing.",
    },
    "AccessRevocation": {
        "meaning": "An <strong>access revocation request</strong> has been raised as part of the leaver process. All application access, shared drives, and AD accounts must be disabled promptly to maintain security compliance.",
        "rca": [
            "<strong>Standard leaver process</strong> — this is an expected, controlled action triggered by HR on employee departure.",
            "<strong>Compliance requirement</strong> — ISO 27001 and internal security policy require access to be revoked within 24 hours of the leaving date.",
        ],
        "recommendations": [
            "Disable the AD account and remove the user from all application security groups.",
            "Revoke access to all shared drives and cloud resources, including any personal OneDrive or SharePoint sites.",
            "Set email forwarding to the line manager for the agreed period (typically 30 days).",
            "Document the completed revocations in the ServiceNow ticket as evidence for audit purposes.",
        ],
        "summary": "Leaver access revocation — disable AD account, remove all group memberships and shared drive access, set email forwarding, and document for audit compliance.",
    },
}


def _render_ai_insight(incident):
    insight = INCIDENT_AI_INSIGHTS.get(incident["operation"])
    if not insight:
        st.info("No AI insight available for this incident type.")
        return
    rca_items = "".join(f"<li style='margin-bottom:7px'>{r}</li>" for r in insight["rca"])
    rec_items = "".join(f"<li style='margin-bottom:7px'>{r}</li>" for r in insight["recommendations"])
    st.html(f"""
    <div class="ai-insight-card">
      <div class="ai-insight-header">
        <span style="font-size:18px">&#x1F916;</span>
        <span class="ai-badge">AI Agent</span>
        <span class="ai-agent-label">PulseOps AI Search Agent</span>
        <span class="ai-model-tag">&#x26A1; GPT-4o</span>
      </div>
      <div class="ai-insight-body">
        <div class="ai-section-title ai-meaning">&#x1F50E; What This Incident Means</div>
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


# ── Data splits ────────────────────────────────────────────────────────────────
open_incidents   = [i for i in INCIDENTS if i["status"] == "Open"]
closed_incidents = [i for i in INCIDENTS if i["status"] == "Closed"]

SEV_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
open_incidents   = sorted(open_incidents,   key=lambda x: SEV_ORDER.get(x["severity"], 9))
closed_incidents = sorted(closed_incidents, key=lambda x: x.get("resolvedAt", ""), reverse=True)

# ── Page header ────────────────────────────────────────────────────────────────
st.markdown("## 🚨 Incidents")
st.caption("Open incidents and incidents resolved in the past 7 days")

# ── Aggregates ─────────────────────────────────────────────────────────────────
total_open  = len(open_incidents)
crit_open   = sum(1 for i in open_incidents if i["severity"] == "Critical")
high_open   = sum(1 for i in open_incidents if i["severity"] == "High")
med_open    = sum(1 for i in open_incidents if i["severity"] == "Medium")
low_open    = sum(1 for i in open_incidents if i["severity"] == "Low")
closed_week = len(closed_incidents)

app_names = [a["applicationName"] for a in APPLICATIONS]

# ── Charts row ─────────────────────────────────────────────────────────────────
chart_left, chart_right = st.columns([1, 1])

# ── LEFT: Pie chart — clickable slices filter the panel below ─────────────────
with chart_left:
    pie_labels = ["Critical (Open)", "High (Open)", "Medium (Open)", "Low (Open)", "Closed"]
    pie_values = [crit_open, high_open, med_open, low_open, closed_week]
    pie_colors = ["#de350b", "#ff5630", "#ff8b00", "#0065ff", "#00875a"]

    fig_pie = go.Figure(go.Pie(
        labels=pie_labels,
        values=pie_values,
        hole=0.48,
        marker=dict(colors=pie_colors, line=dict(color="#fff", width=2)),
        textinfo="label+value",
        textfont=dict(size=12),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>",
    ))
    fig_pie.update_layout(
        height=340,
        margin=dict(l=10, r=10, t=44, b=10),
        paper_bgcolor="#fff",
        showlegend=True,
        legend=dict(orientation="v", x=1.01, y=0.5, font=dict(size=11)),
        title=dict(
            text="Incident Breakdown  <span style='font-size:11px;color:#5a738e'>— click a slice to filter</span>",
            font=dict(size=13, color="#003865"), x=0.02,
        ),
        annotations=[dict(
            text=f"<b>{total_open + closed_week}</b><br>Total",
            x=0.5, y=0.5, font_size=15, showarrow=False, font_color="#003865",
        )],
    )
    pie_event = st.plotly_chart(
        fig_pie, use_container_width=True,
        on_select="rerun", key="inc_pie_chart",
        config={"displayModeBar": False},
    )

# ── RIGHT: Horizontal bar — incidents per application ─────────────────────────
with chart_right:
    open_counts   = [sum(1 for i in open_incidents   if i["application"] == a) for a in app_names]
    closed_counts = [sum(1 for i in closed_incidents if i["application"] == a) for a in app_names]

    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        name="Open",
        y=app_names, x=open_counts,
        orientation="h",
        marker=dict(color="#de350b", line=dict(width=0)),
        text=[str(v) if v else "" for v in open_counts],
        textposition="inside", insidetextanchor="middle",
        textfont=dict(size=11, color="#fff"),
        hovertemplate="<b>%{y}</b><br>Open: %{x}<extra></extra>",
    ))
    fig_bar.add_trace(go.Bar(
        name="Closed",
        y=app_names, x=closed_counts,
        orientation="h",
        marker=dict(color="#00875a", line=dict(width=0)),
        text=[str(v) if v else "" for v in closed_counts],
        textposition="inside", insidetextanchor="middle",
        textfont=dict(size=11, color="#fff"),
        hovertemplate="<b>%{y}</b><br>Closed: %{x}<extra></extra>",
    ))
    fig_bar.update_layout(
        barmode="stack",
        height=340,
        margin=dict(l=0, r=30, t=44, b=10),
        paper_bgcolor="#fff", plot_bgcolor="#fff",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=12)),
        xaxis=dict(showgrid=True, gridcolor="#f0f4f8", tickfont=dict(size=11),
                   zeroline=False, title="", dtick=1),
        yaxis=dict(showgrid=False, tickfont=dict(size=12, color="#003865"),
                   autorange="reversed"),
        title=dict(text="Incidents by Application", font=dict(size=13, color="#003865"), x=0.02),
    )
    st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

# ── Panel: shown when a pie slice is clicked ───────────────────────────────────
SEV_C  = {"Critical": "#de350b", "High": "#ff5630", "Medium": "#ff8b00", "Low": "#0065ff"}
SEV_BG = {"Critical": "#fdecea", "High": "#fff0ec", "Medium": "#fff4e0", "Low": "#e8f0ff"}

PIE_LABEL_MAP = {
    "Critical (Open)": ("critical", [i for i in open_incidents if i["severity"] == "Critical"], f"Critical Open Incidents"),
    "High (Open)":     ("high",     [i for i in open_incidents if i["severity"] == "High"],     f"High Severity Open Incidents"),
    "Medium (Open)":   ("medium",   [i for i in open_incidents if i["severity"] == "Medium"],   f"Medium Severity Open Incidents"),
    "Low (Open)":      ("low",      [i for i in open_incidents if i["severity"] == "Low"],      f"Low Severity Open Incidents"),
    "Closed":          ("closed",   closed_incidents,                                            f"Closed Incidents — Past 7 Days"),
}

clicked_label = None
if pie_event and pie_event.selection and pie_event.selection.points:
    clicked_label = pie_event.selection.points[0].get("label", "")

if clicked_label and clicked_label in PIE_LABEL_MAP:
    _, panel_items, panel_title = PIE_LABEL_MAP[clicked_label]

    rows_html = ""
    for inc in panel_items:
        sev  = inc["severity"]
        sc   = SEV_C.get(sev, "#6c757d")
        sbg  = SEV_BG.get(sev, "#f5f5f5")
        resolved = f'<span style="color:#00875a;font-size:11px;margin-top:3px;display:block">✓ Resolved {inc["resolvedAt"]}</span>' if inc.get("resolvedAt") else ""
        rows_html += f"""
        <div style="display:flex;gap:14px;align-items:flex-start;padding:10px 16px;
                    border-bottom:1px solid #eef2f7;background:#fff;border-left:3px solid {sc}">
          <span style="font-family:monospace;font-size:12px;color:#5a738e;
                       white-space:nowrap;min-width:102px;margin-top:2px">{inc['incidentId']}</span>
          <span style="background:{sbg};color:{sc};font-size:10px;font-weight:700;
                       padding:2px 9px;border-radius:10px;white-space:nowrap;margin-top:3px">{sev}</span>
          <span style="background:#eef2f7;color:#5a738e;font-size:10px;font-weight:600;
                       padding:2px 9px;border-radius:10px;white-space:nowrap;margin-top:3px">{inc['application']}</span>
          <div style="flex:1">
            <div style="font-size:13px;font-weight:600;color:#003865;margin-bottom:3px">{inc['title']}</div>
            <div style="font-size:12px;color:#5a738e;line-height:1.5">{inc['description']}</div>
            {resolved}
          </div>
        </div>"""

    panel_body = rows_html if rows_html else '<div style="padding:14px 16px;color:#5a738e;font-size:13px">No incidents in this category.</div>'
    st.html(f"""
    <div style="border:1px solid #dce7f3;border-radius:10px;overflow:hidden;
                box-shadow:0 4px 20px rgba(0,57,130,0.10);margin:14px 0 4px">
      <div style="background:linear-gradient(90deg,#003865,#0057a8);
                  padding:10px 16px;display:flex;align-items:center;gap:10px">
        <span style="color:#fff;font-size:13px;font-weight:700">{panel_title}
          &nbsp;<span style="background:rgba(255,255,255,0.18);border-radius:10px;
            padding:1px 9px;font-size:11px">{len(panel_items)}</span>
        </span>
        <span style="margin-left:auto;color:#7ec8ff;font-size:11px">
          Click the slice again to dismiss
        </span>
      </div>
      {panel_body}
    </div>
    """)

st.markdown("---")

# ── Incident badges helpers ────────────────────────────────────────────────────
SEV_ROW_CLS = {
    "Critical": "inc-row-critical", "High": "inc-row-high",
    "Medium": "inc-row-medium",     "Low": "inc-row-low",
}
SEV_BADGE_CLS = {
    "Critical": "sev-critical", "High": "sev-high",
    "Medium": "sev-medium",     "Low": "sev-low",
}

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab_open, tab_closed = st.tabs([
    f"🔴 Open ({len(open_incidents)})",
    f"✅ Closed — Past 7 Days ({len(closed_incidents)})",
])

# ══════════════════════════════════════════════════════════════════════════════
# OPEN INCIDENTS
# ══════════════════════════════════════════════════════════════════════════════
with tab_open:
    if not open_incidents:
        st.success("No open incidents — all systems healthy.")
    else:
        for inc in open_incidents:
            sev      = inc["severity"]
            row_cls  = SEV_ROW_CLS.get(sev, "")
            badge_cls = SEV_BADGE_CLS.get(sev, "")

            st.html(f"""
            <div class="inc-row {row_cls}">
              <span class="inc-id">{inc['incidentId']}</span>
              <span class="inc-ts">{inc['createdAt']}</span>
              <span class="inc-app">{inc['application']}</span>
              <span class="inc-cat">{inc['category']}</span>
              <span class="sev-badge {badge_cls}">{sev}</span>
              <span class="inc-msg">{inc['title']}</span>
              <span class="inc-who">{inc['assignedTo']}</span>
            </div>
            """)

            with st.expander(f"🔍 Details & AI Insight — {inc['incidentId']}"):
                st.markdown(f"**Description:** {inc['description']}")
                if inc.get("details"):
                    st.code(inc["details"], language="text")

                key = f"ai_inc_{inc['incidentId']}"
                if key not in st.session_state:
                    st.session_state[key] = False

                label    = "🤖 Hide AI Insight" if st.session_state[key] else "🤖 AI Insight"
                btn_type = "secondary"           if st.session_state[key] else "primary"

                if st.button(label, key=f"btn_{key}", type=btn_type,
                             help="Powered by PulseOps AI Search Agent · GPT-4o"):
                    st.session_state[key] = not st.session_state[key]
                    st.rerun()

                if st.session_state[key]:
                    _render_ai_insight(inc)

# ══════════════════════════════════════════════════════════════════════════════
# CLOSED INCIDENTS
# ══════════════════════════════════════════════════════════════════════════════
with tab_closed:
    if not closed_incidents:
        st.info("No incidents closed in the past 7 days.")
    else:
        closed_html = """<style>
  .cl-table { width:100%; border-collapse:collapse; font-size:13.5px; }
  .cl-table th { background:#f8f9fa; padding:9px 14px; border-bottom:2px solid #dee2e6;
                 text-align:left; color:#495057; font-weight:600; }
  .cl-table td { padding:9px 14px; border-bottom:1px solid #dee2e6; vertical-align:middle; }
  .cl-table tr:hover td { background:#fafafa; }
  .cl-resolved { color:#28a745; font-size:11px; }
</style>
<table class="cl-table">
  <thead><tr>
    <th>ID</th><th>Application</th><th>Category</th><th>Severity</th>
    <th>Title</th><th>Opened</th><th>Resolved</th><th>Assigned To</th>
  </tr></thead><tbody>"""

        for inc in closed_incidents:
            sev = inc["severity"]
            sev_html = f'<span class="sev-badge {SEV_BADGE_CLS.get(sev,"")}">{sev}</span>'
            closed_html += f"""<tr>
      <td style="font-family:monospace;font-size:12px;color:#6c757d">{inc['incidentId']}</td>
      <td><strong>{inc['application']}</strong></td>
      <td><span style="background:#f3f4f6;padding:2px 6px;border-radius:3px;font-size:11px">{inc['category']}</span></td>
      <td>{sev_html}</td>
      <td style="max-width:300px">{inc['title']}</td>
      <td style="color:#6c757d;font-size:12px">{inc['createdAt']}</td>
      <td class="cl-resolved">✓ {inc['resolvedAt']}</td>
      <td style="color:#6c757d;font-size:12px">{inc['assignedTo']}</td>
    </tr>"""

        closed_html += "</tbody></table>"
        st.html(closed_html)
