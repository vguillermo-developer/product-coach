---
id: W4
name: Technical Design & Planning
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A4
participants: [A4, proposer_engineer, qa_security, A3, A7, A2, A1]
entry_criteria:
- PRD READY handed from W3
- Effective engineering standards (optional)
- Or a replan request from W5 with rejection_feedback
- Or an explicitly proposed bounded blocking standard delta from W5 or W6, kept unimplemented pending authorization
exit_criteria:
- Architecture recorded with standards_effective
- Dependency evaluation closed when a third-party code dependency may be introduced or updated
- Visual pre-implementation review passed for every visual_slice
- story.v1 files under .productcoach/tmp/<work-id>/stories/ with jointly defined slices and PO-owned acceptance verifiable by A6
- Execution plan with parallel groups, foundation stories first, and shared non-git resources declared
- Freshness check fresh or rebased right before the go-ahead
- Stakeholder go-ahead recorded, or a per-PRD pre-authorization present
steps:
- step_id: W4.1
  name: Architecture design
  actor: [A4]
  skill: [design-architecture]
  required_mode: plan
  write_scope: none
  inputs:
  - PRD in READY
  - PID
  - standards_effective sources
  - rejection_feedback from W5 on replan
  outputs:
  - architecture with technical decisions
  - standards_effective
  - dependency evaluation trigger
- step_id: W4.2
  name: Dependency evaluation
  actor: [A4]
  overlays: [proposer_engineer, qa_security]
  skill: [evaluate-dependency]
  required_mode: plan
  write_scope: none
  condition: a third-party code dependency may be introduced or updated
  inputs:
  - architecture
  - candidate dependency
  outputs:
  - dependency evaluation block
  - vote.v1 record (dependency committee)
- step_id: W4.3
  name: UI/UX pre-review
  actor: [A3, A7]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - architecture
  - ui_review_pack
  - PRD visual acceptance criteria
  outputs:
  - pre-implementation review verdict
- step_id: W4.4
  name: Story plan
  actor: [A4, A2]
  skill: [decompose-stories]
  required_mode: plan
  write_scope: none
  inputs:
  - architecture
  - standards_effective
  - dependency block
  - pre-implementation verdict
  outputs:
  - jointly defined product slices and PO-owned acceptance criteria
  - global plan with stories and parallel groups
  - requirement-to-story traceability
- step_id: W4.5
  name: Story files
  actor: [A4]
  skill: [decompose-stories]
  required_mode: agent
  write_scope: tmp
  inputs:
  - global plan
  outputs:
  - "story.v1 files under .productcoach/tmp/<work-id>/stories/"
  - persisted execution plan
- step_id: W4.6
  name: Freshness and go-ahead
  actor: [A2]
  skill: [check-pid-freshness]
  required_mode: agent
  write_scope: docs
  inputs:
  - PRD READY with pid_ref and PID changes
  - PID git history
  outputs:
  - freshness check record (fresh, rebased, or conflict)
  - pid_ref and pid_ref_history updated when rebased
  - "on conflict: PRD READY -> TO REFINE and rejection_feedback for W2"
- step_id: W4.6
  name: Freshness and go-ahead
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - architecture summary
  - plan summary
  - freshness check result fresh or rebased
  - PRD pre-authorization field
  outputs:
  - stakeholder_decision go_ahead or confirmed pre-authorization
  - handoff to W5
- step_id: W4.6
  name: Freshness and go-ahead
  actor: [A2]
  skill: [refine-prd]
  required_mode: agent
  write_scope: docs
  condition: bounded blocking amendment validated by A2 and A4 and exact stakeholder authorization recorded
  inputs:
  - exact authorized delta and affected plan
  outputs:
  - authorized PRD delta applied without editing the PID
  - affected approvals invalidated and original story kept blocked
