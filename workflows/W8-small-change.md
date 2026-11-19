---
id: W8
name: Small Change
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A1
participants: [A1, A4, A3, A5, A7, A8, A6, A2]
entry_criteria:
- small-change-candidate classified by A1 in W1.3
- Stakeholder request for a small change in conversation with A1
exit_criteria:
- Change implemented, review-approved, validated, and accepted by the stakeholder
- Documentation completed in a PRD and/or the PID (documentation_status=done)
- Temporary artifacts purged
steps:
- step_id: W8.1
  actor: [A1]
  skill: [clarify-and-brief]
  required_mode: ask
  write_scope: none
  inputs:
  - intake_packet
  - stakeholder conversation
  outputs:
  - change_brief.v1
  - stakeholder_path_decision
  - stakeholder_decision go_ahead
- step_id: W8.1
  actor: [A4]
  skill: [decompose-stories]
  required_mode: plan
  write_scope: none
  inputs:
  - change_brief
  - code ownership of PRDs in W4..W6
  outputs:
  - technical eligibility result
  - estimated_stories
- step_id: W8.1
  actor: [A3]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - change_brief
  - visual evidence
  outputs:
  - visual review before implementation
- step_id: W8.2
  actor: [A4]
  skill: [decompose-stories]
  required_mode: plan
  write_scope: none
  inputs:
  - accepted change_brief
  outputs:
  - stories plan
- step_id: W8.2
  actor: [A4]
  skill: [decompose-stories]
  required_mode: agent
  write_scope: tmp
  inputs:
  - stories plan
  outputs:
  - "story.v1 files under .productcoach/tmp/<work-id>/stories/"
- step_id: W8.2
  actor: [A5, A7]
  skill: [implement-story]
  required_mode: agent
  write_scope: code
  inputs:
  - story.v1
  - change_brief
  - rejection_feedback on retry
  outputs:
  - implemented stories within their boundaries
- step_id: W8.2
  actor: [A8]
  skill: [review-code]
  required_mode: plan
  write_scope: none
  inputs:
  - implemented stories and diff
  outputs:
  - review verdicts
- step_id: W8.3
  actor: [A6]
  skill: [validate-technical]
  required_mode: agent
  write_scope: tmp
  inputs:
  - change_brief
  - story.v1 acceptance criteria
  outputs:
  - technical validation results
- step_id: W8.3
  actor: [A2]
  skill: [validate-functional]
  required_mode: plan
  write_scope: none
  inputs:
  - change_brief acceptance criteria
  - implemented behavior evidence
  outputs:
  - functional validation verdict
- step_id: W8.3
  actor: [A3]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - implemented UI evidence
  outputs:
  - post-implementation review verdict
- step_id: W8.4
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - validation report
  - change_brief
  outputs:
  - stakeholder_decision accept or classified feedback
- step_id: W8.5
  actor: [A2]
  skill: [document-change, maintain-pid]
  required_mode: agent
  write_scope: docs
  inputs:
  - change_brief
  - validation report
  - stakeholder acceptance
  - PRD states
  outputs:
  - PRD amendment or increment PRD
  - PID update when the specification changes
  - documentation_status=done
- step_id: W8.5
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - documentation refs
  outputs:
  - documentation presented to the stakeholder
- step_id: W8.5
  actor: [A1]
  skill: []
  required_mode: agent
  write_scope: tmp
  inputs:
  - work item tmp paths
  outputs:
  - temporary artifacts purged
gate: Mandatory eligibility holds at every step; delivery gates pass; documentation_status=done
on_accept: Change closed with documentation_status=done (terminal)
on_reject: Promotion to W2 when a mandatory criterion fails or on a second scope expansion; size above MAX_SMALL_CHANGE_STORIES leads to a recommendation and a stakeholder decision
limits: [MAX_SMALL_CHANGE_STORIES, MAX_SCOPE_EXPANSIONS, MAX_REVIEW_CYCLES, MAX_QA_FIX_CYCLES, MAX_ACK_REJECTIONS, MAX_QUESTION_ROUNDS]
accept_targets: [terminal]
reject_targets: [W8, W2]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, attribution_reclassified, stakeholder_decision, documentation]
migrated_from:
- references/orchestration-playbook.md#route-matrix (small-change row, removed and replaced by W8)
---

