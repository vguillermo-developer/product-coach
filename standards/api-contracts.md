---
id: STD-API
kind: standard
title: API contracts
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# API contracts (`STD-API`)

## Rules

### STD-API-001 Backward compatibility by default
- level: `must`
- rule: Public interfaces (APIs, CLIs, events, file formats, schemas) stay
  backward compatible unless the PRD explicitly allows a breaking change.
- rationale: Consumers break silently when contracts change under them.
- check: No removed or renamed field, parameter, or endpoint and no changed
  semantics without an explicit PRD requirement.

### STD-API-002 Versioned breaking changes
- level: `must`
- rule: An allowed breaking change is versioned or announced through the
  project's mechanism (version bump, new endpoint version, migration note).
- rationale: Consumers need a signal and a transition path.
- check: Every breaking change in the diff comes with a version change or a
  migration note.

### STD-API-003 Contract documented with the change
- level: `must`
- rule: New or changed interfaces update their specification (schema, OpenAPI,
  type definitions, or reference docs) in the same change.
- rationale: An undocumented contract cannot be relied on.
- check: Each changed interface has an updated specification in the diff.

### STD-API-004 Consistent conventions
- level: `should`
- rule: New endpoints or interfaces follow the existing naming, pagination,
  error, and status conventions of the project.
- rationale: Uniform contracts are easier to consume.
- check: New interfaces match the conventions of the existing ones.

### STD-API-005 Contract tests for changed interfaces
- level: `should`
- rule: Changed or new public interfaces are covered by tests on their contract
  (inputs, outputs, errors).
- rationale: Contract tests catch accidental breaking changes.
- check: Each changed interface has a test asserting its request and response
  shape.
