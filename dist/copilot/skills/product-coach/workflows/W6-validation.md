---
id: W6
name: Validation
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A7
participants: [A7, A2, A3, A6, A1]
entry_criteria:
- Implemented PRD in QA handed from W5
exit_criteria:
- Technical validation passed (A7)
- Functional validation passed (A2)
- Post-implementation UI/UX review passed for every visual_slice
- Validation report with findings classified in-scope / out-of-scope
steps:
- step_id: W6.1
  name: Technical validation
  actor: [A7]
  skill: [validate-technical]
  required_mode: agent
  write_scope: tmp
  independence: required
  inputs:
  - PRD in QA
  - story.v1 acceptance criteria
  - recorded validation strategy
  outputs:
  - technical validation results
  - qa_validation_mode
  - e2e_validation_status
  - manual_validation_owner
- step_id: W6.2
  name: UI/UX post-review
  actor: [A3, A6]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - implemented UI evidence
  - ui_review_pack
  outputs:
  - post-implementation review verdict
- step_id: W6.3
  name: Functional validation
  actor: [A2]
  skill: [validate-functional]
  required_mode: plan
  write_scope: none
  inputs:
  - PRD functional acceptance criteria
  - implemented behavior evidence
  - technical validation results
  outputs:
  - functional validation verdict per criterion
- step_id: W6.4
  name: Validation report
  actor: [A7]
  skill: [validate-technical]
  required_mode: agent
  write_scope: tmp
  independence: required
  inputs:
  - W6.1..W6.3 verdicts
  outputs:
  - consolidated validation report
  - handoff to W7 or rejection_feedback to W5
gate: Both technical and functional validations pass (plus post-implementation review for visual slices)
on_accept: Validation report handed to W7
on_reject: W5 for in-scope fixes (QA -> READY); bounded authorized blocking standard delta to W4; substantial scope to W2 or new work via W1
limits: [MAX_QA_FIX_CYCLES, MAX_ACK_REJECTIONS, MAX_SCOPE_EXPANSIONS, MAX_EVIDENCE_ROUNDS]
accept_targets: [W7]
reject_targets: [W5, W4, W2, W1]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, attribution_reclassified]
migrated_from:
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (QA and closure; UI/UX review)
- references/prompt-presets.md#prd-qa-fix
- references/prompt-presets.md#ui-ux-review
- references/policies/delivery-governance.md#qa-fix
- SKILL.md#execution-mode (step 7)
---

# W6 Validation

## Purpose
Validate the implemented PRD twice: technically by `A7` (story and PRD acceptance
criteria, regressions, negative cases) and functionally by `A2` (product intent
and PRD acceptance criteria). Visual slices also pass the `A3` post-implementation
review. The result is one validation report for `W7`.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W6.1` | Technical validation | `A7` (independent) | `skills/validate-technical` | `agent` | `tmp` | Technical validation results, `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner` (no code edits) |
| `W6.2` | UI/UX post-review | `A3` (+`A6` fit lens) | `skills/review-ui-ux` | `plan` | - | Post-implementation review verdict for every `visual_slice` |
| `W6.3` | Functional validation | `A2` | `skills/validate-functional` | `plan` | - | Functional validation verdict against the PRD acceptance criteria |
| `W6.4` | Validation report | `A7` (independent) | `skills/validate-technical` | `agent` | `tmp` | Consolidated validation report; findings classified in-scope / out-of-scope; compatibility/transition notes when fixes changed implemented behavior |

Sequencing:
- `W6.1`, `W6.2`, and `W6.3` may run in any order against the same build;
  `W6.4` consolidates once all applicable verdicts exist.
- Automated browser/E2E validation runs only with stakeholder approval collected
  by `A1` (`core/invariants.md`); otherwise the recorded non-E2E strategy is
  respected.
- QA Engineer (`A7`) validation runs in a fresh context that did not produce the
  code under validation (`independence: required`; `workflows/README.md`, Roles
  and executions). When the harness cannot provide one, the run continues and
  records `independence: not_achieved`.
- New scope stops the ordinary fix loop. PO/TL assess it and A1 obtains the
  stakeholder disposition. A bounded blocking addition to an open standard PRD
  may use W4.4..W4.6 for its authorized exact delta, with QA -> READY and renewed
  affected review/validation (`core/delivery.md`). Substantial changes or changed
  intent use ordinary refinement/new work through A1, never silent scope growth.
- In-scope fixes preserve the historical PRD intent.

## Gate
- Technical (`A7`) and functional (`A2`) validations both pass.
- Post-implementation review passes for every `visual_slice`.

## On accept
- Validation report handed to `W7`.

## On reject
- In-scope findings: back to `W5` with `rejection_feedback`; PRD `QA -> READY`
  (`MAX_QA_FIX_CYCLES`). Rejections require valid `rejection_feedback`
  (`workflows/README.md`, Rejection feedback).
- Out-of-scope findings or new scope: recorded as candidates for a new PRD;
  `A1` routes them through `W1`.
- Exception: an authorized bounded blocking standard amendment follows the
  explicit W4 delta path above. Accepted nonblocking deferrals update the same
  durable pending/debt record and its report; no automatic increment is created.
- Problems inherited from earlier steps are attributed with the origin
  attribution rules (`workflows/README.md`).

## Roster and parallelism
- Owner: `A7`, coordinated with `A1`.
- Required actors: `A7` (technical), `A2` (functional); `A3` for visual slices,
  with `A6` as optional implementation-fit reviewer.
- `A4`, `A5`, `A6` join only through the `W5` fix loop or for clarification.
- Parallelism: validations are usually sequential; extra executors only if a fix
  loop is opened.
- Consolidation: `A7` publishes one validation report; `A1` presents it in `W7`.

## Limits
`MAX_QA_FIX_CYCLES`, `MAX_ACK_REJECTIONS`, `MAX_SCOPE_EXPANSIONS`,
`MAX_EVIDENCE_ROUNDS` (values in `core/limits.md`).

## Migrated from v3
- Preset `prd-qa-fix` (validation and classification part) -> `W6.1`, `W6.4`;
  fix execution -> `W5.1`; decision `QA -> READY` -> On reject.
- Preset `ui-ux-review` (post-implementation review) -> `W6.2`.
- Route-matrix rows:
  - "QA/fix + QA + in-scope" -> `W6.1` (`in-qa-fix`) with fixes in `W5`.
  - "implemented visual slice pending QA" -> `W6.2`.
- QA/fix sequencing (in-scope vs out-of-scope, new scope stops, intent preserved,
  E2E opt-in respected) -> Sequencing and On reject.
- Spawn policy "QA and closure" (QA part) and "UI/UX review" -> Roster and
  parallelism.
