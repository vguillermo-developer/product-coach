---
id: STD-TST
kind: standard
title: Testing
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Testing (`STD-TST`)

## Rules

### STD-TST-001 Tests for each story acceptance criterion
- level: `must`
- rule: Every technical acceptance criterion of a story is covered by at least
  one automated test, or by the verification declared in the story when a test
  is not possible.
- rationale: Acceptance criteria are only verifiable if something exercises them.
- check: Each story acceptance criterion maps to a test or to its declared
  `verification`.

### STD-TST-002 No unrelated test removal or weakening
- level: `must`
- rule: The change does not delete, skip, or weaken tests outside its story
  scope; a test is changed only when the behavior it covers changes.
- rationale: Removing tests to make a change pass hides regressions.
- check: Every removed, skipped, or relaxed test is justified by a behavior
  change in the story.

### STD-TST-003 Deterministic tests
- level: `must`
- rule: Tests do not depend on wall-clock time, randomness, test order, or
  external services without control (fixed seeds, fakes, or injected clocks).
- rationale: Flaky tests erode trust in the whole suite.
- check: New tests use no unseeded randomness, real network, or real time
  without control.

### STD-TST-004 Use the project test framework
- level: `must`
- rule: New tests use the test framework, layout, and helpers already used by the
  project.
- rationale: One test toolchain keeps the suite runnable with one command.
- check: New tests live where the project's runner discovers them and run with
  the existing test command.

### STD-TST-005 Regression test for every fixed defect
- level: `should`
- rule: A defect fix includes a test that fails without the fix.
- rationale: Regression tests keep fixed defects fixed.
- check: Each fix for a reported defect adds or updates a test that covers it.

### STD-TST-006 Test behavior, not implementation
- level: `should`
- rule: Tests assert observable behavior through public interfaces rather than
  private details.
- rationale: Behavior tests survive refactoring and document intent.
- check: New tests do not reach into private members unless no public seam
  exists.
