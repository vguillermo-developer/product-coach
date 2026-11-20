---
name: record-telemetry
description: Append harness-neutral telemetry events for every workflow step so iterations, rejections, escapes, models, and tokens can be analyzed locally.
kind: skill
status: migrated
owner_prd: PRD-product-coach-v4-observability-01
used_by: [A1, A2, A3, A4, A5, A6, A7, A8]
loads: [core/schemas/telemetry_event.v1.yaml]
migrated_from:
  - references/policies/operational-artifacts.md#telemetry
---

# Record Telemetry

## Purpose
Every agent records its own step executions so process quality is observable (`P-10`, `FR-024`).
The event format, storage details, and the `validate`/`report` tool are owned by `PRD-product-coach-v4-observability-01`; this skill keeps only the harness-neutral recording rules.

## Procedure
1. Append one JSON object per event to `.productcoach/telemetry/<work-id>/events.jsonl`, following `telemetry_event.v1`. Never rewrite or delete existing lines.
2. Record at least step start/end, every handoff result (with rejection data), escapes, mode switches, harness-blocked actions, stakeholder decisions, and limits reached.
3. Record `model_requested` and `model_actual` (they may differ when the harness cannot honor the requested model).
4. Record, per step, `execution_mode` (`subagent` | `sequential_pack` | `shared_context`) and `independence` (`achieved` | `not_achieved` | `not_required`): `achieved` only for a step with `independence: required` run as a `subagent` in a context that did not produce the work under review (`independence_outcome` in `tools/workflow_rules.py`). Telemetry keeps codes; reports show `Name (code)`.
5. Record escapes when you detect a problem inherited from an earlier step, following the origin attribution rules (self-check first, evidence required).
6. Reference stories by id only, never by content.

## Token usage
- `token_usage_source=native` only when the harness exposes usage to the agent.
- Otherwise use `estimated` (with `estimation_method`) or `unavailable`.
- Never record `0` as a placeholder for unknown usage.

## When writing is blocked
- If the harness blocks the write, return the events as `pending_events` in the handoff; the next step that can write persists them. No event may be lost (`FR-040`).
- Before a work item closes, make sure no `pending_events` remain.

## Guardrails
- Telemetry is local only and not purged on `DONE` (`core/operational-artifacts.md`).
- Do not compute metrics yourself; reports come from the deterministic tool.
- Recording must stay lightweight and never block the work (`NFR-007`).
