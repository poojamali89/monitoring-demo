import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

APPLICATIONS = [
    {"applicationId": "app-001", "applicationName": "Eclipse",    "status": "Green",  "used_by": "Business Users",   "type": "IaaS Platform",       "description": "Safety Critical System. Supports Permit To Work/Setting to Work Process and Risk Assessments"},
    {"applicationId": "app-002", "applicationName": "Opralog",    "status": "Green",  "used_by": "Operations",   "type": "Web App",                "description": " To handovers between shifts quicker, simpler and in a comprehensive manner"},
    {"applicationId": "app-003", "applicationName": "Winshuttle", "status": "Yellow", "used_by": "Generation Business",               "type": "IaaS Platform",     "description": "Enables non-technical users to work with SAP® directly from Microsoft SharePoint®, Excel® and Web Forms"},
    {"applicationId": "app-004", "applicationName": "Aveva PI",         "status": "Green",  "used_by": "Asset Business",             "type": "Platform",         "description": "Collects Plants and associated Data from each Power Station and Storage Site for Performance Reporting & Monitoring purpose"},
    {"applicationId": "app-005", "applicationName": "React",      "status": "Red",    "used_by": "Generation Analysts",             "type": "Web App",                    "description": "Reporting, Event Capture, Availability Information, Compliance Processing, Transfer of Data"},
    {"applicationId": "app-006", "applicationName": "Mode",       "status": "Green",  "used_by": "Generation Analysts",            "type": "Web App",                "description": "Management of Operational Data and Events"},
    {"applicationId": "app-007", "applicationName": "VMS",        "status": "Yellow", "used_by": "All Teams",           "type": "Web App",     "description": "Used to book and manage visitors to site. The system records who is due on site at what time and allows visitors passes (paper and electronic passes) to be issued to visitors"},
    {"applicationId": "app-008", "applicationName": "UP Tool",    "status": "Green",  "used_by": "Project Management",            "type": "Windows App",                "description": "Enables the Engineering teams to create job proposals which the Proposal Management team use to create a formal Customer Proposal. "},
]

DATABASES = [
    {"databaseId": "db-001", "databaseName": "ReactDB",      "status": "Green",  "used_by": "React",              "type": "Azure SQL", "storagePercent": 45, "databaseErrorsCount": 0},
    {"databaseId": "db-002", "databaseName": "ModeDB",       "status": "Yellow", "used_by": "Mode",               "type": "Azure SQL", "storagePercent": 78, "databaseErrorsCount": 3},
    {"databaseId": "db-003", "databaseName": "UP Tool",     "status": "Green",  "used_by": "UP Tool",           "type": "Azure SQL", "storagePercent": 62, "databaseErrorsCount": 0},
    {"databaseId": "db-004", "databaseName": "UK IaaS DB server",         "status": "Green",  "used_by": "All IaaS Apps",                       "type": "Azure IaaS", "storagePercent": 23, "databaseErrorsCount": 0},
    {"databaseId": "db-005", "databaseName": "UK PaaS DB server", "status": "Red",    "used_by": "All Web apps",                     "type": "Azure SQL", "storagePercent": 91, "databaseErrorsCount": 12},
]

DevOps_PIPELINES = [
    {"pipelineId": "DevOps-001", "pipelineName": "CI Build — Opralog",                        "status": "Green",  "statusProcess": "Green",  "statusQuality": "Green",  "lastRun": "2026-04-15 09:10"},
    {"pipelineId": "DevOps-002", "pipelineName": "CD Deploy — Opralog (Prod)",                "status": "Green",  "statusProcess": "Green",  "statusQuality": "Green",  "lastRun": "2026-04-15 09:20"},
    {"pipelineId": "DevOps-003", "pipelineName": "CI Build — React App",                      "status": "Red",    "statusProcess": "Red",    "statusQuality": "Grey",   "lastRun": "2026-04-15 08:55"},
    {"pipelineId": "DevOps-004", "pipelineName": "CD Deploy — React App (Prod)",              "status": "Red",    "statusProcess": "Red",    "statusQuality": "Grey",   "lastRun": "2026-04-15 07:30"},
    {"pipelineId": "DevOps-005", "pipelineName": "CI Build — PI Service",                     "status": "Green",  "statusProcess": "Green",  "statusQuality": "Green",  "lastRun": "2026-04-15 08:00"},
    {"pipelineId": "DevOps-006", "pipelineName": "CD Deploy — PI Service (Prod)",             "status": "Yellow", "statusProcess": "Yellow", "statusQuality": "Green",  "lastRun": "2026-04-15 08:15"},
    {"pipelineId": "DevOps-007", "pipelineName": "Infrastructure as Code — Terraform Apply",  "status": "Green",  "statusProcess": "Green",  "statusQuality": "Green",  "lastRun": "2026-04-15 07:00"},
    {"pipelineId": "DevOps-008", "pipelineName": "Security Scan — SAST/DAST",                 "status": "Yellow", "statusProcess": "Green",  "statusQuality": "Yellow", "lastRun": "2026-04-15 06:30"},
    {"pipelineId": "DevOps-009", "pipelineName": "Container Image Build & Push",              "status": "Green",  "statusProcess": "Green",  "statusQuality": "Green",  "lastRun": "2026-04-15 09:00"},
    {"pipelineId": "DevOps-010", "pipelineName": "Release Gate — Smoke Tests",                "status": "Green",  "statusProcess": "Green",  "statusQuality": "Green",  "lastRun": "2026-04-15 09:25"},
]

ETL_PIPELINES = DevOps_PIPELINES

SERVICE_PLANS = [
    {"appServicePlanName": "Premium-P2v3", "status": "Green",  "used_by": "Opralog, PI",  "type": "Premium v3"},
    {"appServicePlanName": "Standard-S2",  "status": "Yellow", "used_by": "Winshuttle",   "type": "Standard"},
    {"appServicePlanName": "Basic-B1",     "status": "Green",  "used_by": "Mode",         "type": "Basic"},
]

BATCH_ACCOUNTS = [
    {"batchAccountName": "DataProcessingBatch", "status": "Green", "used_by": "React",      "type": "Batch"},
    {"batchAccountName": "ReportingBatch",      "status": "Red",   "used_by": "Winshuttle", "type": "Batch"},
]

BACKGROUND_PROCESSES = [
    {"name": "Token Cleanup Job",      "status": "Green",  "schedule": "Every 1h",   "lastRun": "2026-04-15 09:00", "used_by": "PI"},
    {"name": "Report Archiver",        "status": "Yellow", "schedule": "Daily 02:00", "lastRun": "2026-04-15 02:00", "used_by": "Winshuttle"},
    {"name": "DB Index Maintenance",   "status": "Green",  "schedule": "Weekly Sun",  "lastRun": "2026-04-13 03:00", "used_by": "All Databases"},
    {"name": "File Retention Purge",   "status": "Green",  "schedule": "Daily 01:00", "lastRun": "2026-04-15 01:00", "used_by": "VMS"},
    {"name": "Azure SQL Cost Reporter","status": "Green",  "schedule": "Daily 06:00", "lastRun": "2026-04-15 06:00", "used_by": "React"},
]

ACTIVE_ALERTS = [
    {"serviceName": "NotificationsDB", "alertName": "High Storage Usage (>90%)",    "severity": "Critical", "used_by": "Mode",       "startDateTime": "2026-04-15 08:30"},
    {"serviceName": "React",           "alertName": "Pipeline Execution Failure",   "severity": "High",     "used_by": "Data Team",  "startDateTime": "2026-04-15 09:15"},
    {"serviceName": "ReportingBatch",  "alertName": "Job Queue Overflow",           "severity": "Medium",   "used_by": "Finance",    "startDateTime": "2026-04-15 07:45"},
    {"serviceName": "Winshuttle",      "alertName": "High Response Time (>3s avg)", "severity": "Low",      "used_by": "Finance",    "startDateTime": "2026-04-14 22:10"},
]

