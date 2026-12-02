---
id: STD-ARC
kind: standard
title: Architecture
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Architecture (`STD-ARC`)

## Rules

### STD-ARC-001 Respect existing module boundaries
- level: `must`
- rule: Changes follow the existing module, layer, and package boundaries of the
  project; a new cross-boundary dependency is introduced only when the
  architecture recorded in `W4` declares it.
- rationale: Silent boundary erosion makes later changes riskier and breaks the
  ownership assumptions of parallel stories.
- check: Every new import or call that crosses a module boundary is declared in
  the `W4` architecture; otherwise it is a finding.

### STD-ARC-002 Record technical decisions with alternatives
- level: `must`
- rule: Every non-trivial technical decision is recorded with the alternatives
  considered, the chosen option, and the reason.
- rationale: Recorded decisions let reviewers and later work check consistency
  instead of guessing intent.
- check: The `W4` architecture lists `technical_decisions` with alternatives for
  each new component, contract, or data-model change.

### STD-ARC-003 Prefer the smallest design that meets the PRD
- level: `should`
- rule: Add no layer, abstraction, or configuration point that no requirement or
  acceptance criterion of the PRD needs.
- rationale: Speculative structure adds cost and review surface without value.
- check: Each new abstraction is traceable to a requirement or acceptance
  criterion, or to a recorded technical decision.

### STD-ARC-004 Single source of truth
- level: `must`
- rule: A rule, constant, or piece of business logic has one owner in the code;
  other places reuse it instead of duplicating it.
- rationale: Duplicated logic drifts and produces inconsistent behavior.
- check: No newly duplicated logic or constant across files or stories; the
  integrated review (`W5.3`) checks duplication across stories.

### STD-ARC-005 Shared contracts change explicitly
- level: `must`
- rule: Changes to shared contracts (public interfaces, data models,
  permissions, external integrations) are declared in the architecture and
  owned by one story, normally a `foundation` story.
- rationale: Undeclared contract changes break parallel stories and consumers.
- check: Every changed shared contract is listed in the architecture and appears
  in the `boundaries` of exactly one story.

### STD-ARC-006 Keep dependencies pointing inward
- level: `should`
- rule: Core or domain code does not depend on delivery details (frameworks,
  transport, storage drivers) when the project separates them.
- rationale: Inward dependencies keep core logic testable and replaceable.
- check: No new import from a core or domain module to an adapter,
  infrastructure, or UI module.
