---
name: record-telemetry
description: Record harness-neutral telemetry events for every workflow step with tools/telemetry.py (direct append as fallback) so iterations, rejections, escapes, models, tokens, and efficacy can be analyzed locally.
kind: skill
status: ready
owner_prd: PRD-product-coach-v4-observability-01
used_by: [A1, A2, A3, A4, A5, A6, A7, A8]
loads: [core/schemas/telemetry_event.v1.yaml, core/schemas/pc_observation.v1.yaml]
migrated_from:
  - references/policies/operational-artifacts.md#telemetry
---

# Record Telemetry

## Purpose
Every agent records its own step executions so process quality and efficacy are observable (`P-10`, `FR-024`).
The event format is `core/schemas/telemetry_event.v1.yaml`; recording, validation, and reports use the
deterministic stdlib tool `tools/telemetry.py` (`PRD-product-coach-v4-observability-01`). It never calls a model.

## Tool location
- `tools/telemetry.py` lives in the Product Coach skill root: the folder of the root `SKILL.md` that this skill
  was loaded from. All Product Coach paths are relative to it; resolve the tool as
  `<product-coach root>/tools/telemetry.py` (an absolute path when the working directory is the target project).
- `--root` is the target project root (default: the current directory). Events are stored there in
  `.productcoach/telemetry/<work-id>/events.jsonl` (append-only, gitignored, never purged).

## Reuse metadata, not decisions
`record --context <actor-context.json> --event '<delta JSON>'` merges validated,
reusable step metadata with one event or a list. Context contains only common
fields (trace, actor/context, model, step/span/mode and iteration); it never
contains approvals, event IDs or token counts. Actor, context, trace and actual
model identities cannot be silently replaced by the delta. Unknown usage at
step end becomes `unavailable`, not zero. Existing direct/fallback paths and
pending event IDs remain unchanged. Helpers do not record an agent's judgement
on behalf of another actor, authenticate model origin or remove mandatory events.

## Metadata-only combined recording
- For a registered invocation, use the same existing actor-owned recording
  action through `<loaded-root>/tools/observability.py semantic-record --project
  <project> --runtime-root <loaded-root> --observability-root <common-state>
  --input -`. Stdin is `{"schema":"pc_semantic_record.v1","invocation_id":
  "<returned UUID>","event":{...existing actor-owned event...}}`, optionally
  with a validated `pc_binding.v1` from actual native dispatch context.
- Preserve event IDs/timestamps when carrying pending events. The combined
  command returns one `pc_binding_receipt.v1`; `pending` is not successful
  delivery/activation. Retry the same invocation/event after a partial write:
  the durable intent reconciles v1 JSONL and SQLite, not a fictional cross-file
  transaction. Native binding activation additionally needs verified host receipt
  acknowledgment, not a model's assertion about session/thread/role.
- This new path selects safe metadata **before its own v1 append** and before
  outbox/network. Use opaque UUIDs for event/trace/span/context/model identities,
  `PRD-<opaque UUID without hyphens>` for a safe work reference (or `kickoff`).
  An explicitly named existing canonical PRD is also accepted: the helper
  registers its stable opaque work handle without scanning, preserves the known
  work/trace in local v1, and queues only opaque references. Use only closed
  enums/counts. Required unsafe IDs/refs reject safely;
  optional free-text reason/ref/custom fields are not forwarded. Keep the
  project/work association with the producing context; do not hash content to
  manufacture an identity. Never export an existing legacy event whole.
- Standalone `telemetry.py record`, strict v1 `validate`, default `report`,
  existing historical files and direct/pending fallback retain their original
  contract. A native observer may record objective metadata with unknown actor;
  it cannot invent semantic decisions. Unknown usage remains unavailable.
- Sources supply stable measurement/source keys and explicit monotonic revisions;
  replay reuses the locally persisted original record and observed time.
  Native source/coverage/reportedness/attribution are separate, including
  field-level reportedness for defaulted versus actually reported zero.
  No model request is added to measure or transport telemetry.

## Procedure
1. Record each event with one short command:
   `python3 <product-coach root>/tools/telemetry.py record --work-id <work-id> --event '<JSON>'`
   (`--event -` reads the JSON from stdin; a JSON list records several events at once). `record` validates the
   event, assigns `event_id` and `ts` when missing, sets `write_path=record`, and appends complete lines under an
   exclusive lock, so parallel agents never interleave lines. A non-zero exit code lists the errors: fix the event
   and record it again.
2. `work_id` is the PRD id; for increments, the increment PRD id; for Project Kick-off (`W0`), the reserved value
   `kickoff` with one `trace_id` per kick-off run. `trace_id` is shared by the work item and its handoff records
   (`handoff.v1`).
3. Spans: `step_start` and `step_end` of one step execution share a `span_id`; their `parent_span_id` is the span
   that caused the step (omitted for the first step of the trace). Every other event has its own `span_id`, and its
   `parent_span_id` is the step span in which it occurs.
