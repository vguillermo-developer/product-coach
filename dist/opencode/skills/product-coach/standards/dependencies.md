---
id: STD-DEP
kind: standard
title: Dependencies
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Dependencies (`STD-DEP`)

## Rules

### STD-DEP-001 Evaluate before adding or updating
- level: `must`
- rule: A third-party code dependency is added or updated only after a closed
  dependency evaluation (`W4.2`, `skills/evaluate-dependency`).
- rationale: Dependencies bring maintenance, security, and license obligations.
- check: Every dependency added or updated in the diff has a dependency
  evaluation block in the `W4` plan.

### STD-DEP-002 Pin versions per ecosystem norms
- level: `must`
- rule: Dependency versions are declared as the ecosystem expects (lockfile,
  pinned or bounded ranges) and the lockfile is updated with the manifest.
- rationale: Unpinned dependencies make builds irreproducible.
- check: Manifest and lockfile changes are consistent; no unbounded version
  range where the ecosystem pins.

### STD-DEP-003 Prefer what is already available
- level: `should`
- rule: Use the standard library or a dependency the project already has before
  adding a new one.
- rationale: Fewer dependencies mean a smaller attack and maintenance surface.
- check: A new dependency is not redundant with the standard library or an
  existing dependency, or the evaluation explains why it is needed.

### STD-DEP-004 Compatible licenses
- level: `must`
- rule: New dependencies have a license compatible with the project's license
  and distribution model.
- rationale: Incompatible licenses create legal risk.
- check: The dependency evaluation records the license and its compatibility.

### STD-DEP-005 Use the ecosystem package manager
- level: `must`
- rule: Dependencies are managed with the project's package manager; no vendored
  copies or manual edits of generated lockfiles unless the project does so.
- rationale: Manual dependency handling drifts from the declared state.
- check: Dependency changes come through the manifest and the package manager.
