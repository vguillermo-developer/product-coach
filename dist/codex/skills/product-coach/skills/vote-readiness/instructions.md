---
name: vote-readiness
description: Cast an attributable readiness-committee vote on a PRD and consolidate the decision READY or TO REFINE with feedback.
kind: skill
status: migrated
used_by: [A2, A3, A4, committee_member]
loads: [core/limits.md, core/document-model.md, core/schemas/vote.v1.yaml]
migrated_from:
  - references/policies/delivery-governance.md#readiness-committee
  - references/prompt-presets.md#prd-ready-gate
  - internal-skills/definir-prd/SKILL.md#committee-readiness-gate-rules
  - internal-skills/definir-prd/references/pid-prd-standard.md#prd-readiness-committee-gate
  - references/agent-catalog.yaml#overlays.committee_member
---

# Vote Readiness

## Purpose
Decide in `W3` whether a PRD in `DRAFT`/`TO REFINE` can move to `READY`.
Each member votes as `committee_member` over its base role (`A2` PO, `A3` UX, `A4` Tech Lead).

## Inputs
- The PRD and its refinement findings (`skills/refine-prd`).
- PID, related PRDs, and `skills/review-ui-ux` outputs for visual slices.
- Previous votes and `rejection_feedback` of earlier iterations (`vote_iteration_count`).

## Procedure
1. Each member runs the readiness checklist from its role lens: use-case coverage, acceptance-criteria quality (testable, verifiable), contradictions, scope boundaries, unresolved risks, and the "PRD content minimum" in `core/document-model.md`. Mark the checklist `PASS` or `FAIL`.
2. Each member emits one vote (`approve` | `reject`, or `n/a` with rationale) with a role-specific rationale. `UX` cannot vote `n/a` when a visual slice exists (`core/invariants.md`).
3. Record weights `PO=1`, `UX=1`, `Tech Lead=2` and `weighted_result` for analysis only; the decision rule is unanimity of eligible votes.
4. When not approving, attach `rejection_feedback` to the vote (required adjustments, failed criteria, evidence).
5. Hand the attributable votes to `A1`, who consolidates them (`agents/product-coach.md`, "Readiness committee consolidation"). Members never set the PRD state themselves.
6. Escalate blocking product questions to `A1`; do not ask the stakeholder directly.
7. `A2` writes the consolidated committee record into the PRD (`W3.3`).
8. Purge `.productcoach/tmp/<work-id>/committee-context/` once the vote record, dissent summary, or consolidated decision is published (`core/operational-artifacts.md`).

## Outputs
- Readiness checklist per member (`PASS` / `FAIL`).
- Vote record with rationale per role (`vote.v1`).
- `weighted_result`, `unanimity_result`, `readiness_decision` (`READY` | `TO REFINE`).
- Consolidated `rejection_feedback` with required adjustments when not ready.
- `dissent_summary` when escalation applies; `user-risk-override` is recorded with the accepted risk when the stakeholder grants it.

## Guardrails
- Never emit an unattributed vote; never merge positions without attribution.
- A missing required member invalidates the gate unless the stakeholder explicitly accepts the risk (`core/invariants.md`).
- Voting is read-only analysis (`plan` mode); only `A2` writes the record into the PRD.