# W8 Small Change

## Purpose
Let the stakeholder request a small change in conversation with Product Coach,
without going through the definition path (`W1..W3`) first. Delivery quality
gates are kept. Documentation moves to after delivery, but it is mandatory: a
small change is not closed until it is documented.

## Eligibility (all required)
- One well-bounded intent with acceptance criteria agreed with the stakeholder.
- No change to shared contracts (public API, data model, permissions, external
  integrations).
- No new or updated third-party dependency, because that would open dependency
  evaluation.
- No contradiction with the PID scope exclusions or principles.
- No overlap with code owned by a PRD currently in `W4`..`W6`.

Advisory size limit (not a hard criterion):
- Expected size is at most `MAX_SMALL_CHANGE_STORIES` technical stories, with no
  parallel execution needed.
- If the estimate or the actual work exceeds the limit, `A1` recommends creating a
  PRD and a PID update through the standard path. The stakeholder decides, and
  the decision is respected and recorded (`stakeholder_path_decision`).
- Recorded in the `change_brief` (`core/schemas/change_brief.v1.yaml`):
  `estimated_stories`, `size_recommendation` (`none` | `standard_path`), and
  `stakeholder_path_decision` (`small_change` | `standard_path`). Choosing
  `small_change` above the limit is a recorded size override; choosing
  `standard_path` promotes the change to `W2` with the `change_brief` as the brief.

Classification:
- `A1` proposes the small-change path.
- `A4` confirms technical eligibility.
- The stakeholder confirms the path. The stakeholder may always choose the
  standard path instead.

## Steps

| Step | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|
| `W8.1` | `A1` with stakeholder | `skills/clarify-and-brief` | `ask` | - | `change_brief` with intent, acceptance criteria, and eligibility result (`.productcoach/tmp/<work-id>/change-brief.md`); `stakeholder_path_decision`; stakeholder go-ahead |
| `W8.1` | `A4` | `skills/decompose-stories` | `plan` | - | Technical eligibility check and estimated story count |
| `W8.1` | `A3` (visual slices) | `skills/review-ui-ux` | `plan` | - | Visual review of the change before implementation |
| `W8.2` | `A4` | `skills/decompose-stories` | `plan` | - | Stories plan (usually 1 to `MAX_SMALL_CHANGE_STORIES` stories, no parallel groups) |
| `W8.2` | `A4` | `skills/decompose-stories` | `agent` | `tmp` | `story.v1` files under `.productcoach/tmp/<work-id>/stories/` |
| `W8.2` | `A5` / `A7` | `skills/implement-story` | `agent` | `code` | Implemented stories within their boundaries |
| `W8.2` | `A8` | `skills/review-code` | `plan` | - | Review verdicts; implemented, review-approved change |
| `W8.3` | `A6` | `skills/validate-technical` | `agent` | `tmp` | Technical validation against the `change_brief` |
| `W8.3` | `A2` | `skills/validate-functional` | `plan` | - | Functional validation against the `change_brief` |
| `W8.3` | `A3` (visual slices) | `skills/review-ui-ux` | `plan` | - | Post-implementation review verdict |
| `W8.4` | `A1` with stakeholder | - | `ask` | - | Stakeholder acceptance or feedback |
| `W8.5` | `A2` | `skills/document-change` (+`skills/maintain-pid` when the PID changes) | `agent` | `docs` | PRD and/or PID updated; `documentation_status=done` |
| `W8.5` | `A1` | - | `ask` | - | Documentation presented to the stakeholder |
| `W8.5` | `A1` | - | `agent` | `tmp` | Temporary artifacts purged (`core/operational-artifacts.md`) |

