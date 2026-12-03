---
id: STD-ERR
kind: standard
title: Error handling
version: 1
applies_to: [A4, A5, A6, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Error handling (`STD-ERR`)

## Rules

### STD-ERR-001 No swallowed errors
- level: `must`
- rule: Errors are handled, propagated, or logged with context; an empty catch or
  an ignored error result is not allowed.
- rationale: Swallowed errors turn failures into silent wrong behavior.
- check: No empty error handlers or discarded error values in the diff, unless a
  comment states why ignoring is safe.

### STD-ERR-002 Actionable messages
- level: `must`
- rule: Error messages state what failed and, when possible, what to do next;
  they carry the identifiers needed to diagnose the failure.
- rationale: Actionable errors shorten diagnosis for users and operators.
- check: Each new error message names the failed operation and the relevant
  input or resource.

### STD-ERR-003 Fail fast on invalid state
- level: `should`
- rule: Invalid input or impossible state is detected at the earliest point and
  reported, instead of being carried forward.
- rationale: Late failures are harder to trace back to their cause.
- check: New entry points validate their preconditions before doing work.

### STD-ERR-004 Preserve the cause
- level: `should`
- rule: When an error is wrapped or translated, the original cause is kept.
- rationale: The original cause is often the only clue to the real failure.
- check: Wrapped errors keep the source error (chaining, `cause`, or equivalent).

### STD-ERR-005 Consistent error contract
- level: `must`
- rule: Errors that cross a module or API boundary use the error types, codes, or
  shapes already defined by the project for that boundary.
- rationale: Callers rely on one predictable error contract.
- check: New boundary errors use the existing error types or response shape.
