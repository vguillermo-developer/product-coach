---
name: decompose-stories
description: Split a READY PRD (or a READY increment PRD in W8) into temporary technical stories with verifiable acceptance criteria and an execution plan with declared parallelism.
kind: skill
status: migrated
used_by: [A4, A2]
loads: [core/limits.md, core/operational-artifacts.md, core/schemas/story.v1.yaml, core/delivery.md]
migrated_from:
  - references/policies/delivery-governance.md#planner
  - references/policies/delivery-governance.md#implementation-handoff
  - internal-skills/implementar-prd/SKILL.md
  - internal-skills/implementar-prd/references/pid-prd-standard.md
  - references/prompt-presets.md#prd-implement-ready-standard
---

# Decompose Stories

## Purpose
Produce the global plan for implementation: technical stories (`story.v1`), an execution plan with parallel groups, and `standards_effective` (`FR-009`).
Stories are temporary workflow artifacts; PID and PRD remain canonical (`P-04`).

## Inputs
- PRD in `READY` (`W4`), or the increment PRD in `READY` with a passed freshness check (`W8.4`).
- PID and related evidence; the architecture from `skills/design-architecture`.
- `standards_effective` resolution (owned by `PRD-product-coach-v4-engineering-standards-01`).
- Closed `dependency_evaluation` blocks (`skills/evaluate-dependency`) when a dependency decision applies.
- For a visual slice: `ui_review_pack_ref`, `ui_acceptance_criteria`, and `review_verdict=ui-ready-for-visual-implementation` from the `W4` pre-implementation review (`skills/review-ui-ux`).

## Procedure
1. Work in `plan` mode (`core/modes.md`). Planning always comes before any implementation analysis or code change. If the harness has no native planning or plan-approval support, produce the plan as text and record the fallback reason.
2. Confirm the input artifact: the PRD state is `READY` (for an increment PRD, the `W8.3` freshness check returned `fresh` or `rebased`).
3. Analyze critically before closing the plan: contradictions, ambiguities, compatibility risks, uncovered requirements. Do not assume unstated requirements. If the PRD needs text changes or is not implementable, do not edit it: reject to `W2` with `rejection_feedback` (PRD `READY -> TO REFINE`). Escalate product questions to `A2`.
4. Build the requirement map: PID requirement -> PRD requirement and acceptance criterion -> story.
5. Co-define product slices and acceptance with Product Owner (`A2`), not a closed technical partition followed by PO criteria. Tech Lead (`A4`) leads technical decomposition; PO owns criteria. Prefer vertical capabilities/scenarios, with layer work as internal tasks. A necessary foundation needs enabling value and its own observable result. If criteria do not fit, reslice jointly before implementation (`core/delivery.md`, Joint slicing).
   Write newly adopted stories as `story.v1` with `planning_version=2`, product value, included/excluded behavior, resolved technical contracts, implementation steps, escalation conditions and `acceptance_owner=A2`. Each criterion has a case, expected outcome, requirement refs and verification; multiple facets/refs are allowed. Preserve boundaries, dependencies, parallel groups and standards refs.
   - Visual stories reference the UI review pack, its acceptance criteria, and the verdict.
   - Stories that add or update a dependency reference the closed dependency evaluation.
6. Build the execution plan: order, `foundation` stories first, sequential dependencies, and parallel groups. Stories may share a parallel group only with disjoint `boundaries` and no common entry in `shared_resources` (non-git resources such as databases, ports, external services). Every parallel story gets its `worktree` (`.productcoach/worktrees/<work-id>/<story-id>/`) and temporary `branch` (`pc/<work-id>/<story-id>`); sequential stories work in the main working tree (`worktree_plan` in `tools/workflow_rules.py`).
7. Declare per story whether a local planner is mandatory: mandatory when the story runs in parallel or is handed off between implementers; optional otherwise.
8. Record `standards_effective` (`{rule_id, level, source: default|project, file}`, from `skills/design-architecture`) with the plan. Each story lists in `standards_refs` the rule IDs of `standards_effective` that apply to it (`ST-006`, `check_plan` in `tools/workflow_rules.py`). If none are effective, `standards_refs` is empty and the technical decisions recorded in the architecture are the review baseline.
9. Record PO/TL agreement references bound to `story_content_ref` and validate with `tools/delivery.py plan --input <plan.json>` (strict joint planning). A2 contributes in plan mode; A4 persists stories/plan under `.productcoach/tmp/<work-id>/stories/` (`agent`, `write_scope=tmp`). Historical records remain readable through explicit `--legacy`, not silently reapproved or migrated.
10. Produce a plan summary for `A1`, who presents it with the architecture to collect the stakeholder go-ahead before `W5` (`core/invariants.md` "Implementation confirmation").

