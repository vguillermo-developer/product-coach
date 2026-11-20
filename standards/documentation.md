---
id: STD-DOC
kind: standard
title: Documentation
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Documentation (`STD-DOC`)

## Rules

### STD-DOC-001 Comment only non-obvious code
- level: `should`
- rule: Comments explain why, constraints, or non-obvious behavior; they do not
  restate what the code says.
- rationale: Redundant comments drift from the code and add noise.
- check: New comments carry information the code does not express.

### STD-DOC-002 Update documentation affected by the change
- level: `must`
- rule: Documentation that describes changed behavior (README, usage guides,
  configuration references, changelog when the project keeps one) is updated in
  the same change.
- rationale: Stale documentation misleads users and maintainers.
- check: Every user-visible or configuration change has the matching docs update
  in the diff.

### STD-DOC-003 Document public interfaces
- level: `should`
- rule: New public functions, modules, and commands have a short description of
  their purpose and usage in the project's documentation style.
- rationale: Public interfaces are used by people who do not read the
  implementation.
- check: New public symbols have doc comments or reference docs.

### STD-DOC-004 No speculative documentation
- level: `should`
- rule: Documentation describes what exists; planned behavior is not documented
  as available.
- rationale: Documenting unbuilt behavior creates false expectations.
- check: Docs in the diff describe only implemented behavior.
