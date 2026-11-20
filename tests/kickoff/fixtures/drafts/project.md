---
id: STD-PRJ
kind: standard
title: Project decisions and notes
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
---

# Project decisions and notes (`STD-PRJ`)

## Rules

### STD-PRJ-001 One deployable container image
- level: `should`
- rule: The application ships as one container image built from `Dockerfile`.
- rationale: Project decision recorded in Project Kick-off (`W0`); evidence
  `Dockerfile`.
- check: The change keeps a single `Dockerfile` at the repository root.