Sequencing:
- The `change_brief` is temporary. It is folded into the documentation in `W8.5`.
- The stakeholder go-ahead in `W8.1` satisfies the interactive invariant before
  implementation (`core/invariants.md`, Implementation confirmation). It is a
  product decision, not an execution permission.
- Handoff contract, rejection feedback, and anti-loop limits apply as in the
  standard workflows (`workflows/README.md`, `core/limits.md`).

## Gate
- Every mandatory eligibility criterion holds at every step.
- Delivery gates: `A8` code review, `A6` technical validation, `A2` functional
  validation, and `A3` review for visual slices.
- `documentation_status=done` before the change is closed.

## On accept
- Change closed with `documentation_status=done`; temporary artifacts purged.

## On reject
- Internal rejections follow the standard loops and require valid
  `rejection_feedback` (`workflows/README.md`, Rejection feedback): `A8` ->
  implementer (`MAX_REVIEW_CYCLES`), `W8.3` -> `W8.2` (`MAX_QA_FIX_CYCLES`).
- Stakeholder feedback in `W8.4` is classified by `A1` as in `W7`; any scope
  expansion counts toward the promotion rules below.
- Promotion to the standard path follows the rules below.

### Promotion to the standard path
- If a mandatory eligibility criterion stops being met at any step, `A1` or `A4`
  promotes the change to `W2`, using the `change_brief` as the brief. `A1` informs
  the stakeholder.
- Exceeding the advisory size limit does not force promotion: `A1` recommends it
  and the stakeholder decides.
- A second scope expansion of the same small change forces promotion.
- Work already implemented is kept and referenced in the resulting PRD.

### Documentation target rules (`W8.5`)
1. **Existing PRD:** if a PRD that is not `DONE` clearly covers the change in its
   scope, `A2` appends the change as a delivered amendment (`delivered_via: W8`).
   This does not change the PRD state and adds no pending work.
2. **Increment PRD:** otherwise, `A2` creates a new increment PRD for this change
   (`PRD-<area>-increment-<seq>`). It is created directly in `DONE` with
   `origin: W8` and references the validation evidence.
3. **PID:** if the change alters the current specification (requirements, use
   cases, behavior), `A2` updates the PID as well. Both a PRD and the PID may be
   updated.
- `DONE` PRDs stay immutable. A small change is never appended to a `DONE` PRD.
- A small change cannot be closed without completed documentation
  (`documentation_status=done`).
- `documentation_target` in the `change_brief` records the result:
  `prd_amendment` (rule 1) or `increment_prd` (rule 2), plus `pid` (rule 3) when
  the specification changes; each target emits a `documentation` telemetry event.

## Roster and parallelism
- Owner: `A1`; `A4` coordinates delivery in `W8.2`.
- Required actors: `A1`, `A4`, one `A5` or `A7`, `A8`, `A6`, `A2`; `A3` for
  visual slices.
- Parallelism: none expected; a need for parallel execution exceeds the advisory
  size profile and triggers the `A1` recommendation.
- Development-team questions escalate `A5`/`A7` -> `A4` -> `A2` -> `A1`.

## Limits
`MAX_SMALL_CHANGE_STORIES`, `MAX_SCOPE_EXPANSIONS`, `MAX_REVIEW_CYCLES`,
`MAX_QA_FIX_CYCLES`, `MAX_ACK_REJECTIONS`, `MAX_QUESTION_ROUNDS`
(values in `core/limits.md`).

## Migrated from v3
- No v3 equivalent. The v3 pre-documented small-change path (route-matrix row,
  implementation preset, and its selection policy) is removed and replaced by
  this workflow, which documents after delivery. The removed v3 sources are
  listed in `docs/product/v4/migration/v3-to-v4-traceability.md`
  (`AC-WF-006`: no workflow file names them).
