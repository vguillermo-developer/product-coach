---
id: STD-OBS
kind: standard
title: Observability
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Observability (`STD-OBS`)

## Rules

### STD-OBS-001 Meaningful logs at boundaries
- level: `should`
- rule: Calls to external systems, entry points, and failures are logged with
  enough context to trace a request, using the project's logging facility.
- rationale: Boundary logs are the first diagnostic tool in production.
- check: New boundary calls and error paths log the operation and its outcome.

### STD-OBS-002 No sensitive data in logs
- level: `must`
- rule: Logs, metrics, and traces never contain secrets, credentials, or personal
  data beyond what the project explicitly allows.
- rationale: Logs are widely accessible and long-lived.
- check: No new log statement outputs secrets, tokens, or personal data.

### STD-OBS-003 Appropriate log levels
- level: `should`
- rule: Log levels match severity: errors for failures needing attention,
  warnings for degraded behavior, lower levels for diagnostics.
- rationale: Wrong levels create noise or hide incidents.
- check: New log statements use a level that matches their severity.

### STD-OBS-004 Use the project's logging and metrics facilities
- level: `must`
- rule: New code logs and emits metrics through the project's existing
  facilities, not through ad-hoc output.
- rationale: Ad-hoc output escapes collection and formatting.
- check: No new direct console or standard-output prints in production code
  where a logger exists.