gate: Stories have verifiable acceptance criteria, the plan declares parallelism and shared resources, standards_effective is recorded, the freshness check is fresh or rebased, and the stakeholder go-ahead is collected
on_accept: W5 after the stakeholder go-ahead collected by A1
on_reject: W2 with rejection_feedback (not implementable, or freshness conflict); PRD READY -> TO REFINE; nothing is implemented
limits: [MAX_REPLAN_CYCLES, MAX_ACK_REJECTIONS, MAX_DECISION_REVERSALS, MAX_EVIDENCE_ROUNDS]
accept_targets: [W5]
reject_targets: [W2]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, stakeholder_decision, freshness_check]
migrated_from:
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (Implementation; UI/UX review; Dependency / build-vs-buy evaluation)
- references/prompt-presets.md#prd-implement-ready-standard
- references/prompt-presets.md#ui-ux-review
- references/policies/delivery-governance.md#planner
- references/policies/delivery-governance.md#implementation-handoff
- SKILL.md#orchestration-workflow (steps 10, 15)
- SKILL.md#execution-mode (step 6)
---

# W4 Technical Design & Planning

## Purpose
`A4` assesses the `READY` PRD, proposes the architecture, applies the effective
engineering standards, runs dependency evaluation when needed, and splits the PRD
into temporary technical stories with an execution plan. `W4` produces no code.
It ends with a freshness check of the PRD `pid_ref` by `A2` and the stakeholder
go-ahead for implementation, collected by `A1`.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W4.1` | Architecture design | `A4` | `skills/design-architecture` | `plan` | - | Architecture, `standards_effective` (each standard with source `default` or `project`), technical decisions when no standards apply |
| `W4.2` | Dependency evaluation | `A4` + `proposer_engineer` + `qa_security` | `skills/evaluate-dependency` | `plan` | - | Dependency evaluation block and committee vote (only when a third-party code dependency may be introduced or updated) |
| `W4.3` | UI/UX pre-review | `A3` (+`A7` fit lens) | `skills/review-ui-ux` | `plan` | - | Pre-implementation review verdict for every `visual_slice` |
| `W4.4` | Story plan | `A4`, `A2` | `skills/decompose-stories` | `plan` | - | Joint product slices and PO-owned acceptance; TL-led global plan, parallel groups, foundation value and requirement-to-story traceability |
| `W4.5` | Story files | `A4` | `skills/decompose-stories` | `agent` | `tmp` | `story.v1` files under `.productcoach/tmp/<work-id>/stories/`, persisted execution plan |
| `W4.6` | Freshness and go-ahead | `A2` | `skills/check-pid-freshness` | `agent` | `docs` | Freshness check record: `fresh`, `rebased` (`pid_ref` updated), or `conflict` (PRD `READY -> TO REFINE`, back to `W2`) |
| `W4.6` | Freshness and go-ahead | `A1` | - | `ask` | - | Architecture and plan summary presented; `stakeholder_decision: go_ahead` recorded, or per-PRD pre-authorization confirmed |
| `W4.6` | Freshness and go-ahead | `A2` | `skills/refine-prd` | `agent` | `docs` | Only for an exact authorized bounded blocking delta: update the PRD, invalidate affected approvals, keep original story blocked; never edit the PID |

Sequencing:
- `W4` starts right after `W3` sets the PRD to `READY`, or later on an explicit
  implementation request (`ready-for-implementation`).
- Architecture goes straight to story decomposition; there is no extra gate.
- In Story plan (`W4.4`), TL leads technical slicing while PO defines acceptance.
  Close both jointly around demonstrable product outcomes; reslice rather than
  fitting product criteria to closed layer-only stories (`core/delivery.md`).
  A4 persists new planning_version=2 stories in W4.5; no committee per story/task.
- `standards_effective` is resolved in `W4.1` (`tools/standards.py effective`,
  `standards/README.md`) and recorded in every run, stored with the persisted
  plan in `W4.5`; stories cite applicable rule IDs in `standards_refs`. With no
  effective standards, `W4` still completes: `A4` records its technical
  decisions, and `A8` reviews against them in `W5` (`STD-REQ-006`).
- `W4.2` closes before any implementation handoff (`core/invariants.md`,
  Dependencies). `W4.3` runs before implementation for every `visual_slice`.
- The global plan by `A4` is mandatory for every implementation; implementation
  is never handed off without it.
- Freshness and go-ahead (`W4.6`): `A2` runs `skills/check-pid-freshness` on the
  PRD right before the go-ahead (`RED-005`). `fresh` or `rebased` (with the
  semantic check recorded) lets `A1` ask for the go-ahead; `conflict` stops
  `W4` before any implementation.
- The go-ahead uses native plan-approval UI when available, or an explicit
  question. It is a product decision, not an execution permission.
- A bounded blocking amendment from W5/W6 reuses W4.4..W4.6 for the affected delta,
  not W2/W3 for the whole PRD. Only after PO/TL validation and exact stakeholder
  authorization does A2 apply the PRD delta in docs scope; verify the final joint
  plan/freshness before handoff to W5. The original story waits on its explicitly
  assigned unblocking story. Substantial/unresolved changes use ordinary refinement.
- Parallel stories run in git worktrees on temporary branches (`W5`); the plan
  declares, per parallel group, the shared non-git resources (databases, ports,
  external services), and stories that share one are planned sequentially.
  Worktrees live under `.productcoach/worktrees/<work-id>/<story-id>/`
  (gitignored), decided for every project by
  `PRD-product-coach-v4-audit-redirection-01`.

## Gate
- Every story has PO-owned product-oriented acceptance criteria verifiable by
  `A6`, agreed with A4's technical slice and resolved design.
- The plan declares which stories run in parallel (disjoint ownership) and which
  are sequential.
- `standards_effective` is recorded; dependency evaluation and visual pre-review
  are closed when they apply.
- Freshness check `fresh` or `rebased` (`W4.6`).
- Stakeholder go-ahead or recorded per-PRD pre-authorization (`W4.6`).

## On accept
- Stories and plan handed to `W5`.

## On reject
- `A4` rejects the PRD as not implementable: back to `W2` with
  `rejection_feedback`; PRD `READY -> TO REFINE`. Rejections require valid
  `rejection_feedback` (`workflows/README.md`, Rejection feedback).
- Freshness conflict in Freshness and go-ahead (`W4.6`): `A2` sets the PRD
  `READY -> TO REFINE` and returns it to `W2` with `rejection_feedback` (failing
  PID change operations as `failed_criteria`, category `requirement_gap`).
  Nothing is implemented and the go-ahead is not requested.
- The stakeholder declines the go-ahead: the PRD stays `READY` and idle; `A1`
  records the decision. Feedback on the plan re-enters `W4.1` or `W4.4`.
- Replan requests from `W5` re-enter `W4.1` or `W4.4` (`MAX_REPLAN_CYCLES`).

## Roster and parallelism
- Planning: `A4` leads with `A2` co-defining acceptance/product slices; `A5`/`A7`
  join only in `W5`. The shared plan contains both confirmations, not separate acts.
- Freshness check: `A2` (`W4.6`).
- Dependency evaluation: required `proposer_engineer`, `A4`, `qa_security`.
  Evidence gathering may run in parallel; the committee decision is sequential.
  `A4` publishes one dependency evaluation block and one committee vote.
- UI/UX pre-implementation review: `A3` owns the verdict; `A7` may review
  implementation fit in parallel against the same evidence pack. `A4` arbitrates
  only when feasibility blocks approval or `A3`/`A7` disagree materially.

## Limits
`MAX_REPLAN_CYCLES`, `MAX_ACK_REJECTIONS`, `MAX_DECISION_REVERSALS`,
`MAX_EVIDENCE_ROUNDS` (values in `core/limits.md`).

## Migrated from v3
- Preset `prd-implement-ready-standard` (planning part) -> `W4.4`, `W4.5`;
  implementation part -> `W5.1`.
- Preset `ui-ux-review` (pre-review) -> `W4.3`.
- Route-matrix rows:
  - "implement PRD + READY" -> `W4.1` (`ready-for-implementation`), then `W5`.
  - "ui-ready-for-visual-implementation + implementation requested" -> `W4.3`,
    then `W5.1` with `A7`.
- Dependency evaluation step of the v3 kernel -> `W4.2`.
- Explicit confirmation before code implementation -> `W4.6`.
- Global planner -> `W4.4`.
- Spawn policies "Implementation" (planning part), "UI/UX review", and
  "Dependency evaluation" -> Roster and parallelism (dependency evaluation owner
  is `A4` in v4).
