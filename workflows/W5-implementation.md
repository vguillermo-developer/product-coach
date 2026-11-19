---
id: W5
name: Implementation
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A4
participants: [A4, A5, A7, A8, A2, proposer_engineer, A1]
entry_criteria:
- Stories and execution plan handed from W4
- Stakeholder go-ahead recorded, or a per-PRD pre-authorization present
- Or rejection_feedback from W6 (PRD QA -> READY for in-scope fixes)
- Or W7 feedback classified as an implementation defect
exit_criteria:
- All stories implemented within their boundaries
- Every story review approved by A8
- Final integrated review approved by A8
- PRD READY -> QA recorded
steps:
- step_id: W5.1
  actor: [A5, A7]
  skill: [implement-story]
  required_mode: agent
  write_scope: code
  inputs:
  - story.v1
  - execution plan
  - architecture
  - standards_effective
  - rejection_feedback on retry
  outputs:
  - story implemented within its boundaries
  - status block
  - handoff to A8
- step_id: W5.2
  actor: [A8]
  skill: [review-code]
  required_mode: plan
  write_scope: none
  inputs:
  - implemented story and diff
  - story.v1
  - standards_effective
  outputs:
  - per-story review verdict
  - rejection_feedback when rejected
- step_id: W5.3
  actor: [A8]
  skill: [review-code]
  required_mode: plan
  write_scope: none
  inputs:
  - all approved stories
  - integrated diff
  - architecture
  outputs:
  - integrated review verdict
  - rejection_feedback when rejected
- step_id: W5.4
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - A8 approvals
  - A4 completion report
  outputs:
  - "PRD READY -> QA or non-transition reason"
  - handoff to W6
gate: All stories approved by A8 in per-story review, plus the final integrated review
on_accept: PRD READY -> QA and handoff to W6
on_reject: story back to its implementer with rejection_feedback; blocking issues back to W4 for replan
limits: [MAX_REVIEW_CYCLES, MAX_REPLAN_CYCLES, MAX_HOTSPOT_COLLISIONS, MAX_SCOPE_EXPANSIONS, MAX_ACK_REJECTIONS]
accept_targets: [W6]
reject_targets: [W5, W4]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached]
migrated_from:
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (Implementation)
- references/prompt-presets.md#prd-implement-ready-standard
- references/policies/delivery-governance.md#planner
- references/policies/delivery-governance.md#implementation-handoff
- SKILL.md#orchestration-workflow (step 16)
- SKILL.md#execution-mode (step 6)
---

# W5 Implementation

## Purpose
`A5`/`A7` implement the technical stories from `W4`, in parallel where the plan
allows. `A8` independently reviews every story and then the integrated change.
When the code-review gate passes, the PRD moves `READY -> QA`.

## Steps

| Step | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|
| `W5.1` | `A5`* (non-visual) / `A7`* (visual) | `skills/implement-story` | `agent` | `code` | Story implemented within its `boundaries`, local plan when the story runs in a parallel group, `reconciliation_notes`, per-story status |
| `W5.2` | `A8` | `skills/review-code` | `plan` | - | Per-story review verdict (code inconsistencies, compliance with `standards_effective`) |
| `W5.3` | `A8` | `skills/review-code` | `plan` | - | Final integrated review verdict (cross-story consistency, standards compliance) |
| `W5.4` | `A2` | `skills/write-prd` | `agent` | `docs` | PRD `READY -> QA` recorded on the trigger from `A1`, or an explicit non-transition reason reported to `A1`; `handoff` to `W6` |

Sequencing:
- `W5.1` starts only after the stakeholder go-ahead or a recorded per-PRD
  pre-authorization (`core/invariants.md`, Implementation confirmation).
- `foundation` stories run first; parallel groups run only after them and only
  with disjoint `boundaries`.
- Each story goes `W5.1 -> W5.2`; `W5.3` runs once all stories are approved.
- `W5.4` runs only when all stories are implemented, every story review is
  approved, and the integrated review is approved.
- Development-team questions escalate `A5`/`A7` -> `A4` -> `A2` -> `A1`; no
  development agent addresses the stakeholder.
- If a third-party code dependency appears that was not evaluated, stop and
  return to `W4.2`.

## Gate
- All stories implemented and approved by `A8` per story, plus the final
  integrated review approved by `A8`. `A8` owns the code-review gate.

## On accept
- PRD `READY -> QA`; validation handed to `W6`.

## On reject
- `A8` rejects a story or the integrated review: back to the implementer with
  `rejection_feedback` (`MAX_REVIEW_CYCLES`, counted separately per story review
  and for the integrated review); then escalate to `A4`.
- An implementer hits a blocking issue (shared contract, plan gap, architecture
  issue): back to `W4` for replan with `rejection_feedback` (`MAX_REPLAN_CYCLES`).
- Parallel collisions beyond `MAX_HOTSPOT_COLLISIONS` enforce a temporary single
  owner.
- Every rejection requires valid `rejection_feedback`; retries declare
  `change_rationale` (`workflows/README.md`, Handoff rules).

## Roster and parallelism
- Owner: `A4`, coordinated with `A1`.
- Required actors: `A4` (plan from `W4`), then one or more `A5`/`A7`, and `A8`.
- `proposer_engineer` overlay applies to `A5`/`A7` when a dependency proposal is
  raised.
- Parallelism: allowed only after `foundation` stories and only with disjoint
  story ownership. Multiple `A5`/`A7` instances are expected.
- Consolidation: `A4` closes integration; `A8` closes the code-review gate; `A1`
  records the state transition.

## Limits
`MAX_REVIEW_CYCLES`, `MAX_REPLAN_CYCLES`, `MAX_HOTSPOT_COLLISIONS`,
`MAX_SCOPE_EXPANSIONS`, `MAX_ACK_REJECTIONS` (values in `core/limits.md`).

## Migrated from v3
- Preset `prd-implement-ready-standard` (execution and transition part) -> `W5.1`,
  `W5.4`.
- Route-matrix rows "implement PRD + READY" and
  "ui-ready-for-visual-implementation + implementation requested" -> `W5.1`
  after `W4`.
- Fix execution of preset `prd-qa-fix` -> `W5.1` re-entry from `W6`.
- Local planner per implementer slice when parallel or handed off -> `W5.1`.
- Automatic `READY -> QA` on completion, or explicit non-transition reason ->
  `W5.4`.
- Spawn policy "Implementation" -> Roster and parallelism (code-review gate moves
  from `A4` to `A8`).
