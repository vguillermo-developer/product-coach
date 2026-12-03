---
id: STD-FE
kind: standard
title: Frontend
version: 1
applies_to: [A4, A6, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Frontend (`STD-FE`)

Applies to visual slices. The visual acceptance criteria of the PRD, owned by the
UX/UI Designer (`A3`), are the reference for these rules.

## Rules

### STD-FE-001 Visual states covered
- level: `must`
- rule: Every view or component changed by the story handles the states listed
  in the visual acceptance criteria (for example loading, empty, error, success,
  disabled).
- rationale: Missing states are the most common visual defect.
- check: Each state named in the visual acceptance criteria is implemented and
  reachable.

### STD-FE-002 Accessibility basics
- level: `must`
- rule: Interactive elements are keyboard reachable, have accessible names,
  visible focus, and sufficient contrast; images have text alternatives.
- rationale: Accessibility is a baseline quality and often a legal requirement.
- check: New interactive elements have labels and focus handling; new images
  have alternatives.

### STD-FE-003 Responsive behavior per UX criteria
- level: `must`
- rule: Layouts behave as the UX acceptance criteria specify at the declared
  breakpoints or viewport sizes.
- rationale: Layout defects at other sizes are invisible during development.
- check: The changed views are verified at each breakpoint named in the UX
  criteria.

### STD-FE-004 Reuse the design system
- level: `should`
- rule: Use the project's existing components, tokens, and styles before adding
  new ones.
- rationale: Reuse keeps the interface consistent and smaller.
- check: New components or style values are not duplicates of existing ones.

### STD-FE-005 User-facing text is externalized when the project localizes
- level: `should`
- rule: When the project uses localization, new user-facing text goes through
  it.
- rationale: Hard-coded text blocks translation.
- check: No new hard-coded user-facing string in a localized project.
