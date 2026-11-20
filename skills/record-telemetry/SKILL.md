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
5. Record, per step, the mode fields of `core/modes.md` (Telemetry fields): `mode` (the mode the step ran in; without a programmatic switch, the detected harness mode, omitted when it cannot be detected), `required_mode` (`ask` | `plan` | `agent(<write_scope>)`), `mode_switch` (`none` | `switched`), and `permission_outcome` (`allowed` | `blocked_by_harness`). Product Coach (`A1`) also records the `interaction_channel` (`native_ui` | `ask` | `text`) of every stakeholder interaction.
6. Emit a `mode_switch` event on every mode switch, and a `permission_blocked` event (with `permission_outcome=blocked_by_harness`) on every action blocked by the harness.
7. Record escapes when you detect a problem inherited from an earlier step, following the origin attribution rules (self-check first, evidence required).
8. Reference stories by id only, never by content.

## Token usage
- `token_usage_source=native` only when the harness exposes usage to the agent.
- Otherwise use `estimated` (with `estimation_method`) or `unavailable`.
- Never record `0` as a placeholder for unknown usage.

## When writing is blocked
- Telemetry writes are operational: they are allowed in every mode, including `plan`-only agents such as Code Reviewer (`A8`).
- If the harness blocks the write, return the events as `pending_events` in the handoff (`handoff.v1`). The next step that can write persists them and lists that handoff in `pending_events_persisted`; a step that cannot write either carries them in its own `pending_events` and lists it in `pending_events_carried` (`HO-006`, `FR-040`).
- A handoff with `pending_events` is not complete until they are persisted. Before a work item closes, make sure no `pending_events` remain (`pending_events_outstanding` in `tools/workflow_rules.py`).
- Losses, such as a session interrupted before persistence, cannot be fully excluded; they are detectable because announced `pending_events` that were never persisted are reported by `validate`.

## Guardrails
- Telemetry is local only and not purged on `DONE` (`core/operational-artifacts.md`).
- Do not compute metrics yourself; reports come from the deterministic tool.
- Recording must stay lightweight and never block the work (`NFR-007`).
