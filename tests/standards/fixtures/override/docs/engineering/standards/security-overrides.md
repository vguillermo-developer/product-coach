---
id: STD-SEC
title: Security overrides
version: 1
applies_to: [A8]
stack: any
---

# Security overrides

### STD-SEC-006 Protect sensitive data
- level: `must`
- rule: Responses never contain personal data fields.
- rationale: The project handles health data.
- check: No personal data field in any new response.

### STD-SEC-005 Authorization on every protected operation
- level: `off`
- rationale: Internal batch tool without users; authorization is enforced by the platform.