DATA_SOURCES = [
    {"name": "Azure Data Factory - Prod", "used_by": "Eclipse, DevOps Team",    "type": "DataFactory", "status": "Green"},
    {"name": "Synapse Analytics",         "used_by": "UP Tool",              "type": "Synapse",     "status": "Green"},
    {"name": "Blob Storage - Bronze",     "used_by": "VMS, Eclipse",         "type": "BlobStorage", "status": "Yellow"},
    {"name": "Azure SQL EDW",             "used_by": "React, UP Tool",       "type": "Azure SQL",   "status": "Green"},
    {"name": "Event Hub Stream",          "used_by": "Eclipse, Mode",        "type": "EventHub",    "status": "Green"},
]

SECRETS = [
    {"name": "Opralog-ConnectionString",  "application": "Opralog",     "vault": "prod-kv-01", "expiryDate": "2026-03-20", "status": "expired",            "daysUntilExpiry": -26},
    {"name": "PI-JWTSecret",              "application": "PI",          "vault": "prod-kv-01", "expiryDate": "2026-04-18", "status": "expiring_one_week",  "daysUntilExpiry":   3},
    {"name": "Blob-StorageKey",           "application": "VMS",         "vault": "prod-kv-02", "expiryDate": "2026-04-25", "status": "expiring_two_weeks", "daysUntilExpiry":  10},
    {"name": "AzureSQL-ConnectionString", "application": "React",       "vault": "prod-kv-02", "expiryDate": "2026-05-10", "status": "expiring_one_month", "daysUntilExpiry":  25},
    {"name": "ReportsDB-ConnectionString","application": "Winshuttle",  "vault": "prod-kv-01", "expiryDate": "2026-07-15", "status": "valid",              "daysUntilExpiry":  91},
    {"name": "Analytics-APIKey",          "application": "UP Tool",     "vault": "prod-kv-03", "expiryDate": "2026-08-30", "status": "valid",              "daysUntilExpiry": 137},
    {"name": "Mode-SMTP",                 "application": "Mode",        "vault": "prod-kv-01", "expiryDate": "2026-09-15", "status": "valid",              "daysUntilExpiry": 153},
    {"name": "DataFactory-SPN",           "application": "Eclipse",     "vault": "prod-kv-03", "expiryDate": "2026-06-01", "status": "valid",              "daysUntilExpiry":  47},
    {"name": "AAD-ClientSecret-Portal",   "application": "Opralog",     "vault": "prod-kv-01", "expiryDate": "2026-12-31", "status": "valid",              "daysUntilExpiry": 260},
    {"name": "Synapse-AccessToken",       "application": "UP Tool",     "vault": "prod-kv-03", "expiryDate": "2026-10-01", "status": "valid",              "daysUntilExpiry": 169},
]

DIGICERT_CERTIFICATES = [
    {"certId": "dc-001", "commonName": "eclipse.uniperapps.com",    "application": "Eclipse",    "san": "eclipse.uniperapps.com, www.eclipse.uniperapps.com",      "issuer": "DigiCert TLS RSA SHA256 2020 CA1", "keySize": 2048, "signatureAlg": "SHA-256 with RSA", "issuedDate": "2024-10-01", "expiryDate": "2026-10-01", "daysUntilExpiry": 168, "status": "valid",              "thumbprint": "A1:B2:C3:D4:E5:F6"},
    {"certId": "dc-002", "commonName": "winshuttle.uniperapps.com", "application": "Winshuttle", "san": "winshuttle.uniperapps.com",                               "issuer": "DigiCert EV RSA CA G2",            "keySize": 4096, "signatureAlg": "SHA-256 with RSA", "issuedDate": "2024-06-15", "expiryDate": "2026-04-28", "daysUntilExpiry": 12,  "status": "expiring_two_weeks", "thumbprint": "C3:D4:E5:F6:A1:B2"},
    {"certId": "dc-003", "commonName": "mode.uniperapps.com",       "application": "Mode",       "san": "mode.uniperapps.com",                                     "issuer": "DigiCert EV RSA CA G2",            "keySize": 4096, "signatureAlg": "SHA-256 with RSA", "issuedDate": "2025-01-10", "expiryDate": "2027-01-10", "daysUntilExpiry": 269, "status": "valid",              "thumbprint": "F6:A1:B2:C3:D4:E5"},
    {"certId": "dc-004", "commonName": "vms.uniperapps.com",        "application": "VMS",        "san": "vms.uniperapps.com, visitor.uniperapps.com",               "issuer": "DigiCert TLS RSA SHA256 2020 CA1", "keySize": 2048, "signatureAlg": "SHA-256 with RSA", "issuedDate": "2025-10-15", "expiryDate": "2026-04-20", "daysUntilExpiry": 4,   "status": "expiring_one_week",  "thumbprint": "A2:B3:C4:D5:E6:F7"},
]

AZURE_CERTIFICATES = [
    {"certId": "az-001", "certName": "opralog-managed-cert",  "application": "Opralog",  "resource": "App Service — opralog-prod",       "type": "App Service Managed",  "issuer": "Microsoft Azure TLS Issuing CA 05", "issuedDate": "2025-10-10", "expiryDate": "2026-10-10", "daysUntilExpiry": 177, "status": "valid",              "autoRenew": True,  "keyVault": "prod-kv-01"},
    {"certId": "az-002", "certName": "pi-frontdoor-cert",     "application": "Aveva PI", "resource": "Front Door — pi-fd-prod",          "type": "Front Door Managed",   "issuer": "DigiCert via Azure",               "issuedDate": "2025-05-01", "expiryDate": "2026-05-01", "daysUntilExpiry": 15,  "status": "expiring_two_weeks", "autoRenew": True,  "keyVault": "prod-kv-01"},
    {"certId": "az-003", "certName": "react-appgw-cert",      "application": "React",    "resource": "App Gateway — react-agw-prod",     "type": "PFX / App Gateway",    "issuer": "Microsoft Azure TLS Issuing CA 01", "issuedDate": "2025-10-01", "expiryDate": "2026-04-22", "daysUntilExpiry": 6,   "status": "expiring_one_week",  "autoRenew": False, "keyVault": "prod-kv-02"},
    {"certId": "az-004", "certName": "react-kv-cert",         "application": "React",    "resource": "Key Vault — prod-kv-02",           "type": "Key Vault Certificate", "issuer": "Microsoft Azure TLS Issuing CA 01", "issuedDate": "2025-08-01", "expiryDate": "2026-08-01", "daysUntilExpiry": 107, "status": "valid",              "autoRenew": True,  "keyVault": "prod-kv-02"},
    {"certId": "az-005", "certName": "uptool-frontdoor-cert", "application": "UP Tool",  "resource": "Front Door — uptool-fd-prod",      "type": "Front Door Managed",   "issuer": "DigiCert via Azure",               "issuedDate": "2025-09-01", "expiryDate": "2027-03-01", "daysUntilExpiry": 319, "status": "valid",              "autoRenew": True,  "keyVault": "prod-kv-03"},
]

HEALTH_CHECK_RESULTS = [
    {"application": "Opralog",    "endpoint": "/health", "status": "Green",  "responseTime": 112,  "lastChecked": "2026-04-15 09:25", "httpStatus": 200},
    {"application": "PI",         "endpoint": "/health", "status": "Green",  "responseTime": 88,   "lastChecked": "2026-04-15 09:25", "httpStatus": 200},
    {"application": "Winshuttle", "endpoint": "/health", "status": "Yellow", "responseTime": 3240, "lastChecked": "2026-04-15 09:24", "httpStatus": 200},
    {"application": "React",      "endpoint": "/health", "status": "Red",    "responseTime": None, "lastChecked": "2026-04-15 09:24", "httpStatus": 503},
    {"application": "Mode",       "endpoint": "/health", "status": "Green",  "responseTime": 145,  "lastChecked": "2026-04-15 09:25", "httpStatus": 200},
    {"application": "UP Tool",    "endpoint": "/health", "status": "Green",  "responseTime": 201,  "lastChecked": "2026-04-15 09:25", "httpStatus": 200},
    {"application": "VMS",        "endpoint": "/health", "status": "Yellow", "responseTime": 1876, "lastChecked": "2026-04-15 09:23", "httpStatus": 200},
    {"application": "Eclipse",    "endpoint": "/health", "status": "Green",  "responseTime": 95,   "lastChecked": "2026-04-15 09:25", "httpStatus": 200},
]

