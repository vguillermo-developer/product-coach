---
id: W8
name: Increment
kind: workflow
status: ready
owner_prd: PRD-product-coach-increment-01
owner: A1
participants: [A1, A2, A3, A4, A5, A7, A8, A6, proposer_engineer, qa_security]
entry_criteria:
- Valid project configuration (tools/project_config.py entry W8); missing or invalid routes to W0 (W8.1 does not start)
- increment-candidate classified by A1 in W1.3
- Stakeholder request for an increment in conversation with A1
- Or a return to W8.1 (freshness conflict, scope change)
exit_criteria:
- Increment PRD DONE with acceptance_basis=delegated and a closure record
- PID changes applied, and the PID and the increment PRD committed together (code left in the working tree unless the stakeholder authorized its commit)
- Implementation record written and durable decision check passed
- Stakeholder informed and temporary artifacts purged
steps:
- step_id: W8.1
  name: Definition
  actor: [A1]
  skill: [clarify-and-brief]
  required_mode: ask
  write_scope: none
  inputs:
  - valid project configuration (tools/project_config.py entry W8)
  - stakeholder_brief or intake_packet
  - stakeholder conversation
  - A4 size estimate and eligibility result
  outputs:
  - increment definition input (intent, scope, acceptance criteria)
  - stakeholder_path_decision (increment or standard_path)
  - stakeholder asked to commit the PID when it has uncommitted changes
- step_id: W8.1
  name: Definition
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - increment definition input
  - "PID at pid_ref (git show <hash>:<path>)"
  - A3 visual review when visual
  - rejection_feedback when re-entering
  outputs:
  - increment PRD DRAFT with pid_ref, scope, acceptance criteria, and PID changes
- step_id: W8.1
  name: Definition
  actor: [A4]
  skill: [decompose-stories]
  required_mode: plan
  write_scope: none
  inputs:
  - increment PRD DRAFT
  - code ownership of PRDs in W4..W6 and increments in W8.4..W8.5
  outputs:
  - estimated_stories
  - eligibility result (blocking overlap, recommendation triggers)
- step_id: W8.1
  name: Definition
  actor: [A3]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - increment PRD DRAFT
  - visual evidence
  outputs:
  - pre-implementation visual review and visual acceptance criteria
- step_id: W8.2
  name: Simplified readiness
  actor: [A2, A4]
  skill: [refine-prd]
  required_mode: plan
  write_scope: none
  inputs:
  - increment PRD DRAFT
  - eligibility result
  outputs:
  - approve or rejection_feedback from each of A2 and A4
- step_id: W8.2
  name: Simplified readiness
  actor: [A4]
  overlays: [proposer_engineer, qa_security]
  skill: [evaluate-dependency]
  required_mode: plan
  write_scope: none
  condition: a third-party code dependency is introduced or updated
  inputs:
  - increment PRD DRAFT
  - candidate dependency
  outputs:
  - dependency evaluation block
  - vote.v1 record (dependency committee)
- step_id: W8.2
  name: Simplified readiness
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - approved increment PRD
  - dependency evaluation block when applicable
  outputs:
  - stakeholder_decision go_ahead (implementation go-ahead and closure authorization)
- step_id: W8.2
  name: Simplified readiness
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - A2 and A4 approvals
  - stakeholder OK
  outputs:
  - simplified readiness record
  - "PRD DRAFT -> READY"
- step_id: W8.3
  name: Freshness check
  actor: [A2]
  skill: [check-pid-freshness]
  required_mode: agent
  write_scope: docs
  inputs:
  - increment PRD READY
  - PID git history
  outputs:
  - freshness check record (fresh, rebased, or conflict)
  - pid_ref and pid_ref_history updated when rebased
- step_id: W8.4
  name: Implementation
  actor: [A4, A2]
  skill: [decompose-stories]
  required_mode: plan
  write_scope: none
  inputs:
  - increment PRD READY with a passed freshness check
  outputs:
  - joint product slices and PO-owned acceptance in the stories plan
- step_id: W8.4
  name: Implementation
  actor: [A4]
  skill: [decompose-stories]
  required_mode: agent
  write_scope: tmp
  inputs:
  - stories plan
  outputs:
  - "story.v1 files under .productcoach/tmp/<work-id>/stories/"
