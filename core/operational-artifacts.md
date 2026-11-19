---
id: core-operational-artifacts
kind: core
title: Operational artifacts
canonical_for: [operational-storage, temporary-context, cleanup, project-behavior-memory, v3-deprecations]
---

# Operational artifacts

Operational artifacts support the process. They are never a source of truth; PID and PRDs are (`P-04`).

## Storage (inside the target project)
- `.productcoach/config.yaml`: project configuration (`core/schemas/project_config.v1.yaml`).
- `.productcoach/decision-logs/<work-id>/`: durable decision records needed for traceability.
- `.productcoach/exchanges/<work-id>/`: handoff records.
- `.productcoach/tmp/<work-id>/`: temporary artifacts.
  - `handoff-context/`, `committee-context/`: temporary context bundles.
  - `stories/`: technical stories (`story.v1`) from `W4`/`W8.2`.
  - `change-brief.md`: `W8` change brief (`change_brief.v1`).
- `.productcoach/telemetry/<work-id>/events.jsonl`: telemetry (defined by `PRD-product-coach-v4-observability-01`).

## Temporary context
- Temporary context files are transport aids, not durable decision records.
- Use them only while an active handoff, gate iteration, replan, transition, or unresolved consolidation depends on them.
- Promote durable conclusions into decision logs, exchanges, PID/PRD, or validation reports.
- Active artifacts that depend on temporary context reference it explicitly via `temporary_context_refs`; the receiver accepts or rejects those refs explicitly.
- Each temporary context file records: `context_id`, `phase_state`, `created_by_agent_context_id`, `consumer_actor_ids`, `purpose`, `canonical_refs`, `open_issues`, `expires_when`, `cleanup_owner`.

## Cleanup
- After `W7` acceptance (PRD `DONE`) or `W8.5` completion, purge that work item's `tmp/`, `exchanges/`, and non-durable decision logs.
- Never purge PID/PRD documents, durable decision artifacts needed for traceability, or telemetry.

## Project behavior memory
Optional project-specific behavior rules, governed by `core/invariants.md`.
- Location: `<project-root>/.agent-behaviour-memory/`.
- Files: `rules.yaml` (active rules), `decisions.log.md` (append-only history of proposed/accepted/rejected extensions), `pending.md` (unresolved questions that block rule creation).
- `rules.yaml` item: `id`, `skill` (target skill slug or `all`), `scope`, `trigger`, `rule`, `rationale`, `approved_by_user`, `created_at`, `updated_at`, `status` (`active` | `disabled`).

## v3 deprecations
- `.productcoach/change-contracts/` and `flow-decision.json` files are deprecated and not migrated. When found, warn once and ignore them for routing.
- v3 token CSV metrics are replaced by v4 telemetry (`PRD-product-coach-v4-observability-01`).