LOGS_EXCEPTIONS = [
    {"timestamp": "2026-04-15 09:23:15", "level": "Error",   "application": "React",      "message": "Connection timeout to Azure SQL Server", "operation": "AzureSQLLoad",     "details": "System.TimeoutException: The operation has timed out after 30000ms\n  at SqlConnection.OpenAsync()\n  at DataPipeline.RunAsync()"},
    {"timestamp": "2026-04-15 09:10:42", "level": "Error",   "application": "Mode",       "message": "SMTP connection refused",               "operation": "SendEmail",        "details": "SmtpException: No connection could be made because the target machine actively refused it.\n  at EmailService.SendAsync()"},
    {"timestamp": "2026-04-15 08:55:10", "level": "Error",   "application": "Winshuttle", "message": "SQL query execution timeout",           "operation": "GenerateReport",   "details": "SqlException: Execution Timeout Expired. The timeout period elapsed prior to completion.\n  at ReportGenerator.BuildAsync()"},
    {"timestamp": "2026-04-15 08:30:22", "level": "Error",   "application": "VMS",        "message": "Blob storage access denied",            "operation": "UploadFile",       "details": "RequestFailedException: This request is not authorized to perform this operation.\n  at BlobClient.UploadAsync()"},
    {"timestamp": "2026-04-15 07:45:55", "level": "Error",   "application": "React",      "message": "Schema validation failed",              "operation": "ValidateData",     "details": "ValidationException: Column 'customer_id' expected INT but received VARCHAR\n  at SchemaValidator.Validate()"},
    {"timestamp": "2026-04-15 07:12:33", "level": "Warning", "application": "Winshuttle", "message": "Slow query detected (>5s)",             "operation": "QueryDB",          "details": "Duration: 7,342ms. Query: SELECT r.*, u.name FROM reports r JOIN users u ON r.user_id=u.id"},
    {"timestamp": "2026-04-15 06:50:11", "level": "Warning", "application": "Opralog",    "message": "Rate limit threshold reached (80%)",    "operation": "APIGateway",       "details": "Current: 800 req/min. Limit: 1000 req/min. Throttling activates at 100%."},
    {"timestamp": "2026-04-15 06:22:08", "level": "Error",   "application": "Eclipse",    "message": "Event Hub checkpoint update failed",    "operation": "EventHubConsumer", "details": "EventHubException: The checkpoint store reported a conflict.\n  at CheckpointStore.UpdateAsync()"},
]

LOGS_TRACES = [
    {"timestamp": "2026-04-15 09:25:00", "level": "Info", "application": "Opralog",    "message": "Login peak: 1,234 concurrent sessions",        "operation": "Auth"},
    {"timestamp": "2026-04-15 09:20:00", "level": "Info", "application": "Eclipse",    "message": "Processed 15,234 records in batch",             "operation": "BatchProcess"},
    {"timestamp": "2026-04-15 09:00:00", "level": "Info", "application": "UP Tool",    "message": "Daily report generated successfully",            "operation": "ScheduledTask"},
    {"timestamp": "2026-04-15 08:45:00", "level": "Info", "application": "PI",         "message": "Token refresh cycle completed (2,341 tokens)",   "operation": "TokenManager"},
    {"timestamp": "2026-04-15 08:30:00", "level": "Info", "application": "VMS",        "message": "Processed 45 files (2.3 GB) successfully",       "operation": "FileProcessor"},
    {"timestamp": "2026-04-15 08:00:00", "level": "Info", "application": "HR Data Sync",    "message": "DevOps pipeline: 12,456 records synchronized", "operation": "DevOpsRunner"},
    {"timestamp": "2026-04-15 07:30:00", "level": "Info", "application": "Finance Data Load","message": "Monthly reconciliation complete: 0 discrepancies","operation": "Reconciliation"},
]