- step_id: W8.4
  name: Implementation
  actor: [A5, A6]
  skill: [implement-story]
  required_mode: agent
  write_scope: code
  inputs:
  - story.v1
  - increment PRD
  - rejection_feedback on retry
  outputs:
  - implemented stories within their boundaries
- step_id: W8.4
  name: Implementation
  actor: [A8]
  skill: [review-code]
  required_mode: plan
  write_scope: none
  independence: required
  inputs:
  - implemented stories and diff
  outputs:
  - review verdicts
- step_id: W8.4
  name: Implementation
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - review-approved change
  - derived durable pending/debt summary
  outputs:
  - "PRD READY -> QA"
- step_id: W8.5
  name: Validation
  actor: [A3]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - implemented UI evidence
  - visual acceptance criteria
  outputs:
  - post-implementation review verdict
- step_id: W8.5
  name: Validation
  actor: [A7]
  skill: [validate-technical]
  required_mode: agent
  write_scope: tmp
  independence: required
  inputs:
  - increment PRD acceptance criteria
  - story.v1 acceptance criteria
  - A3 post-implementation verdict when visual
  outputs:
  - one validation report covering every acceptance criterion, functional ones included
- step_id: W8.6
  name: Closure
  actor: [A2]
  skill: [check-pid-freshness, maintain-pid, document-change]
  required_mode: agent
  write_scope: docs
  inputs:
  - validation report
  - stakeholder OK from W8.2
  - increment PRD QA
  - PID
  - A4 completion report
  outputs:
  - closure freshness check record
  - PID changes applied with final IDs and a closure record (apply-prd-changes)
  - Implementation record in the increment PRD
  - "PRD QA -> DONE (acceptance_basis=delegated)"
  - one commit with only the PID and the increment PRD
- step_id: W8.6
  name: Closure
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - closure record
  - validation report
  - durable decision checklist
  - uncommitted code changes in the main working tree
  outputs:
  - stakeholder informed (code left uncommitted in the working tree for review)
  - uncommitted code changes reported and their commit offered
  - stakeholder_decision commit_authorization when granted
- step_id: W8.6
  name: Closure
  actor: [A4]
  skill: []
  required_mode: agent
  write_scope: integration
  condition: stakeholder_decision commit_authorization recorded
  inputs:
  - stakeholder_decision commit_authorization (authorized changes)
  outputs:
  - commit with exactly the authorized code changes
- step_id: W8.6
  name: Closure
  actor: [A1]
  skill: []
  required_mode: agent
  write_scope: tmp
  inputs:
  - durable decision check passed
  - work item tmp paths
  outputs:
  - temporary artifacts purged (progress file and stories included)
gate: Freshness check fresh or rebased before W8.4 and at W8.6; A8 code review and A7 validation of every acceptance criterion pass
on_accept: PID changes applied and committed with the PRD, PRD DONE (acceptance_basis=delegated), stakeholder informed, tmp purged (terminal); or the stakeholder moves the increment to the standard path (W2, increment PRD used as the brief)
on_reject: Freshness conflict before implementation returns to W8.1 (READY -> DRAFT); freshness conflict at closure returns to W8.1 (QA -> DRAFT, code kept); validation fixes return to W8.4 (QA -> READY); any scope change returns to W8.1; the third non-critical expansion opens a new PRD or increment via W1
limits: [MAX_SMALL_CHANGE_STORIES, MAX_SCOPE_EXPANSIONS, MAX_REVIEW_CYCLES, MAX_QA_FIX_CYCLES, MAX_ACK_REJECTIONS, MAX_QUESTION_ROUNDS]
accept_targets: [terminal, W0, W2]
reject_targets: [W8, W1]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, attribution_reclassified, stakeholder_decision, correction, freshness_check, pid_sync, closure]
migrated_from:
- references/orchestration-playbook.md#route-matrix (small-path row, removed and replaced by W8)
---

# W8 Increment

