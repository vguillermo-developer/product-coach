---
name: design-architecture
description: Assess a READY PRD and propose the architecture for it, applying the effective engineering standards (stub).
kind: skill
status: stub
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
used_by: [A4]
loads: []
---

# Design Architecture (stub)

Final definition is owned by `PRD-product-coach-v4-workflows-handoffs-01` (with standards resolution from `PRD-product-coach-v4-engineering-standards-01`). Until then, the PID sections "Workflows" (`W4`), "Engineering standards", and "Dependency evaluation" are authoritative.

## Intent
- First step of `W4`, owned by `A4`, run in `plan` mode right after `W3` sets the PRD to `READY`. It produces no code.
- Assess whether the `READY` PRD is implementable. If not, reject to `W2` with `rejection_feedback` (category `feasibility_issue` or `architecture_issue`); the PRD returns to `TO REFINE`.
- Propose the architecture for the change, consulting `standards_effective` when present. When no standards are effective, `A4` decides and records its technical decisions in the architecture; `A8` later reviews consistency against them.
- Open `skills/evaluate-dependency` when the solution may introduce or update a third-party code dependency.
- For a visual slice, trigger the `W4` pre-implementation review (`skills/review-ui-ux`).
- Hand the architecture straight to `skills/decompose-stories`; there is no extra architecture gate.
- `A1` presents the architecture with the plan summary when collecting the stakeholder go-ahead before `W5`.

## Expected outputs
- Architecture with recorded technical decisions (evidence, owner, confidence).
- `standards_effective` reference.
- Dependency evaluation trigger, when applicable.