VULNERABILITIES = [
    # ── Eclipse (Maven/Java) ──────────────────────────────────────────────────
    {
        "project": "eclipse", "language": "maven",
        "package": "log4j-core", "version": "2.14.0",
        "severity": "Critical", "cvssScore": 10.0,
        "snykId": "SNYK-JAVA-ORGAPACHELOGGINGLOG4J-2314720", "cveName": "CVE-2021-44228",
        "title": "Remote Code Execution (Log4Shell)",
        "description": "A critical RCE vulnerability in Log4j's JNDI lookup feature allows remote attackers to execute arbitrary code via a specially crafted log message containing a JNDI URI.",
        "exploitMaturity": "Mature", "fixedVersion": "2.17.1",
        "introducedThrough": "log4j-core", "fixable": True, "status": "Fixed",
    },
    {
        "project": "eclipse", "language": "maven",
        "package": "spring-webmvc", "version": "5.3.18",
        "severity": "Critical", "cvssScore": 9.8,
        "snykId": "SNYK-JAVA-ORGSPRINGFRAMEWORK-2823313", "cveName": "CVE-2022-22965",
        "title": "Spring4Shell Remote Code Execution",
        "description": "Spring MVC or WebFlux applications on JDK 9+ are vulnerable to RCE via data binding when deployed as a WAR on Tomcat. An attacker can set arbitrary properties on a Java object.",
        "exploitMaturity": "Mature", "fixedVersion": "5.3.19",
        "introducedThrough": "spring-webmvc", "fixable": True, "status": "Open",
    },
    {
        "project": "eclipse", "language": "maven",
        "package": "jackson-databind", "version": "2.13.0",
        "severity": "High", "cvssScore": 8.8,
        "snykId": "SNYK-JAVA-COMFASTERXMLJACKSONDATABIND-3038424", "cveName": "CVE-2022-42003",
        "title": "Deep Serialisation Stack Overflow",
        "description": "Deeply nested JSON objects trigger recursive deserialization in jackson-databind, causing stack overflow and potential RCE via gadget chains in the classpath.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "2.14.0",
        "introducedThrough": "jackson-databind", "fixable": True, "status": "In Progress",
    },
    # ── Opralog (npm) ─────────────────────────────────────────────────────────
    {
        "project": "opralog", "language": "npm",
        "package": "lodash", "version": "4.17.20",
        "severity": "Critical", "cvssScore": 9.8,
        "snykId": "SNYK-JS-LODASH-1040724", "cveName": "CVE-2021-23337",
        "title": "Prototype Pollution via merge()",
        "description": "The merge, mergeWith and defaultsDeep methods in lodash allow prototype pollution via a crafted source object, enabling arbitrary property injection on Object.prototype.",
        "exploitMaturity": "Mature", "fixedVersion": "4.17.21",
        "introducedThrough": "lodash", "fixable": True, "status": "Open",
    },
    {
        "project": "opralog", "language": "npm",
        "package": "axios", "version": "0.21.0",
        "severity": "High", "cvssScore": 8.8,
        "snykId": "SNYK-JS-AXIOS-6032459", "cveName": "CVE-2023-45857",
        "title": "Server-Side Request Forgery via XSRF-TOKEN",
        "description": "Axios before 1.6.0 leaks the XSRF-TOKEN cookie to untrusted redirect destinations. An attacker who controls a redirect target can steal CSRF tokens from browsers.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "1.6.0",
        "introducedThrough": "axios", "fixable": True, "status": "In Progress",
    },
    {
        "project": "opralog", "language": "npm",
        "package": "node-fetch", "version": "2.6.1",
        "severity": "High", "cvssScore": 8.8,
        "snykId": "SNYK-JS-NODEFETCH-2342636", "cveName": "CVE-2022-0235",
        "title": "Sensitive Header Forwarded on Redirect",
        "description": "node-fetch forwards Authorization and other sensitive headers when following redirects to untrusted locations, potentially exposing credentials to third-party servers.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "2.6.7",
        "introducedThrough": "node-fetch", "fixable": True, "status": "Open",
    },
    # ── React App (npm) ───────────────────────────────────────────────────────
    {
        "project": "react-app", "language": "npm",
        "package": "nth-check", "version": "1.0.2",
        "severity": "High", "cvssScore": 7.5,
        "snykId": "SNYK-JS-NTHCHECK-2842552", "cveName": "CVE-2021-3803",
        "title": "Regular Expression Denial of Service (ReDoS)",
        "description": "nth-check before 2.0.1 uses an inefficient RegEx for CSS nth-selectors. A crafted input can trigger catastrophic backtracking, blocking the event loop for seconds.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "2.0.1",
        "introducedThrough": "react-scripts > postcss > nth-check", "fixable": True, "status": "Open",
    },
    {
        "project": "react-app", "language": "npm",
        "package": "semver", "version": "5.7.1",
        "severity": "Medium", "cvssScore": 5.5,
        "snykId": "SNYK-JS-SEMVER-3247795", "cveName": "CVE-2022-25883",
        "title": "Regular Expression Denial of Service (ReDoS)",
        "description": "semver before 7.5.2 is vulnerable to ReDoS via the new Range function which creates exponential-time regex matching for certain edge-case version strings.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "7.5.2",
        "introducedThrough": "react-scripts > semver", "fixable": True, "status": "Open",
    },
    {
        "project": "react-app", "language": "npm",
        "package": "webpack", "version": "5.75.0",
        "severity": "Medium", "cvssScore": 5.3,
        "snykId": "SNYK-JS-WEBPACK-3361589", "cveName": "CVE-2023-28154",
        "title": "Cross-Realm Object Access",
        "description": "Webpack may allow untrusted code to access objects across JS realms by bypassing sandbox restrictions, potentially enabling privilege escalation in module federation setups.",
        "exploitMaturity": "No Known Exploit", "fixedVersion": "5.76.0",
        "introducedThrough": "react-scripts > webpack", "fixable": True, "status": "Fixed",
    },
    # ── Winshuttle (npm) ──────────────────────────────────────────────────────
    {
        "project": "winshuttle", "language": "npm",
        "package": "xlsx", "version": "0.17.0",
        "severity": "High", "cvssScore": 7.8,
        "snykId": "SNYK-JS-XLSX-5457752", "cveName": "CVE-2023-30533",
        "title": "Prototype Pollution in SheetJS",
        "description": "SheetJS (xlsx) before 0.20.0 is vulnerable to prototype pollution via maliciously crafted Excel files, leading to Object.prototype modification and potential code execution.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "0.20.0",
        "introducedThrough": "xlsx", "fixable": True, "status": "Open",
    },
    {
        "project": "winshuttle", "language": "npm",
        "package": "moment", "version": "2.29.1",
        "severity": "Medium", "cvssScore": 5.3,
        "snykId": "SNYK-JS-MOMENT-2944544", "cveName": "CVE-2022-24785",
        "title": "Path Traversal via Locale",
        "description": "moment before 2.29.2 allows path traversal when user-controlled input is passed as a locale string, potentially reading arbitrary files from the server's locale directory.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "2.29.2",
        "introducedThrough": "moment", "fixable": True, "status": "Fixed",
    },
    # ── Mode (npm) ────────────────────────────────────────────────────────────
    {
        "project": "mode", "language": "npm",
        "package": "undici", "version": "5.14.0",
        "severity": "High", "cvssScore": 8.1,
        "snykId": "SNYK-JS-UNDICI-3323866", "cveName": "CVE-2023-23936",
        "title": "SSRF via CRLF Header Injection",
        "description": "undici before 5.19.1 fails to validate CRLF sequences in HTTP headers, allowing an attacker to inject arbitrary headers and perform server-side request forgery.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "5.19.1",
        "introducedThrough": "undici", "fixable": True, "status": "Open",
    },
    {
        "project": "mode", "language": "npm",
        "package": "jose", "version": "2.0.5",
        "severity": "High", "cvssScore": 7.5,
        "snykId": "SNYK-JS-JOSE-1591687", "cveName": "CVE-2022-36083",
        "title": "JWT Algorithm Confusion Attack",
        "description": "jose before 4.11.1 is vulnerable to algorithm confusion attacks. Attackers can forge JWTs by switching the signing algorithm from RS256 to HS256, using the public key as the HMAC secret.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "4.11.1",
        "introducedThrough": "jose", "fixable": True, "status": "In Progress",
    },
    {
        "project": "mode", "language": "npm",
        "package": "express", "version": "4.17.1",
        "severity": "Medium", "cvssScore": 5.8,
        "snykId": "SNYK-JS-EXPRESS-6474509", "cveName": "CVE-2024-29041",
        "title": "Open Redirect via res.redirect()",
        "description": "Express.js before 4.19.2 allows open redirects when res.redirect() receives unsanitised user input, enabling phishing attacks that redirect users to malicious external sites.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "4.19.2",
        "introducedThrough": "express", "fixable": True, "status": "Open",
    },
    # ── UP Tool (npm + Python) ────────────────────────────────────────────────
    {
        "project": "up-tool", "language": "npm",
        "package": "semver", "version": "5.7.1",
        "severity": "Low", "cvssScore": 3.7,
        "snykId": "SNYK-JS-SEMVER-3247795", "cveName": "CVE-2022-25883",
        "title": "Regular Expression Denial of Service (ReDoS)",
        "description": "semver before 7.5.2 is vulnerable to ReDoS via an inefficient regular expression in the new Range function.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "7.5.2",
        "introducedThrough": "semver", "fixable": True, "status": "Open",
    },
    {
        "project": "up-tool", "language": "python",
        "package": "Pillow", "version": "9.3.0",
        "severity": "High", "cvssScore": 8.8,
        "snykId": "SNYK-PYTHON-PILLOW-6337206", "cveName": "CVE-2023-44271",
        "title": "Denial of Service via Malformed Image",
        "description": "Pillow before 10.0.1 allows uncontrolled resource consumption when processing specially crafted image files with excessive text chunks, leading to service denial.",
        "exploitMaturity": "No Known Exploit", "fixedVersion": "10.0.1",
        "introducedThrough": "Pillow", "fixable": True, "status": "Open",
    },
    {
        "project": "up-tool", "language": "npm",
        "package": "express", "version": "4.17.1",
        "severity": "Medium", "cvssScore": 5.8,
        "snykId": "SNYK-JS-EXPRESS-6474509", "cveName": "CVE-2024-29041",
        "title": "Open Redirect via res.redirect()",
        "description": "Express.js before 4.19.2 allows open redirects when res.redirect() receives unsanitised user input.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "4.19.2",
        "introducedThrough": "express", "fixable": True, "status": "In Progress",
    },
    # ── Aveva PI (Python + npm) ───────────────────────────────────────────────
    {
        "project": "aveva-pi", "language": "python",
        "package": "cryptography", "version": "3.4.8",
        "severity": "Critical", "cvssScore": 9.1,
        "snykId": "SNYK-PYTHON-CRYPTOGRAPHY-6121140", "cveName": "CVE-2023-49083",
        "title": "NULL Pointer Dereference in PKCS12 Parsing",
        "description": "The cryptography package before 41.0.6 crashes with a NULL pointer dereference when parsing malformed PKCS12 certificates, potentially enabling denial-of-service or process hijacking.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "41.0.6",
        "introducedThrough": "cryptography", "fixable": True, "status": "Open",
    },
    {
        "project": "aveva-pi", "language": "npm",
        "package": "jsonwebtoken", "version": "8.5.0",
        "severity": "High", "cvssScore": 8.1,
        "snykId": "SNYK-JS-JSONWEBTOKEN-3180026", "cveName": "CVE-2022-23529",
        "title": "JWT Secret Confusion Attack",
        "description": "jsonwebtoken before 9.0.0 allows bypass of signature verification when a specially crafted JWT is presented with a manipulated secretOrPublicKey parameter, forging valid tokens.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "9.0.0",
        "introducedThrough": "jsonwebtoken", "fixable": True, "status": "Open",
    },
    {
        "project": "aveva-pi", "language": "python",
        "package": "requests", "version": "2.28.0",
        "severity": "Medium", "cvssScore": 6.1,
        "snykId": "SNYK-PYTHON-REQUESTS-3333144", "cveName": "CVE-2023-32681",
        "title": "Proxy-Authorization Header Leak on Redirect",
        "description": "requests before 2.31.0 leaks the Proxy-Authorization header to the final destination when redirected from HTTPS to HTTP, exposing proxy credentials.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "2.31.0",
        "introducedThrough": "requests", "fixable": True, "status": "Fixed",
    },
    # ── VMS (.NET/NuGet) ──────────────────────────────────────────────────────
    {
        "project": "vms", "language": "nuget",
        "package": "Newtonsoft.Json", "version": "12.0.3",
        "severity": "High", "cvssScore": 7.5,
        "snykId": "SNYK-DOTNET-NEWTONSOFTJSON-2440287", "cveName": "CVE-2024-21907",
        "title": "ReDoS via Crafted JSON Input",
        "description": "Newtonsoft.Json before 13.0.1 is vulnerable to ReDoS when processing crafted JSON strings. The default configuration has no max-depth limit, causing catastrophic backtracking.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "13.0.1",
        "introducedThrough": "Newtonsoft.Json", "fixable": True, "status": "Open",
    },
    {
        "project": "vms", "language": "nuget",
        "package": "System.Text.Json", "version": "6.0.0",
        "severity": "High", "cvssScore": 7.5,
        "snykId": "SNYK-DOTNET-SYSTEMTEXTJSON-6160045", "cveName": "CVE-2023-13699",
        "title": "Denial of Service via Infinite Deserialisation Loop",
        "description": "System.Text.Json before 7.0.3 can enter an infinite loop when deserialising a crafted circular-reference JSON payload, consuming 100% CPU until the process is killed.",
        "exploitMaturity": "Proof of Concept", "fixedVersion": "7.0.3",
        "introducedThrough": "System.Text.Json", "fixable": True, "status": "In Progress",
    },
    {
        "project": "vms", "language": "nuget",
        "package": "Microsoft.Identity.Client", "version": "4.45.0",
        "severity": "Medium", "cvssScore": 5.9,
        "snykId": "SNYK-DOTNET-MICROSOFTIDENTITYCLIENT-5835305", "cveName": "CVE-2023-36414",
        "title": "Elevation of Privilege via Token Validation Bypass",
        "description": "Microsoft.Identity.Client before 4.56.0 performs insufficient token claim validation, allowing a lower-privileged user to craft a token that gains elevated access to protected resources.",
        "exploitMaturity": "No Known Exploit", "fixedVersion": "4.56.0",
        "introducedThrough": "Microsoft.Identity.Client", "fixable": True, "status": "Open",
    },
]