## Purpose
Give the stakeholder a fast, low-overhead path for small functional increments
and adjustments. An increment PRD (`core/document-model.md`) is written before
implementation, pinned to a PID commit through `pid_ref`, and contains the PID
changes it introduces. The PID is not edited beforehand: the PID changes are
applied at closure (`W8.6`), after a second freshness check. Old increments can be
implemented later without silent conflicts with a PID that has changed since.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W8.1` | Definition | `A1` with stakeholder | `skills/clarify-and-brief` | `ask` | - | Increment definition input (intent, scope, acceptance criteria); `stakeholder_path_decision`; stakeholder asked to commit the PID first when it has uncommitted changes |
| `W8.1` | Definition | `A2` | `skills/write-prd` | `agent` | `docs` | Increment PRD `DRAFT` with `pid_ref`, scope, acceptance criteria (visual ones included), and `PID changes` |
| `W8.1` | Definition | `A4` | `skills/decompose-stories` | `plan` | - | Size estimate (`estimated_stories`) and eligibility result |
| `W8.1` | Definition | `A3` (visual slices) | `skills/review-ui-ux` | `plan` | - | Pre-implementation visual review and visual acceptance criteria |
| `W8.2` | Simplified readiness | `A2` + `A4` | `skills/refine-prd` | `plan` | - | Approval of the increment PRD (no weighted vote), or `rejection_feedback` |
| `W8.2` | Simplified readiness | `A4` with `proposer_engineer` and `qa_security` (when a dependency changes) | `skills/evaluate-dependency` | `plan` | - | Dependency evaluation block and `vote.v1` record, before the stakeholder OK |
| `W8.2` | Simplified readiness | `A1` with stakeholder | - | `ask` | - | Stakeholder OK: implementation go-ahead and closure authorization |
| `W8.2` | Simplified readiness | `A2` | `skills/write-prd` | `agent` | `docs` | Simplified readiness record; PRD `DRAFT -> READY` |
| `W8.3` | Freshness check | `A2` | `skills/check-pid-freshness` | `agent` | `docs` | Freshness check record: `fresh`, `rebased` (`pid_ref` updated), or `conflict` |
| `W8.4` | Implementation | `A4`, `A2` | `skills/decompose-stories` | `plan` | - | Joint product slices and PO-owned acceptance in the TL-led stories plan (usually 1 to `MAX_SMALL_CHANGE_STORIES` stories, no parallel groups) |
| `W8.4` | Implementation | `A4` | `skills/decompose-stories` | `agent` | `tmp` | `story.v1` files under `.productcoach/tmp/<work-id>/stories/` |
| `W8.4` | Implementation | `A5` / `A6` | `skills/implement-story` | `agent` | `code` | Implemented stories within their boundaries |
| `W8.4` | Implementation | `A8` (independent) | `skills/review-code` | `plan` | - | Review verdicts; review-approved change |
| `W8.4` | Implementation | `A2` | `skills/write-prd` | `agent` | `docs` | PRD `READY -> QA` |
| `W8.5` | Validation | `A3` (visual slices) | `skills/review-ui-ux` | `plan` | - | Post-implementation review verdict, part of the `A7` report |
| `W8.5` | Validation | `A7` (independent) | `skills/validate-technical` | `agent` | `tmp` | One validation report covering every acceptance criterion of the increment PRD, functional ones included |
| `W8.6` | Closure | `A2` | `skills/check-pid-freshness`, `skills/maintain-pid`, `skills/document-change` | `agent` | `docs` | Closure freshness check; PID changes applied (final IDs, closure record); `Implementation record`; PRD `QA -> DONE`; one commit with only the PID and the increment PRD |
| `W8.6` | Closure | `A1` with stakeholder | - | `ask` | - | Stakeholder informed; uncommitted code changes reported and their commit offered; `stakeholder_decision: commit_authorization` when granted |
| `W8.6` | Closure | `A4` (only with a recorded authorization) | - | `agent` | `integration` | Commit with exactly the authorized code changes |
| `W8.6` | Closure | `A1` | - | `agent` | `tmp` | Durable decision check passed; temporary artifacts purged (`core/operational-artifacts.md`) |

Sequencing:
- Entry check: `W8.1` starts only with a valid project configuration. `A1` runs
  `tools/project_config.py entry W8`; when the configuration is missing or
  invalid, `W8.1` does not start and `A1` routes to Project Kick-off (`W0`)
  (`create` mode when missing, `edit` mode citing the `validate` errors when
  invalid), then resumes `W8.1`.
- `W8.1` iterates: `A1` collects intent and acceptance criteria, `A2` writes the
  increment PRD, `A4` estimates size and checks eligibility, and `A3` reviews
  visual slices. `A1` records the path decision before the PRD leaves `W8.1`.
- Before `A2` records `pid_ref`, the PID has no uncommitted changes. Otherwise
  `A2` warns and `A1` asks the stakeholder to commit first.
- The stakeholder OK in `W8.2` satisfies the interactive invariant before
  implementation (`core/invariants.md`, Implementation confirmation) and
  authorizes closure when the `A8` and `A7` gates pass. It is a product decision,
  not an execution permission.
- Implementation (`W8.4`) starts only after the freshness check (`W8.3`) returns
  `fresh` or `rebased`.
- A4/A2 co-define slices/criteria using `core/delivery.md`; A4 persists the joint
  plan. A8 reuses its producer-separated review context and common memory.
  Completion includes the derived pending/debt summary, not automatic new
  increments. W8 scope changes still return to W8.1/DRAFT; the bounded standard
  amendment exception does not apply here.
- Handoff contract, rejection feedback, and anti-loop limits apply as in the
  standard workflows (`workflows/README.md`, `core/limits.md`).

## Gate
- Freshness check `fresh` or `rebased` before implementation (`W8.3`) and at
  closure (`W8.6`).
- Approval gates: `A8` code review and `A7` validation of every acceptance
  criterion. There is no functional validation by `A2` and no stakeholder
  acceptance step.
- Visual slices: the `A3` post-implementation verdict is part of the `A7`
  report; a blocking `A3` finding fails validation. UX review is not a separate
  approval gate.

## On accept
- PID changes applied and committed together with the increment PRD; PRD `DONE`
  with `acceptance_basis=delegated`; stakeholder informed; temporary artifacts
  purged. Terminal outcome for the work item.
- When the stakeholder chooses the standard path (`stakeholder_path_decision=standard_path`),
  the increment PRD is handed to `W2` and used as the brief.

## On reject
- Internal rejections follow the standard loops and require valid
  `rejection_feedback` (`workflows/README.md`, Rejection feedback): `A8` ->
  implementer (`MAX_REVIEW_CYCLES`); `W8.5` -> `W8.4` with PRD `QA -> READY`
  (`MAX_QA_FIX_CYCLES`).
- `A2` or `A4` rejection in `W8.2`: back to `W8.1` with `rejection_feedback`.
- Freshness conflict: back to `W8.1` (see Conflict handling).
- Scope change at any step: back to `W8.1` (see Limits).
- Out-of-scope findings or the third non-critical scope expansion: a new PRD or
  increment through `W1`, chosen by the stakeholder.

## Path selection and eligibility
- Blocking: the change overlaps code owned by a PRD currently in `W4`, `W5`, or
  `W6`, or by another increment in `W8.4` or `W8.5`. The change waits, or it is
  added to that PRD (Refine/Fix).
- Recommendation triggers: estimated stories above `MAX_SMALL_CHANGE_STORIES`
  (advisory), a need for parallel execution, or a change to a shared contract
  (public API, data model, permissions, external integrations). `A1` recommends
  the standard path and never forces it. The stakeholder decides, and the
  decision is recorded (`stakeholder_path_decision`: `increment` or
  `standard_path`).
- There is no mandatory move to `W2`.
- An increment never amends another PRD. If an open PRD already covers the
  change, that PRD is modified directly (Refine/Fix); `A1` advises this.
- Third-party code dependencies are allowed. A new or updated dependency runs
  `skills/evaluate-dependency` in `W8.2`, before the stakeholder OK.
- Choosing the Increment path never disables an invariant of
  `core/invariants.md` (input normalization, visual slice review, E2E opt-in,
  implementation confirmation, dependency evaluation).
- Deterministic rules: `tools/workflow_rules.py`
  (`increment_path_recommendation`, `freshness_outcome`, `scope_change`).

## Freshness check
`skills/check-pid-freshness` (tool: `tools/pid_freshness.py`), run by `A2` before
implementation (`W8.3`) and at closure (`W8.6`). The skill is shared with the
standard path.
- Mechanical check: each `MODIFY`/`REMOVE` with an ID still finds its quoted
  `before` literally in the current PID; each `ADD` target does not exist yet.
- Semantic check: `A2` confirms that no `after` contradicts PID changes made
  after `pid_ref`, and records the rationale.
- Results: `fresh` (no PID commit since `pid_ref`); `rebased` (PID changed and
  every operation passes both checks: `pid_ref` is updated and the previous ref is
  added to `pid_ref_history`); `conflict` (any operation fails a check).
- Every run is written to the PRD freshness check record: date, `pid_ref`,
  current PID commit, result, and failing operations.

## Conflict handling
- Before implementation (`W8.3`): PRD `READY -> DRAFT`, back to `W8.1`. Nothing
  is implemented and nothing is applied to the PID.
- At closure (`W8.6`), after implementation:
  - the implemented code is kept in the working tree;
  - PRD `QA -> DRAFT`, back to `W8.1` to revise the PID changes with the
    stakeholder, followed by `W8.2` with a new stakeholder OK;
  - when the revision changes behavior or acceptance criteria, only the delta is
    implemented, and `A8` and `A7` rerun only on the changed code and criteria;
  - the PID is not touched and the PRD is not `DONE` until the conflict is
    resolved.

## Closure
- Atomic and resumable: `A2` records the PID commit used by the closure freshness
  check. Before the closure commit, if the last PID commit changed, the check runs
  again.
- The closure record lists every PID operation with its status (`pending` /
  `applied`) and its final ID. On resume after an interruption, an operation whose
  `after` is already in the PID is marked `applied` and is not applied twice
  (`python3 tools/pid_freshness.py status <prd>`).
- Provisional IDs (`FR-NEW-1`) get the next free final IDs when applied.
- The closure commit contains only the PID and the increment PRD. Code stays
  uncommitted in the working tree; `A1` reports the uncommitted code changes and
  offers to commit them. Only a recorded `stakeholder_decision:
  commit_authorization` lets `A4` commit, and only the authorized changes.
- Before the purge, `A2` writes the `Implementation record` (from the `A4`
  completion report) and `A1` runs the durable decision check
  (`core/operational-artifacts.md`); cleanup waits until it passes.
- Closure without a final acceptance step: the stakeholder OK in `W8.2`
  authorizes closure when the `A8` and `A7` gates pass. `DONE` stays immutable; if
  the stakeholder later rejects the result, a new increment (or PRD) is opened
  with `corrects: <work_id>` and the `correction_class` confirmed by the
  stakeholder (`core/document-model.md`, Corrections of closed work).
- Increments close with `acceptance_basis=delegated`; telemetry never mixes them
  with explicit stakeholder acceptance from `W7` without this label.

## Roster and parallelism
- Owner: `A1`; `A2` owns the increment PRD, the freshness checks, and closure;
  `A4` coordinates delivery in `W8.4`.
- Required actors: `A1`, `A2`, `A4`, one `A5` or `A6`, `A8`, `A7`; `A3` for
  visual slices; `proposer_engineer` and `qa_security` when a dependency changes.
- Parallelism: none expected; a need for parallel execution triggers the `A1`
  recommendation.
- Development-team questions escalate `A5`/`A6` -> `A4` -> `A2` -> `A1`.

## Limits
`MAX_SMALL_CHANGE_STORIES`, `MAX_SCOPE_EXPANSIONS`, `MAX_REVIEW_CYCLES`,
`MAX_QA_FIX_CYCLES`, `MAX_ACK_REJECTIONS`, `MAX_QUESTION_ROUNDS`
(values in `core/limits.md`).
- `MAX_SMALL_CHANGE_STORIES` (Increment size) is advisory: exceeding it triggers
  the `A1` recommendation, never an escalation.
- Any scope change returns to `W8.1` (PRD `READY -> DRAFT` or `QA -> DRAFT`), and
  `W8.2` runs again with a new stakeholder OK. The third non-critical expansion
  (`MAX_SCOPE_EXPANSIONS`) goes to a new PRD or increment, chosen by the
  stakeholder.

## Migrated from
- v3: no equivalent. The v3 pre-documented small-path row (route matrix,
  implementation preset, and its selection policy) is removed; the removed v3
  sources are listed in `docs/product/v4/migration/v3-to-v4-traceability.md`
  (`AC-WF-006`: no workflow file names them).
- `PRD-product-coach-increment-01` replaces the Small Change workflow
  (`workflows/W8-small-change.md`), which documented after delivery: the
  `change_brief` is replaced by the increment PRD; `prd_amendment`, increment
  PRDs created directly in `DONE`, `documentation_status`, mandatory promotion to
  `W2`, and functional validation by `A2` in `W8` are removed.
