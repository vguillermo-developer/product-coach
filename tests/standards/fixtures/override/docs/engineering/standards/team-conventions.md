---
id: STD-TEAM
title: Team conventions
version: 1
applies_to: [A5, A6, A8]
stack: any
---

# Team conventions

### STD-TEAM-001 Feature flags for user-visible changes
- level: `must`
- rule: User-visible behavior changes ship behind a feature flag.
- rationale: The team releases continuously.
- check: Each user-visible change is guarded by a flag.