RCA_REPORTS = [
    {
        "id": "rca-001", "title": "Mode Database Outage",
        "status": "Resolved", "severity": "High",
        "createdDate": "2026-04-14", "resolvedDate": "2026-04-14",
        "incidentStart": "2026-04-14 06:30", "incidentEnd": "2026-04-14 08:45",
        "affectedApplications": "Mode, Opralog",
        "rootCause": "Database connection pool exhaustion due to unoptimised N+1 queries introduced in v2.3.1 deployment.",
        "impact": "2h 15 min of notification delays. ~5,000 users did not receive time-sensitive alerts.",
        "resolution": "Rolled back to v2.3.0. Increased connection pool size. Optimised queries with batch loading.",
        "preventionActions": "Added query performance tests to CI pipeline. Connection pool alert at 70%.",
        "recipients": "ops-team@company.com, dev-leads@company.com",
    },
    {
        "id": "rca-002", "title": "React Pipeline Failure",
        "status": "In Progress", "severity": "Critical",
        "createdDate": "2026-04-15", "resolvedDate": None,
        "incidentStart": "2026-04-15 09:15", "incidentEnd": None,
        "affectedApplications": "React",
        "rootCause": "Azure SQL Server credential rotation caused auth failure. Secret expiry was not tracked.",
        "impact": "Ongoing — warehouse not receiving updates. Reports stale by >2 hours.",
        "resolution": "Credentials being renewed. Secrets management process under review.",
        "preventionActions": "Implement automated secret rotation with 30-day advance warning.",
        "recipients": "data-team@company.com, security@company.com",
    },
    {
        "id": "rca-003", "title": "PI Degraded Performance",
        "status": "Resolved", "severity": "Medium",
        "createdDate": "2026-04-10", "resolvedDate": "2026-04-10",
        "incidentStart": "2026-04-10 14:00", "incidentEnd": "2026-04-10 15:30",
        "affectedApplications": "PI, Opralog, UP Tool",
        "rootCause": "Memory leak in token cache under 3x normal traffic from marketing campaign.",
        "impact": "Login response times degraded from ~150ms to >3,000ms for 1.5 hours. No full outage.",
        "resolution": "Restarted PI service instances. Applied memory-leak patch from upstream library.",
        "preventionActions": "Added memory monitoring. Auto-restart on memory threshold.",
        "recipients": "ops-team@company.com",
    },
]