## Replan and coordination
- During `W5`, track story status. Replan when an implementer escalates a boundary crossing, a shared foundation discovered mid-story (extract a foundation story), a blocking issue, or a hotspot collision. Replans are bounded by `MAX_REPLAN_CYCLES`; repeated parallel collisions follow `MAX_HOTSPOT_COLLISIONS` (temporary single owner) in `core/limits.md`.
- Apply `core/delivery.md` to scope dispositions: PO/TL assess, A1 obtains the stakeholder's decision on each extension/risk, and a bounded approved blocking delta gets a linked unblocking story, preserving the original loop. New criteria never get appended silently to approved slices.
- Assign one persistent review context by default, or owners per genuinely parallel family, with common review memory. Select focused/regression, consumer/integration and global checks by impact, not a complete duplicated campaign per actor.
- When every story and the integrated review are approved by `A8`, report completion to `A1`, who triggers the `READY -> QA` transition (`W5.4`, `FR-015`); otherwise report an explicit non-transition reason. The completion report lists the technical decisions and their rationale and any lasting constraint proposed for the project standards; `A2` turns it into the PRD `Implementation record` at closure.
- Include the shared pending/debt summary (even zero), with PO/TL grouping future increment proposals for A1. It is a view of durable records, not another manually maintained report or authorization to implement them.

## Worktrees and integration (`W5.1`, `W5.3`)
Agent mode with `write_scope=integration` (`A4` only; `workflows/W5-implementation.md`, Git policy).
Run every command from the root of the main working tree; the exact, verified commands are in `workflows/W5-implementation.md` (Git policy), and `integration_sequence` in `tools/workflow_rules.py` lists the same actions.
1. Before a parallel group starts, create the temporary local base branch `pc/<work-id>/base`: `git branch pc/<work-id>/base HEAD` when the main working tree is clean; otherwise (for example uncommitted `foundation` stories) a snapshot commit of the working tree, tracked and untracked non-ignored files, built in a temporary index (`GIT_INDEX_FILE=<tmp> git add -A`, `git write-tree`, `git commit-tree <tree> -p HEAD`, `git branch pc/<work-id>/base <commit>`) so the stakeholder's index is never touched. `git stash create` is not used (tracked files only).
2. Create one git worktree and temporary local branch per story from that base (`git worktree add -b pc/<work-id>/<story-id> .productcoach/worktrees/<work-id>/<story-id>/ pc/<work-id>/base`). The project gitignores `.productcoach/worktrees/`. Each implementer commits its finished story there, on its temporary branch only.
3. After each story review is approved, integrate the committed story into the main working tree as unstaged changes: `git diff --binary pc/<work-id>/base pc/<work-id>/<story-id> | git apply` (atomic; no `--index`, no `--3way`, no `git merge --squash`, so the stakeholder's index and `HEAD` stay unchanged). Never create a commit on the stakeholder's branches.
4. An integration failure that needs code edits goes back to the owning implementer with `rejection_feedback` (category `code_defect` or `regression`); the implementer commits the fix on its temporary branch and you retry. It counts toward `MAX_HOTSPOT_COLLISIONS`. Never edit story code yourself.
5. After all stories are integrated, remove the worktrees (`git worktree remove`, never `--force`: a worktree with uncommitted work goes back to its implementer), the story branches (`git branch -D pc/<work-id>/<story-id>`), and the base branch (`git branch -D pc/<work-id>/base`), then hand the integrated main working tree to `A8` for the integrated review.
6. Worktrees isolate files, not resources, and are not a security sandbox.
- Use `.productcoach/tmp/<work-id>/handoff-context/` for intermediate implementer context per `core/operational-artifacts.md`, and purge it after integration, replan, or abandonment of that path.

## W8 use
- In `W8.1` (`plan`), estimate the story count and check eligibility on the increment PRD draft:
  - blocking: overlap with code owned by a PRD in `W4`..`W6` or by another increment in `W8.4`..`W8.5`;
  - recommendation triggers: estimated stories above `MAX_SMALL_CHANGE_STORIES` (advisory), a need for parallel execution, or a shared-contract change (public API, data model, permissions, external integrations);
  - a new or updated third-party dependency is allowed and opens `skills/evaluate-dependency` in `W8.2`.
  Report the result to `A1`, who recommends and records the stakeholder's path decision.
- In `W8.4`, write the stories (usually 1 to `MAX_SMALL_CHANGE_STORIES`), without parallel execution; `prd_ref` is the increment PRD id.

## Outputs
- Story files and execution plan with parallel groups and per-story local-planner requirement.
- Requirement-to-story traceability table.
- `standards_effective`.
- Dependency and risk summary; impacted files/areas; compatibility/transition notes when implemented behavior changes.
- Plan summary for the go-ahead; planning fallback reason when applicable.
- Rejection to `W2` with `rejection_feedback` when the PRD is not implementable.

## Guardrails
- No code (`W4` produces no code).
- The code-review gate belongs to `A8`, not to this skill.
- Telemetry keeps story ids, never story content (`skills/record-telemetry`).