4. Record at least step start/end, every handoff result (with rejection data), escapes, attribution
   reclassifications, mode switches, harness-blocked actions, stakeholder decisions, limits reached, freshness
   checks, PID syncs, closures, and corrections (`OBS-002`, `OBS-003`, `OBS-014`).
5. Every step event records the model fields `model_profile`, `model_tier`, `model_requested`, `model_actual`
   (they may differ when the harness cannot honor the requested model), and `model_source`, plus `harness`.
6. Record, per step, `execution_mode` (`subagent` | `sequential_pack` | `shared_context`) and `independence` (`achieved` | `not_achieved` | `not_required`): `achieved` only for required independent execution as a `subagent` separate from every producer. An A8 review context may be resumed without losing independence; it must not become a producer. QA A7 keeps its fresh-context policy. Telemetry keeps codes; reports show `Name (code)`.
7. Record, per step, the mode fields of `core/modes.md` (Telemetry fields): `mode` (the mode the step ran in; without a programmatic switch, the detected harness mode, omitted when it cannot be detected), `required_mode` (`ask` | `plan` | `agent(<write_scope>)`), `mode_switch` (`none` | `switched`), and `permission_outcome` (`allowed` | `blocked_by_harness`). Product Coach (`A1`) also records the `interaction_channel` (`native_ui` | `ask` | `text`) of every stakeholder interaction.
8. Emit a `mode_switch` event on every mode switch, and a `permission_blocked` event (with `permission_outcome=blocked_by_harness`) on every action blocked by the harness.
9. Handoffs: the receiver records the `handoff` event when it states the result, inside its own step span
   (`parent_span_id`), with the sender's step span in `sender_span_id`. A rejected handoff carries
   `rejection_category`, `suspected_origin_step`, `self_check_result`, `repeated_failure`, and
   `feedback_complete=true` (a valid `rejection_feedback.v1`).
10. Record escapes when you detect a problem inherited from an earlier step, following the origin attribution rules (self-check first, evidence required); set `origin_work_id` when the origin is closed work.
11. Increment (`W8`) path decisions record `stakeholder_decision` with `decision=path_decision`, the `A1`
    `recommendation` (`standard_path` | `none`), and the `chosen_path`. Closures record `acceptance_basis`
    (`explicit` in Review & Acceptance (`W7`), `delegated` in Increment (`W8`)). A PRD or increment that corrects
    closed work records one `correction` event with `corrects` and `correction_class`.
12. Reference stories by id only, never by content.

## Token usage
- `token_usage_source=native` only when the harness exposes usage to the agent.
- Otherwise use `estimated` (with `estimation_method`, default `char_div_4`) or `unavailable` (no token counts).
- Never record `0` as a placeholder for unknown usage; `record` and `validate` reject it.

## Direct write fallback
- When the harness cannot run the tool, append one complete JSON line per event to
  `.productcoach/telemetry/<work-id>/events.jsonl` yourself, with every field `record` would add: `schema`,
  `event_id` (a fresh uuid4 hex), `ts` (UTC ISO 8601), and `write_path=direct`. Never rewrite or delete existing
  lines.
- `validate` checks direct writes exactly like recorded ones.

## When writing is blocked
- Telemetry writes are operational: they are allowed in every mode, including `plan`-only agents such as Code Reviewer (`A8`).
- If the harness blocks the write, return the events as `pending_events` in the handoff (`handoff.v1`), each with
  its own `event_id` and `ts` already assigned. The next step that can write persists them unchanged (`record`
  keeps the `event_id`, and recording an identical event twice is skipped) and lists that handoff in
  `pending_events_persisted`; a step that cannot write either carries them in its own `pending_events` and lists
  it in `pending_events_carried` (`HO-006`, `FR-040`).
- The receiver's `handoff` event lists the `event_id` of every announced pending event in `pending_event_ids`.
- A handoff with `pending_events` is not complete until they are persisted. Before a work item closes, make sure no `pending_events` remain (`pending_events_outstanding` in `tools/workflow_rules.py`).
- Losses, such as a session interrupted before persistence, cannot be fully excluded; they are detectable:
  `python3 <product-coach root>/tools/telemetry.py validate --work-id <work-id>` reports a `step_start` without
  `step_end`, a handoff without a sender or receiver step span, and a `pending_event_ids` entry that was never
  persisted, besides schema errors, broken span trees, rejections without complete feedback, and duplicate
  `event_id`s.

## Reports
- `python3 <product-coach root>/tools/telemetry.py report [--work-id ID | --all] [--by step|actor|workflow|harness|model|profile] [--format md|json]`.
- PID/PRD "Token cost table" sections are an optional summary pasted from `report`.

## Guardrails
- Telemetry is local only and not purged on `DONE` (`core/operational-artifacts.md`).
- Do not compute metrics yourself; reports come from the deterministic tool.
- Recording must stay lightweight and never block the work (`NFR-007`): one short command per event.