INCIDENTS = [
    # ── Open incidents ────────────────────────────────────────────────────────
    {
        "incidentId": "INC1398521", "title": "New Access Request — Eclipse Portal",
        "application": "Eclipse", "status": "Open", "severity": "Medium",
        "category": "Access Management", "assignedTo": "Access Management Team",
        "createdAt": "2026-04-16 08:45", "resolvedAt": None,
        "description": "User John Smith requesting read access to Eclipse production portal. Line manager approval received via ServiceNow workflow.",
        "operation": "NewAccessRequest",
        "details": "Requested by: John Smith\nEmail: john.smith@uniperapps.com\nRole requested: Eclipse_Viewer_Prod\nManager: Sarah Johnson\nApproval status: Approved\nBusiness justification: New project assignment to Eclipse reporting team",
    },
    {
        "incidentId": "INC1398533", "title": "Access Denied — VMS Admin Panel",
        "application": "VMS", "status": "Open", "severity": "High",
        "category": "Access Management", "assignedTo": "Security & IAM",
        "createdAt": "2026-04-16 09:10", "resolvedAt": None,
        "description": "User Maria Garcia receiving Access Denied when opening VMS admin panel. Access was working yesterday; may have been removed during group cleanup.",
        "operation": "AccessDenied",
        "details": "User: Maria Garcia (m.garcia@uniperapps.com)\nError: 403 Forbidden\nURL: /admin/visitor-management/dashboard\nLast successful access: 2026-04-15 17:30\nAD group check: VMS_Admin — MISSING\nNote: Group cleanup job ran on 2026-04-15 at 18:00",
    },
    {
        "incidentId": "INC1398555", "title": "VPN Dropping Intermittently — London Office",
        "application": "Winshuttle", "status": "Open", "severity": "High",
        "category": "Network & Connectivity", "assignedTo": "Network Operations",
        "createdAt": "2026-04-16 07:30", "resolvedAt": None,
        "description": "14 users in the London office reporting VPN disconnections every 15–30 minutes. Unable to reach Winshuttle SAP integration tools.",
        "operation": "VPNIssue",
        "details": "Affected users: 14 (London office)\nVPN client: Cisco AnyConnect v4.10\nGateway: vpn-uk-prod-01.uniperapps.com\nError: Reason 412 - The remote peer is no longer responding\nDisconnect pattern: every 15–30 min, reconnect ~2 min\nCircuit: BT MPLS uk-lon-01\nLast maintenance: 2026-04-10",
    },
    {
        "incidentId": "INC1398557", "title": "Unable to Login — UP Tool SSO Failure",
        "application": "UP Tool", "status": "Open", "severity": "Critical",
        "category": "Authentication", "assignedTo": "Security & IAM",
        "createdAt": "2026-04-16 09:23", "resolvedAt": None,
        "description": "All UP Tool users unable to login via SSO since 09:15. Error AADSTS50020 returned for all federated accounts (~340 users affected).",
        "operation": "SSOFailure",
        "details": "Error: AADSTS50020 - User account from identity provider does not exist in tenant\nAffected: All federated SSO users (~340)\nFederation: ADFS v3.0 <-> Azure AD\nFirst reported: 09:15 by 3 users simultaneously\nAzure AD status: No active Microsoft incidents\nADFS service: Running (confirmed by server team)\nLast identity sync: 2026-04-16 06:00 (completed successfully)",
    },
    {
        "incidentId": "INC1398564", "title": "Mode Dashboard Loading Very Slowly",
        "application": "Mode", "status": "Open", "severity": "Medium",
        "category": "Performance", "assignedTo": "Application Support",
        "createdAt": "2026-04-16 08:00", "resolvedAt": None,
        "description": "8 users in Finance and Operations teams reporting Mode dashboard taking 20–30 seconds to load. Normal load time is under 3 seconds. Started around 07:45.",
        "operation": "SlowApp",
        "details": "Reported by: 8 users (Finance & Operations)\nPage load time: 20–30 seconds\nBaseline: < 3 seconds\nBrowser: Chrome 124 and Edge 124 (both affected)\nApp server CPU: 78% (normally ~30%)\nActive sessions: 312 (unusually high for 08:00)\nFirst reported: 2026-04-16 07:50",
    },
    {
        "incidentId": "INC1398574", "title": "New Joiner Access Setup — React Platform",
        "application": "React", "status": "Open", "severity": "Low",
        "category": "User Onboarding", "assignedTo": "Service Desk",
        "createdAt": "2026-04-15 14:00", "resolvedAt": None,
        "description": "New employee Alex Turner joining on 2026-04-17 requires React platform access. Line manager submitted onboarding request via HR portal.",
        "operation": "NewUserOnboarding",
        "details": "New employee: Alex Turner\nEmail: a.turner@uniperapps.com\nStart date: 2026-04-17\nDepartment: Data Analytics\nManager: Chris Webb\nAccess required:\n  - React_DataAnalyst_Prod (read)\n  - React_Dashboard_Viewer\n  - Shared drive: /data/analytics/\nHR ticket ref: HR-20260417-0042",
    },
    {
        "incidentId": "INC1398579", "title": "Opralog Daily Report Data Showing as Stale",
        "application": "Opralog", "status": "Open", "severity": "Medium",
        "category": "Data & Reporting", "assignedTo": "Data Engineering",
        "createdAt": "2026-04-16 08:20", "resolvedAt": None,
        "description": "Operations team reporting Opralog reports still showing 2026-04-14 data. Yesterday's ETL refresh appears to have silently failed.",
        "operation": "StaleData",
        "details": "Reported by: Operations team (5 users)\nExpected latest data: 2026-04-15\nActual latest data: 2026-04-14 23:45\nData lag: ~32 hours\nScheduled ETL: daily at 01:00\nLast successful run: 2026-04-14 01:14\nRun for 2026-04-15 01:00: No log entry found\nADF pipeline: opralog-daily-refresh\nLast pipeline run status: Unknown",
    },
    # ── Closed incidents — past week ──────────────────────────────────────────
    {
        "incidentId": "INC1397811", "title": "Account Locked Out — Eclipse Login",
        "application": "Eclipse", "status": "Closed", "severity": "Low",
        "category": "Authentication", "assignedTo": "Service Desk",
        "createdAt": "2026-04-15 10:30", "resolvedAt": "2026-04-15 10:55",
        "description": "User David Lee locked out of Eclipse after 5 failed login attempts. Password reset completed via self-service portal.",
        "operation": "PasswordReset",
        "details": "User: David Lee (d.lee@uniperapps.com)\nLockout reason: 5 consecutive failed attempts\nResolution: SSPR password reset + account unlock\nUser notified: via email\nResolution time: 25 minutes",
    },
    {
        "incidentId": "INC1397818", "title": "Role Upgrade Request — Aveva PI Viewer to Editor",
        "application": "Aveva PI", "status": "Closed", "severity": "Low",
        "category": "Access Management", "assignedTo": "Access Management Team",
        "createdAt": "2026-04-14 11:00", "resolvedAt": "2026-04-14 14:30",
        "description": "Engineer Rachel Green requested upgrade from PI_Viewer to PI_Editor role to update historian data configurations.",
        "operation": "RoleChange",
        "details": "User: Rachel Green\nPrevious role: PI_Viewer\nNew role: PI_Editor\nApproval: Manager approved via ServiceNow workflow\nChange applied: Azure AD group PI_Editor_Prod\nResolution time: 3.5 hours",
    },
    {
        "incidentId": "INC1397840", "title": "Shared Network Drive Inaccessible — UK Office",
        "application": "React", "status": "Closed", "severity": "High",
        "category": "Network & Connectivity", "assignedTo": "Network Operations",
        "createdAt": "2026-04-14 08:00", "resolvedAt": "2026-04-14 09:45",
        "description": "45 UK office users unable to access shared network drive. DFS namespace was unreachable due to a DNS misconfiguration after server migration.",
        "operation": "NetworkDrive",
        "details": "Affected users: 45 (UK office)\nDrive: \\\\fileserver-uk\\shared (DFS namespace)\nRoot cause: DNS A record pointing to old IP after migration\nFix: Updated DNS A record to new IP 10.10.15.22\nResolution time: 1 hour 45 minutes",
    },
    {
        "incidentId": "INC1397842", "title": "MFA OTP Not Being Received — VMS Users",
        "application": "VMS", "status": "Closed", "severity": "High",
        "category": "Authentication", "assignedTo": "Security & IAM",
        "createdAt": "2026-04-13 15:00", "resolvedAt": "2026-04-13 16:20",
        "description": "28 VMS users not receiving MFA SMS codes and unable to complete login. Root cause: monthly SMS quota exhausted on Twilio account.",
        "operation": "MFAIssue",
        "details": "Affected users: 28\nMFA method: SMS OTP\nSMS provider: Twilio\nRoot cause: Monthly quota hit — 10,000/10,000 messages used\nFix: Upgraded Twilio plan to 50,000 messages/month\nResolution time: 1 hour 20 minutes",
    },
    {
        "incidentId": "INC1397847", "title": "App Crashes When Exporting Large Reports — Mode",
        "application": "Mode", "status": "Closed", "severity": "Medium",
        "category": "Application Error", "assignedTo": "Application Support",
        "createdAt": "2026-04-11 13:00", "resolvedAt": "2026-04-11 15:45",
        "description": "Mode crashing when exporting reports with more than 10,000 rows to Excel. OutOfMemoryException in export service.",
        "operation": "AppCrash",
        "details": "Error: System.OutOfMemoryException in ExportService.GenerateExcelAsync()\nTriggered by: Reports > 10,000 rows\nFix: Implemented streaming export with chunked writes; 50,000 row limit added with user warning\nResolution time: 2 hours 45 minutes",
    },
    {
        "incidentId": "INC1397857", "title": "Leaver Access Revocation — Winshuttle",
        "application": "Winshuttle", "status": "Closed", "severity": "Low",
        "category": "Access Management", "assignedTo": "Access Management Team",
        "createdAt": "2026-04-12 09:00", "resolvedAt": "2026-04-12 09:30",
        "description": "Access revocation for employee Tom Bradley who left the organisation on 2026-04-11. All Winshuttle roles and shared drive access removed.",
        "operation": "AccessRevocation",
        "details": "Leaver: Tom Bradley\nLeaving date: 2026-04-11\nAccess removed: Winshuttle_SAP_User, Winshuttle_Admin\nShared drives revoked: /finance/budgeting/, /ops/reports/\nAD account disabled: Yes\nEmail forwarding: Set to manager for 30 days\nResolution time: 30 minutes",
    },
]

AZURE_SQL_APPS = ["React", "UP Tool", "Winshuttle", "UK CommonDB server", "Eclipse", "Mode", "UK Central VM", "PI"]

def _agg_status(items, key="status"):
    statuses = [i[key] for i in items]
    if "Red" in statuses:   return "Red"
    if "Yellow" in statuses: return "Yellow"
    return "Green"

