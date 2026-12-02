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
- Every parallel story committed by its implementer on its temporary branch pc/<work-id>/<story-id> only (operational, local, never pushed)
- Parallel stories integrated by A4 into the main working tree as uncommitted changes, worktrees and temporary branches (pc/<work-id>/<story-id>, pc/<work-id>/base) removed
- Final integrated review approved by A8, after integration
- No code committed to the stakeholder's branches without a recorded stakeholder authorization
- PRD READY -> QA recorded
steps:
- step_id: W5.1
  name: Story implementation
  actor: [A4]
  skill: [decompose-stories]
  required_mode: agent
  write_scope: integration
  condition: the plan has a parallel group with more than one story
  inputs:
  - execution plan
  - story.v1 files of the parallel group
  outputs:
  - "temporary local base branch pc/<work-id>/base (HEAD, or a snapshot commit of the uncommitted changes of the main working tree)"
  - "one git worktree per parallel story under .productcoach/worktrees/<work-id>/<story-id>/"
  - "one temporary local branch per parallel story: pc/<work-id>/<story-id>"
- step_id: W5.1
  name: Story implementation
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
  - story implemented within its boundaries (main working tree when sequential, its worktree when parallel)
  - "parallel stories only: finished story committed in its worktree on its temporary branch pc/<work-id>/<story-id> (operational, local, never pushed)"
  - status block
  - handoff to A8
- step_id: W5.2
  name: Story review
  actor: [A8]
  skill: [review-code]
  required_mode: plan
  write_scope: none
  independence: required
  inputs:
  - implemented story and diff
  - story.v1
  - standards_effective
  outputs:
  - per-story review verdict
  - rejection_feedback when rejected
- step_id: W5.3
  name: Integration and review
  actor: [A4]
  skill: [decompose-stories]
  required_mode: agent
  write_scope: integration
  condition: the plan has a parallel group with more than one story
  inputs:
  - approved story branches
  - main working tree
  - rejection_feedback from the owning implementer when an integration conflict was returned
  outputs:
  - every approved parallel story integrated into the main working tree as uncommitted changes
  - rejection_feedback to the owning implementer for integration conflicts that need code edits
  - story worktrees and temporary branches (pc/<work-id>/<story-id>, pc/<work-id>/base) removed
- step_id: W5.3
  name: Integration and review
  actor: [A8]
  skill: [review-code]
  required_mode: plan
  write_scope: none
  independence: required
  inputs:
  - all approved stories
  - integrated diff of the main working tree
  - architecture
  outputs:
  - integrated review verdict
  - rejection_feedback when rejected
- step_id: W5.4
  name: QA transition
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - A8 approvals
  - A4 completion report (technical decisions and rationale, lasting constraints proposed)
  - derived durable pending/debt summary and grouped future increment proposals
  outputs:
  - "PRD READY -> QA or non-transition reason"
  - handoff to W6
