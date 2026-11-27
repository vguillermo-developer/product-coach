---
id: core-operational-artifacts
kind: core
title: Operational artifacts
canonical_for: [operational-storage, temporary-context, session-recovery, worktrees, cleanup, durable-decisions, project-behavior-memory, v3-deprecations]
---

# Operational artifacts

Operational artifacts support the process. They are never a source of truth; PID and PRDs are (`P-04`).

## Storage (inside the target project)
- `.productcoach/config.yaml`: project configuration (`core/schemas/project_config.v1.yaml`).
- `.productcoach/decision-logs/<work-id>/`: durable decision records needed for traceability.
  - `review-memory.json`: optional revisioned shared review index for adopted
    delivery contracts (`core/delivery.md`, `tools/delivery.py`). Holds stable
    assignments/findings, decisions, pending proposals and loop history, not
    producer conversations or canonical requirements. Retain unresolved records.
- `.productcoach/exchanges/<work-id>/`: handoff records.
- `.productcoach/tmp/<work-id>/`: temporary artifacts.
  - `handoff-context/`, `committee-context/`: temporary context bundles.
  - `stories/`: technical stories (`story.v1`) from `W4`/`W8.4`.
  - `progress.md`: progress file of the work item (see [Session recovery](#session-recovery)).
- `.productcoach/worktrees/<work-id>/<story-id>/`: git worktrees of parallel stories, on temporary branches `pc/<work-id>/<story-id>` (see [Story worktrees](#story-worktrees)). The target project gitignores `.productcoach/worktrees/` (or `A4` places the worktrees outside the main working tree).
- `.productcoach/telemetry/<work-id>/events.jsonl`: telemetry (`core/schemas/telemetry_event.v1.yaml`, `skills/record-telemetry`); `<work-id>` is the PRD id, the increment PRD id in `W8`, or the reserved value `kickoff` for Project Kick-off (`W0`). Recorded, validated, and reported with `tools/telemetry.py`; gitignored by default (`.productcoach/telemetry/`) and never purged.

## Temporary context
- Temporary context files are transport aids, not durable decision records.
- Use them only while an active handoff, gate iteration, replan, transition, or unresolved consolidation depends on them.
- Promote durable conclusions into decision logs, exchanges, PID/PRD, or validation reports.
- Active artifacts that depend on temporary context reference it explicitly via `temporary_context_refs`; the receiver accepts or rejects those refs explicitly.
- Each temporary context file records: `context_id`, `phase_state`, `created_by_agent_context_id`, `consumer_actor_ids`, `purpose`, `canonical_refs`, `open_issues`, `expires_when`, `cleanup_owner`.

## Session recovery
One progress file per open work item: `.productcoach/tmp/<work-id>/progress.md`
(`RED-010`). Its YAML frontmatter follows `core/schemas/progress.v1.yaml`; the
body may hold short free notes.
- Fields: `work_id`, PRD ref (`prd_ref`) and state (`prd_state`), current workflow
  and step with their names (`workflow`, `workflow_name`, `current_step`,
  `current_step_name`), `last_completed_step`, `open_handoffs`,
  `active_artifacts` (stories, worktrees, pending events),
  `pending_stakeholder_decisions`, `next_action`, `updated_at`, `updated_by`.
- Updated at every step end and handoff by the actor that completes the step
  (`workflows/README.md`, Session recovery).
- At session start, Product Coach (`A1`) lists the open work items from their
  progress files and offers to resume them. A resumed session starts at
  `current_step` and never repeats a step up to `last_completed_step`
  (`resume_point` in `tools/workflow_rules.py`).
- Purged with the other temporary artifacts at closure.

## Story worktrees
- Sequential stories work directly in the main working tree.
- Each parallel story runs in its own git worktree under
  `.productcoach/worktrees/<work-id>/<story-id>/` on the temporary branch
  `pc/<work-id>/<story-id>`, created from the temporary base branch
  `pc/<work-id>/base` (`HEAD`, or a snapshot commit of the uncommitted changes of
  the main working tree). The implementer commits the finished story on its
  temporary branch; these commits are operational and local, never pushed, and
  never reach the stakeholder's branches.
- The Tech Lead (`A4`) creates the base branch and the worktrees and, after
  integration into the main working tree as uncommitted changes, removes the
  worktrees, the story branches, and the base branch
  (`write_scope=integration`, `workflows/W5-implementation.md`, Git policy).
- Worktrees isolate files, not resources: shared non-git resources (databases,
  ports, external services) are declared in the plan (`shared_resources` in
  `story.v1`), and stories that share one run sequentially.
- Worktrees are not a security sandbox.

## Durable decisions before cleanup
Before purging the temporary artifacts of a work item at closure (`W7.4`,
`W8.6`), Product Coach (`A1`) checks that durable decisions are recorded
(`RED-011`):
1. Technical decisions of this change and their rationale are in the PRD section
   `Implementation record`, written by the Product Owner (`A2`) from the Tech
   Lead (`A4`) completion report.
2. Lasting technical constraints for the project are either none, or written to
   the project standards after stakeholder approval (proposed by `A4`,
   `write_scope=config` of `PRD-product-coach-v4-project-kickoff-01`). A
   proposal still waiting for approval blocks the cleanup until the stakeholder
   decides; a rejected proposal stays in the implementation record only.
3. Verified behavior is referenced: the tests that cover the acceptance criteria
   and the validation report reference.
4. Unresolved findings, accepted risks and deferred proposals have durable PRD
   or decision-record references, not links only to tmp/exchanges that will be
   deleted. `cleanup_allowed` accepts `pending_findings` with `durable_ref`;
   the completion report can be a view of this existing shared record.

Cleanup does not start until the check passes (`cleanup_allowed` in
`tools/workflow_rules.py`). Telemetry is never purged.

## Cleanup
- After `W7` acceptance (PRD `DONE`) or `W8.6` closure (increment PRD `DONE`), and only after the durable decision check passes, purge that work item's `tmp/` (stories and progress file included), `exchanges/`, and non-durable decision logs, and make sure no story worktree or temporary branch remains.
- Never purge PID/PRD documents, durable decision artifacts needed for traceability, or telemetry.

## Project behavior memory
Optional project-specific behavior rules, governed by `core/invariants.md`.
- Location: `<project-root>/.agent-behaviour-memory/`.
- Files: `rules.yaml` (active rules), `decisions.log.md` (append-only history of proposed/accepted/rejected extensions), `pending.md` (unresolved questions that block rule creation).
- `rules.yaml` item: `id`, `skill` (target skill slug or `all`), `scope`, `trigger`, `rule`, `rationale`, `approved_by_user`, `created_at`, `updated_at`, `status` (`active` | `disabled`).

## v3 deprecations
- `.productcoach/change-contracts/` and `flow-decision.json` files are deprecated and not migrated. When found, warn once and ignore them for routing.
- v3 token CSV metrics are replaced by v4 telemetry (`PRD-product-coach-v4-observability-01`). Migration:
  - `.productcoach/tools/token_meter.py`, the `.productcoach/metrics/*.template.*` files, and the `finalize`
    document mutation are removed; no runtime file references `token_meter.py` or a harness-specific global
    metrics path (`~/.codex/...`) (`tools/check_layout.py`, AC-OBS-004).
  - Existing v3 metric files (`.productcoach/metrics/<work-id>/`, `work-index.csv`, `_global-fallback/`) move to
    `.productcoach/metrics/_v3-archive/`, read-only and not used by v4.
  - PID/PRD "Token cost table" sections become an optional summary pasted from `tools/telemetry.py report`.