def bridge_summary():
    """Return the compact bridge rows matching the screenshot table."""
    alerts_status = "Red" if ACTIVE_ALERTS else "Green"
    return [
        {"Resource": "Alerts",              "status": alerts_status,                       "Details": f"{len(ACTIVE_ALERTS)} active",          "Used By": "All Applications"},
        {"Resource": "Application",        "status": _agg_status(APPLICATIONS),           "Details": f"{len(APPLICATIONS)} apps",             "Used By": ", ".join(a["applicationName"] for a in APPLICATIONS[:3]) + "..."},
        {"Resource": "SQL Databases",           "status": _agg_status(DATABASES),             "Details": f"{len(DATABASES)} databases",            "Used By": "Multiple Applications"},
        {"Resource": "Infrastructure",       "status": _agg_status(DevOps_PIPELINES),         "Details": f"{len(DevOps_PIPELINES)} pipelines",        "Used By": "DevOps Team, Data Team"},
        {"Resource": "SSL certificates",       "status": _agg_status(SERVICE_PLANS),         "Details": f"{len(SERVICE_PLANS)} plans",            "Used By": "Multiple Applications"},
        {"Resource": "Snow Incidents",      "status": _agg_status(BATCH_ACCOUNTS),        "Details": f"{len(BATCH_ACCOUNTS)} accounts",        "Used By": "React, Winshuttle"},
        {"Resource": "Background Processes","status": _agg_status(BACKGROUND_PROCESSES),  "Details": f"{len(BACKGROUND_PROCESSES)} processes", "Used By": "Multiple Applications"},
        {"Resource": "Secrets",             "status": "Red" if any(s["status"] == "expired" for s in SECRETS) else "Yellow", "Details": f"{sum(1 for s in SECRETS if s['status']=='expired')} expired", "Used By": "All Applications"},
    ]

def get_infrastructure_data(app_name: str, time_range: str = "24h") -> pd.DataFrame:
    config = {"1h": (60,"1min"), "6h": (72,"5min"), "24h": (96,"15min"), "7d": (168,"1h"), "30d": (120,"6h")}
    periods, freq = config.get(time_range, (96, "15min"))
    np.random.seed(abs(hash(app_name)) % 10000)
    ts = pd.date_range(end=datetime.now(), periods=periods, freq=freq)
    app = next((a for a in APPLICATIONS if a["applicationName"] == app_name), None)
    deg = app and app["status"] in ["Yellow", "Red"]
    avail = np.random.normal(97.0 if deg else 99.6, 0.9 if deg else 0.25, periods).clip(90, 100)
    rt    = np.abs(np.random.normal(850 if deg else 175, 220 if deg else 45, periods)).clip(10, 5000)
    req   = np.abs(np.random.normal(350, 70, periods)).astype(int)
    exc   = np.random.poisson(2.5 if deg else 0.15, periods)
    return pd.DataFrame({"Timestamp": ts, "Availability (%)": avail.round(2), "Response Time (ms)": rt.round(1), "Requests": req, "Exceptions": exc})

def get_user_analytics_data(app_name: str, time_range: str = "7d") -> pd.DataFrame:
    config = {"1d": (24,"1h"), "7d": (7,"1D"), "30d": (30,"1D"), "90d": (90,"1D")}
    periods, freq = config.get(time_range, (7, "1D"))
    np.random.seed(abs(hash(app_name)) % 10000)
    ts = pd.date_range(end=datetime.now(), periods=periods, freq=freq)
    base = abs(hash(app_name) % 4000) + 500
    users    = np.abs(np.random.normal(base, base * 0.15, periods)).astype(int)
    sessions = (users * np.random.uniform(1.2, 2.5, periods)).astype(int)
    views    = (sessions * np.random.uniform(3, 8, periods)).astype(int)
    return pd.DataFrame({"Date": ts, "Active Users": users, "Sessions": sessions, "Page Views": views})

