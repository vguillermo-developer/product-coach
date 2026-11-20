---
id: STD-STY
kind: standard
title: Code style
version: 1
applies_to: [A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Code style (`STD-STY`)

## Rules

### STD-STY-001 Follow the project formatter and linter
- level: `must`
- rule: When the project has a formatter or linter configuration, changed code
  passes it with the project settings; project conventions take precedence over
  these defaults.
- rationale: Tooling is the cheapest consistent style authority and reflects the
  project's own choices.
- check: The configured formatter and linter report no new issue on the changed
  files.

### STD-STY-002 Consistent naming
- level: `must`
- rule: New names follow the naming conventions already used in the surrounding
  code (case, prefixes, domain vocabulary), and the same concept keeps the same
  name across the change.
- rationale: Inconsistent names hide relationships and slow reading.
- check: New identifiers match the conventions of their module; no concept has
  two names within the change.

### STD-STY-003 Match the surrounding code
- level: `should`
- rule: New code mirrors the structure and idioms of the code around it rather
  than introducing a competing style.
- rationale: A codebase read in one style is easier to maintain.
- check: Changed code uses the same patterns (error handling, iteration,
  module layout) as its neighbors, or a recorded decision explains why not.

### STD-STY-004 Small, focused units
- level: `should`
- rule: Functions and modules do one thing; long or deeply nested units are split
  when the change touches them substantially.
- rationale: Focused units are easier to test, review, and reuse.
- check: New functions have a single purpose that can be stated in one sentence.

### STD-STY-005 No dead or commented-out code
- level: `must`
- rule: The change leaves no unused code, unused imports, or commented-out code
  blocks.
- rationale: Dead code misleads readers and decays.
- check: No unused symbols or commented-out code in the diff.
