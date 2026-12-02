---
id: STD-SEC
kind: standard
title: Security
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Security (`STD-SEC`)

## Rules

### STD-SEC-001 No secrets in code
- level: `must`
- rule: Credentials, tokens, keys, and passwords are never written to source
  code, tests, fixtures, or documentation; they come from the project's secret
  mechanism.
- rationale: Committed secrets leak through history and copies.
- check: No literal secret or credential-like value in the diff.

### STD-SEC-002 Validate external input
- level: `must`
- rule: Input from users, files, network, and other systems is validated (type,
  size, format, allowed values) before use.
- rationale: Unvalidated input is the root of most injection and corruption
  defects.
- check: Each new entry point that receives external input validates it before
  use.

### STD-SEC-003 Least privilege
- level: `must`
- rule: New code, services, and credentials request only the permissions they
  need.
- rationale: Narrow permissions limit the damage of a defect or compromise.
- check: New permissions, scopes, or roles are the minimum the feature needs and
  are listed in the architecture.

### STD-SEC-004 Safe construction of commands and queries
- level: `must`
- rule: Queries, shell commands, paths, and markup are built with parameterized
  or escaping APIs, never by concatenating untrusted input.
- rationale: String-built commands enable injection.
- check: No untrusted value concatenated into a query, command, path, or markup.

### STD-SEC-005 Authorization on every protected operation
- level: `must`
- rule: Every operation on protected data or actions checks the caller's
  authorization on the server side.
- rationale: Client-side checks can be bypassed.
- check: New protected endpoints or operations perform an authorization check.

### STD-SEC-006 Protect sensitive data
- level: `should`
- rule: Sensitive data is not exposed in responses, URLs, or error messages
  beyond what the feature needs.
- rationale: Over-exposure creates privacy and security incidents.
- check: New outputs contain no sensitive field that the PRD does not require.