def get_db_procedure_history(db_name: str) -> pd.DataFrame:
    """Generate stored procedure execution history for a database.
    Procedures are derived from the owning application's business description."""

    # Procedures per database — tied to application purpose from APPLICATIONS descriptions
    DB_PROCEDURES = {
        "ReactDB": [
            # React: "Reporting, Event Capture, Availability Information, Compliance Processing, Transfer of Data"
            ("sp_GenerateAvailabilityReport",
             "SELECT a.unit_id, a.status, a.downtime_hrs, u.site_name\nFROM availability a\nJOIN units u ON a.unit_id = u.id\nWHERE a.report_date >= DATEADD(DAY, -7, GETDATE())\nORDER BY a.downtime_hrs DESC"),
            ("sp_ProcessComplianceData",
             "MERGE compliance_records AS t\nUSING staging_compliance AS s ON t.record_id = s.record_id\nWHEN MATCHED THEN\n  UPDATE SET t.status = s.status, t.updated_at = GETDATE()\nWHEN NOT MATCHED THEN\n  INSERT (record_id, status, created_at) VALUES (s.record_id, s.status, GETDATE())"),
            ("sp_CaptureEventLog",
             "INSERT INTO event_log (event_type, application, severity, captured_at, payload)\nSELECT event_type, application, severity, GETDATE(), payload\nFROM staging_events\nWHERE processed = 0 AND captured_at > DATEADD(HOUR, -1, GETDATE())"),
            ("sp_TransferDataToWarehouse",
             "INSERT INTO warehouse.dbo.fact_availability\nSELECT unit_id, CAST(report_date AS DATE),\n       SUM(downtime_hrs), COUNT(incidents)\nFROM availability\nGROUP BY unit_id, CAST(report_date AS DATE)"),
            ("sp_CalculateAvailabilityMetrics",
             "UPDATE availability_summary\nSET avg_availability = sub.avg, total_incidents = sub.cnt\nFROM (\n  SELECT unit_id, AVG(availability_pct) avg, COUNT(*) cnt\n  FROM availability\n  WHERE report_date >= DATEADD(MONTH, -1, GETDATE())\n  GROUP BY unit_id\n) sub\nWHERE availability_summary.unit_id = sub.unit_id"),
        ],
        "ModeDB": [
            # Mode: "Management of Operational Data and Events"
            ("sp_UpdateOperationalEvent",
             "UPDATE operational_events\nSET status = @status, updated_by = @user,\n    updated_at = GETDATE(), resolution_notes = @notes\nWHERE event_id = @id AND status NOT IN ('Closed', 'Archived')"),
            ("sp_SyncOperationalData",
             "MERGE operational_data AS t\nUSING (\n  SELECT * FROM source_systems.dbo.events\n  WHERE sync_timestamp > @last_sync\n) AS s ON t.event_id = s.event_id\nWHEN MATCHED THEN UPDATE SET t.data = s.data, t.synced_at = GETDATE()\nWHEN NOT MATCHED THEN INSERT VALUES (s.event_id, s.data, GETDATE())"),
            ("sp_ArchiveCompletedEvents",
             "INSERT INTO events_archive\nSELECT * FROM operational_events\nWHERE status = 'Closed'\n  AND updated_at < DATEADD(DAY, -90, GETDATE());\n\nDELETE FROM operational_events\nWHERE event_id IN (\n  SELECT event_id FROM events_archive\n  WHERE archived_at >= DATEADD(MINUTE, -5, GETDATE())\n)"),
            ("sp_GenerateOperationsReport",
             "SELECT e.event_type,\n       COUNT(*) AS total,\n       AVG(DATEDIFF(MINUTE, e.created_at, e.resolved_at)) AS avg_resolution_mins,\n       SUM(CASE WHEN e.priority = 'High' THEN 1 ELSE 0 END) AS high_priority\nFROM operational_events e\nWHERE e.created_at >= @start_date\nGROUP BY e.event_type\nORDER BY total DESC"),
        ],
        "UP Tool": [
            # UP Tool: "Engineering teams create job proposals / Customer Proposals"
            ("sp_CreateJobProposal",
             "INSERT INTO proposals\n  (proposal_ref, customer_id, engineer_id, description, estimated_cost, status, created_at)\nVALUES\n  (@ref, @cust, @eng, @desc, @cost, 'Draft', GETDATE());\nSELECT SCOPE_IDENTITY() AS proposal_id"),
            ("sp_UpdateProposalStatus",
             "UPDATE proposals\nSET status = @status, reviewed_by = @reviewer,\n    reviewed_at = GETDATE(), review_comments = @comments\nWHERE proposal_id = @id;\n\nINSERT INTO proposal_audit (proposal_id, old_status, new_status, changed_by, changed_at)\nVALUES (@id, @old_status, @status, @reviewer, GETDATE())"),
            ("sp_GenerateCustomerProposal",
             "SELECT p.proposal_ref, c.company_name, c.contact_name,\n       SUM(li.unit_cost * li.quantity) AS total_cost,\n       STRING_AGG(li.description, '; ') AS line_items\nFROM proposals p\nJOIN customers c ON p.customer_id = c.id\nJOIN proposal_line_items li ON p.proposal_id = li.proposal_id\nWHERE p.proposal_id = @id\nGROUP BY p.proposal_ref, c.company_name, c.contact_name"),
            ("sp_CalculateProposalCosts",
             "UPDATE proposal_line_items\nSET unit_cost = r.rate * (1 + m.markup_pct / 100.0)\nFROM rates r\nJOIN markup_config m ON r.category = m.category\nWHERE proposal_line_items.rate_code = r.rate_code\n  AND proposal_line_items.proposal_id = @id"),
        ],
        "UK IaaS DB server": [
            # Eclipse (PTW/Risk), Opralog (Shift Handover), Winshuttle (SAP), Aveva PI (Plant Data)
            ("sp_SyncPermitToWork",
             "MERGE ptw_records AS t\nUSING staging_ptw AS s ON t.permit_id = s.permit_id\nWHEN MATCHED THEN\n  UPDATE SET t.status = s.status, t.risk_level = s.risk_level, t.updated_at = GETDATE()\nWHEN NOT MATCHED THEN\n  INSERT (permit_id, site_id, issued_to, risk_level, valid_from, valid_to, status)\n  VALUES (s.permit_id, s.site_id, s.issued_to, s.risk_level, s.valid_from, s.valid_to, 'Active')"),
            ("sp_UpdateRiskAssessment",
             "UPDATE risk_assessments\nSET risk_score = @score, mitigations = @mitigations,\n    assessed_by = @assessor, assessed_at = GETDATE(),\n    next_review = DATEADD(MONTH, 3, GETDATE())\nWHERE assessment_id = @id AND site_id = @site"),
            ("sp_CollectPlantTelemetry",
             "INSERT INTO plant_telemetry (station_id, parameter_code, value, unit, collected_at)\nSELECT s.station_id, p.param_code, p.value, p.unit, GETDATE()\nFROM staging_pi_data p\nJOIN plant_stations s ON p.tag_prefix = s.tag_prefix\nWHERE p.collected_at > @last_collection"),
            ("sp_ProcessSAPTransaction",
             "INSERT INTO sap_transactions\n  (txn_id, doc_type, amount, cost_centre, posting_date, imported_at)\nVALUES\n  (@txn_id, @doc_type, @amount, @cost_centre, @posting_date, GETDATE())"),
            ("sp_SyncShiftHandover",
             "MERGE shift_handovers AS t\nUSING incoming_handovers AS s ON t.handover_id = s.handover_id\nWHEN MATCHED AND s.status = 'Updated' THEN\n  UPDATE SET t.notes = s.notes, t.action_items = s.items, t.updated_at = GETDATE()\nWHEN NOT MATCHED THEN\n  INSERT (handover_id, shift_id, from_engineer, to_engineer, notes, action_items, created_at)\n  VALUES (s.handover_id, s.shift_id, s.from_engineer, s.to_engineer, s.notes, s.items, s.created_at)"),
        ],
        "UK PaaS DB server": [
            # All Web apps: React, Mode, VMS, Opralog
            ("sp_LogWebRequest",
             "INSERT INTO request_log\n  (session_id, user_id, endpoint, method, response_code, duration_ms, requested_at)\nVALUES\n  (@session, @user, @endpoint, @method, @code, @dur, GETDATE())"),
            ("sp_CleanupExpiredSessions",
             "DELETE FROM user_sessions WHERE expires_at < GETDATE();\nDELETE FROM temp_tokens WHERE created_at < DATEADD(HOUR, -2, GETDATE());\nUPDATE session_stats SET last_cleanup = GETDATE() WHERE server_id = @@SERVERNAME"),
            ("sp_AggregateVisitorData",
             "INSERT INTO visitor_summaries\n  (visit_date, site_id, total_visitors, peak_concurrent, avg_duration_mins)\nSELECT\n  CAST(check_in AS DATE), site_id,\n  COUNT(DISTINCT visitor_id),\n  MAX(concurrent_count),\n  AVG(DATEDIFF(MINUTE, check_in, check_out))\nFROM visitor_log\nWHERE check_in >= @start\nGROUP BY CAST(check_in AS DATE), site_id"),
            ("sp_RefreshMaterializedViews",
             "EXEC sp_refreshview 'vw_active_permits';\nEXEC sp_refreshview 'vw_daily_availability';\nEXEC sp_refreshview 'vw_shift_summary';\nUPDATE view_refresh_log\nSET last_refreshed = GETDATE(), next_refresh = DATEADD(MINUTE, 15, GETDATE())\nWHERE view_name IN ('vw_active_permits', 'vw_daily_availability', 'vw_shift_summary')"),
            ("sp_ValidateDataIntegrity",
             "SELECT 'OrphanedSessions' AS check_type, COUNT(*) AS violations\nFROM request_log rl\nWHERE NOT EXISTS (SELECT 1 FROM user_sessions us WHERE us.session_id = rl.session_id)\nUNION ALL\nSELECT 'NullUserIds', COUNT(*)\nFROM request_log WHERE user_id IS NULL AND endpoint NOT LIKE '/public/%'\nUNION ALL\nSELECT 'FutureDates', COUNT(*)\nFROM visitor_log WHERE check_in > GETDATE()"),
        ],
    }

    FAIL_ERRORS = [
        "Timeout expired. The timeout period elapsed prior to completion of the operation or the server is not responding.",
        "Violation of PRIMARY KEY constraint 'PK_{table}'. Cannot insert duplicate key in object 'dbo.{table}'.",
        "The transaction log for database '{db}' is full due to 'LOG_BACKUP'. Free log space or increase log size.",
        "Transaction (Process ID {pid}) was deadlocked on lock resources with another process. Rerun the transaction.",
        "Cannot insert the value NULL into column '{col}'. Column does not allow nulls. INSERT fails.",
        "Conversion failed when converting the nvarchar value '{val}' to data type int.",
        "Invalid object name '{obj}'. The referenced table or view does not exist in the current database context.",
        "Arithmetic overflow error converting expression to data type int. Use BIGINT or DECIMAL instead.",
    ]

    db = next((d for d in DATABASES if d["databaseName"] == db_name), None)
    procs = DB_PROCEDURES.get(db_name, DB_PROCEDURES["UK PaaS DB server"])
    rng = random.Random(abs(hash(db_name)) % 10000)

    fail_weight = 4 if db and db["status"] == "Red" else 2 if db and db["status"] == "Yellow" else 1
    executors   = ["app-service-mi", "report-runner-svc", "etl-agent", "batch-job", "api-gateway", "scheduled-task"]

    rows = []
    for _ in range(rng.randint(18, 25)):
        proc_name, query = rng.choice(procs)
        ts     = datetime.now() - timedelta(hours=rng.randint(0, 48), minutes=rng.randint(0, 59))
        status = rng.choices(["Success", "Failed"], weights=[10, fail_weight])[0]
        rows.append({
            "Timestamp":     ts.strftime("%Y-%m-%d %H:%M:%S"),
            "Procedure":     proc_name,
            "Status":        status,
            "Duration (ms)": rng.randint(6000, 32000) if status == "Failed" else rng.randint(60, 7500),
            "Rows Affected": 0 if status == "Failed" else rng.randint(50, 500000),
            "Executed By":   rng.choice(executors),
            "Error Message": rng.choice(FAIL_ERRORS) if status == "Failed" else "",
            "Query":         query,
        })

    return pd.DataFrame(rows).sort_values("Timestamp", ascending=False).reset_index(drop=True)

# keep old name as alias for any remaining references
def get_azure_sql_history(app_name: str) -> pd.DataFrame:
    return get_db_procedure_history(app_name)