gate: All stories approved by A8 in per-story review, parallel stories integrated, plus the final integrated review after integration
on_accept: PRD READY -> QA and handoff to W6
on_reject: in-scope fixes return to implementer; bounded authorized blocking amendments replan the affected delta in W4; substantial or unrelated scope goes to W2 or W1
limits: [MAX_REVIEW_CYCLES, MAX_REPLAN_CYCLES, MAX_HOTSPOT_COLLISIONS, MAX_SCOPE_EXPANSIONS, MAX_ACK_REJECTIONS]
accept_targets: [W6]
reject_targets: [W5, W4, W2, W1]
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
allows. Sequential stories work in the main working tree; parallel stories work in
their own git worktrees, and the Tech Lead (`A4`) integrates them into the main
working tree as uncommitted changes. Code Reviewer (`A8`) reviews every story and
then the integrated change, retaining a review context separate from all producers.
Real parallel families may have persistent review owners sharing one index.
When the code-review
gate passes, the PRD moves `READY -> QA`. No code is committed to the
stakeholder's branches; the only commits are the operational, local commits of
parallel stories on their temporary branches (Git policy).

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W5.1` | Story implementation | `A4` (parallel groups only) | `skills/decompose-stories` | `agent` | `integration` | Temporary base branch (`pc/<work-id>/base`); one worktree (`.productcoach/worktrees/<work-id>/<story-id>/`) and temporary branch (`pc/<work-id>/<story-id>`) per parallel story |
| `W5.1` | Story implementation | `A5`* (non-visual) / `A7`* (visual) | `skills/implement-story` | `agent` | `code` | Story implemented within its `boundaries` (main working tree, or its worktree when parallel, committed there on its temporary branch `pc/<work-id>/<story-id>`), local plan when the story runs in a parallel group, `reconciliation_notes`, per-story status |
| `W5.2` | Story review | `A8` (independent) | `skills/review-code` | `plan` | - | Per-story review verdict (code inconsistencies, compliance with `standards_effective`) |
| `W5.3` | Integration and review | `A4` (parallel groups only) | `skills/decompose-stories` | `agent` | `integration` | Approved parallel stories integrated into the main working tree as uncommitted changes; integration conflicts returned to the owning implementer; worktrees and temporary branches (story branches, `pc/<work-id>/base`) removed |
| `W5.3` | Integration and review | `A8` (independent) | `skills/review-code` | `plan` | - | Final integrated review verdict on the main working tree (cross-story consistency, standards compliance) |
| `W5.4` | QA transition | `A2` | `skills/write-prd` | `agent` | `docs` | PRD `READY -> QA` recorded on the trigger from `A1`, or an explicit non-transition reason reported to `A1`; `handoff` to `W6` |

Sequencing:
- `W5.1` starts only after the stakeholder go-ahead or a recorded per-PRD
  pre-authorization (`core/invariants.md`, Implementation confirmation).
- `foundation` stories run first; parallel groups run only after them and only
  with disjoint `boundaries`.
- Each story goes `W5.1 -> W5.2`; `W5.3` runs once all stories are approved:
  `A4` integrates the parallel stories first, then `A8` runs the integrated
  review on the main working tree.
- `A8` starts separate from all producers and resumes its assigned review context
  across stories/corrections (`independence: required`; `core/delivery.md`).
  Replacements preserve shared findings, dispositions and loop histories.
- `W5.4` runs only when all stories are implemented, every story review is
  approved, and the integrated review is approved.
- Development-team questions escalate `A5`/`A7` -> `A4` -> `A2` -> `A1`; no
  development agent addresses the stakeholder.
- If a third-party code dependency appears that was not evaluated, stop and
  return to `W4.2`.
- A scope finding is classified before fixing. PO/TL recommend, A1 obtains each
  stakeholder extension/risk decision; ordinary in-scope fixes do not add a
  question. A bounded authorized blocking addition uses W4.4..W4.6 for its exact
  delta and a linked unblocking story, not an opportunistic edit of the original.
  Substantial changes return to W2; unrelated work goes through W1.
- Deferred nonblocking work remains known/open in durable decision records.
  At QA transition (`W5.4`), A2/A4 include one derived pending/debt summary with
  grouped future increment proposals, even zero. It does not authorize those
  proposals or final acceptance. Use delta handoffs and impact-based tests.

## Git policy
`RED-008`, `RED-009` (`core/document-model.md`, Git policy;
`core/operational-artifacts.md`, Story worktrees). Commands verified end to end
(PRD `Implementation record`, `D-4`, `D-5`); `integration_sequence` in
`tools/workflow_rules.py` lists the same actions.
- Sequential stories (including `foundation` stories) work directly in the main
  working tree and are never committed.
- Temporary base (`W5.1`, `A4`, `write_scope=integration`), from the root of the
  main working tree, before a parallel group starts:
  - clean main working tree (`git status --porcelain` empty):
    `git branch pc/<work-id>/base HEAD`;
  - otherwise (for example uncommitted `foundation` stories), a snapshot commit
    of the working tree, tracked and untracked non-ignored files, built in a
    temporary index so the stakeholder's index is never touched:
    ```
    idx="$(git rev-parse --absolute-git-dir)/pc-base-index"
    cp "$(git rev-parse --git-path index)" "$idx"
    GIT_INDEX_FILE="$idx" git add -A
    tree=$(GIT_INDEX_FILE="$idx" git write-tree); rm -f "$idx"
    git branch pc/<work-id>/base "$(git commit-tree "$tree" -p HEAD -m 'pc: temporary base <work-id>')"
    ```
  `git stash create` is not used: it snapshots tracked files only.
- Story worktrees (`W5.1`, `A4`): one per parallel story, on its temporary local
  branch:
  `git worktree add -b pc/<work-id>/<story-id> .productcoach/worktrees/<work-id>/<story-id>/ pc/<work-id>/base`.
- Each implementer (`A5`/`A7`) works only in its story worktree and, when the
  story is finished (and after every fix), commits it in that worktree on its
  temporary branch `pc/<work-id>/<story-id>` (`git add -A && git commit`). These
  commits are operational and local: they never reach the stakeholder's
  branches, the temporary branch is never pushed or merged by the implementer,
  and the main working tree and its index are never touched.
- Integration (`W5.3`, `A4`), from the root of the main working tree, for each
  approved story:
  `git diff --binary pc/<work-id>/base pc/<work-id>/<story-id> | git apply`.
  The story lands as unstaged changes (new files untracked); `HEAD`, the current
  branch, and the stakeholder's index stay unchanged. `git apply` is atomic: on
  failure nothing is applied. `git merge --squash` is not used: it stages the
  changes into the stakeholder's index and leaves conflict markers on failure;
  `git apply --index`/`--3way` are not used: they require and modify the index.
- An integration failure that needs code edits returns to the owning
  implementer with `rejection_feedback`; the implementer fixes and commits again
  on its temporary branch, and `A4` retries the integration. It counts toward
  Parallel collisions (`MAX_HOTSPOT_COLLISIONS`). `A4` never edits story code to
  resolve it.
- After integration, `A4` removes every story worktree and temporary branch,
  including the base:
  `git worktree remove .productcoach/worktrees/<work-id>/<story-id>/`,
  `git branch -D pc/<work-id>/<story-id>`, then `git branch -D pc/<work-id>/base`.
  `git worktree remove` without `--force` refuses a worktree with uncommitted
  work, so story work is never deleted: such a story goes back to its
  implementer. Fixes after integration work in the main working tree.
- Code Reviewer (`A8`) runs the integrated review after integration.
- Shared non-git resources (databases, ports, external services) are declared in
  the plan; stories that share one run sequentially. Worktrees isolate files, not
  resources, and are not a security sandbox.
- No step of `W5` commits code to the stakeholder's branches; implemented code
  stays uncommitted in the main working tree for the stakeholder to review.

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
- Integration conflicts that need code edits: back to the owning implementer with
  `rejection_feedback`.
- Parallel collisions beyond `MAX_HOTSPOT_COLLISIONS` (integration conflicts
  included) enforce a temporary single owner.
- Every rejection requires valid `rejection_feedback`; retries declare
  `change_rationale` (`workflows/README.md`, Handoff rules).

## Roster and parallelism
- Owner: `A4`, coordinated with `A1`.
- Required actors: `A4` (plan from `W4`), then one or more `A5`/`A7`, and `A8`.
- `proposer_engineer` overlay applies to `A5`/`A7` when a dependency proposal is
  raised.
- Parallelism: allowed only after `foundation` stories and only with disjoint
  story ownership. Multiple `A5`/`A7` instances are expected.
- Integration: `A4` (`write_scope=integration`); the implementers own conflict
  resolution in their story code.
- Consolidation: `A4` closes integration and hands the completion report
  (technical decisions and rationale, lasting constraints proposed) to `A1` and
  `A2`; `A8` closes the code-review gate; `A1` records the state transition.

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
