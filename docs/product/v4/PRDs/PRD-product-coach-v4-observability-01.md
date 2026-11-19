# PRD - Product Coach v4 Observability (01)

## Metadata
- id: `PRD-product-coach-v4-observability-01`
- slug: `product-coach-v4-observability`
- sequence: `01`
- state: `READY`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
- coverage_delta: `partial` (`FR-045`, `FR-024..FR-026`, `FR-029`, `NFR-007`, `DD-009`, `UC-009`, Observability section, `Q-002`)
- depends_on: `PRD-product-coach-v4-workflows-handoffs-01`, `PRD-product-coach-v4-interaction-modes-01`

## Summary
Replace the v3 Codex-bound token CSVs with local, harness-agnostic, trace-based
telemetry. Agents append `telemetry_event.v1` JSONL events. A deterministic stdlib
script (`tools/telemetry.py`) validates them and reports process-quality metrics:
iterations, first-pass acceptance, rejection categories, repeated failures,
escapes, tokens per actor and step, `W8` health, and mode health.

## Change goal
- Find steps that consistently cause unwanted iterations.
- Detect gates that let problems escape.
- Show where tokens go, per actor and step.
- Compare behavior across harnesses and models.

## Current gap
- v3 telemetry records only tokens per phase, in CSV.
- The global path is `~/.codex/...`, which ties it to one harness.
- `token_meter.py` mixes recording and doc mutation.
- There is no trace or iteration model.

## Scope included
### Storage
- `.productcoach/telemetry/<work-id>/events.jsonl`, append-only, one JSON object
  per line.
- Gitignored by default, and not purged on `DONE`.
- `work_id`: the PRD id, or `W8-<change_id>` for small changes.

### Event schema (`core/schemas/telemetry_event.v1.yaml`)
Common fields: `schema` (`telemetry_event.v1`), `event_type`, `ts`, `trace_id`,
`span_id`, `parent_span_id`, `work_id`, `workflow_id`, `step_id`, `actor_id`,
`overlay`, `harness`, `model` (alias of `model_actual`), `model_profile`,
`model_tier`, `model_requested`, `model_actual`, `model_source` (`default` |
`project`), `mode`, `required_mode`, `mode_switch`, `permission_outcome`,
`interaction_channel`.

| `event_type` | Additional fields |
|---|---|
| `step_start` | `iteration` |
| `step_end` | `iteration`, `outcome` (`completed` / `escalated` / `aborted`), `token_usage_source`, `prompt_tokens`, `completion_tokens`, `total_tokens`, `estimation_method` |
| `handoff` | `handoff_id`, `from_workflow`, `to_workflow`, `attempt`, `result`, `rejection_category`, `suspected_origin_step`, `self_check_result`, `repeated_failure`, `feedback_complete` |
| `escape` | `detected_in_step`, `origin_step`, `origin_span_id`, `rejection_category`, `evidence_ref` |
| `attribution_reclassified` | `handoff_id` or `escape_span_id`, `from_step`, `to_step`, `reason` |
| `mode_switch` | `from_mode`, `to_mode` |
| `permission_blocked` | `action`, `tool`, `escalated_to` |
| `stakeholder_decision` | `decision` (`go_ahead` / `accept` / `reject` / `risk_override` / `path_decision`), `ref` |
| `limit_reached` | `limit_name`, `value`, `escalated_to` |
| `documentation` | `documentation_target` (`prd_amendment` / `increment_prd` / `pid`), `status` |

- Token fields: `native` when the harness exposes usage to the agent; otherwise
  `estimated` (`char_div_4` default) or `unavailable`. Never record `0` as a
  substitute.
- Field names follow OpenTelemetry conventions (`trace`/`span`); no exporter in v4.

### Tool (`tools/telemetry.py`, Python stdlib only)
- `validate [--work-id ID | --all]`: schema check, span tree consistency, and
  every `rejected` handoff having `feedback_complete=true`. Non-zero exit code on
  errors.
- `report [--work-id ID | --all] [--by step|actor|workflow|harness|model|profile]
  [--format md|json]`:
  - per step: runs, first-pass acceptance rate, iterations (mean, p50, max,
    distribution), rejection category distribution, repeated-failure-after-feedback
    rate;
  - escape rate per originating step, and the gate-filtering signal (low rejection
    plus high escapes);
  - tokens per actor, step, and workflow, with the share by `token_usage_source`;
  - `W8` health: promotion rate, size overrides, escapes, documentation
    completion, and time from acceptance to documentation;
  - mode health: mode switches per step and harness, actions blocked by harness
    permissions, and mode mismatches;
  - harness and model comparison of all the above;
  - **model profile comparison**: every metric grouped by `model_profile`, and by
    agent and `model_actual` within a profile, plus the rate of
    `model_requested != model_actual` per harness.
- No `record` command: agents write events directly (`record-telemetry` skill).

### Migration
- Remove `.productcoach/tools/token_meter.py`, the `metrics/*.template.*` files,
  and the `finalize` doc mutation.
- Move existing v3 metrics to `.productcoach/metrics/_v3-archive/`, read-only and
  not used by v4.
- PID/PRD "Token cost table" sections become an optional summary pasted from
  `report`.

## Scope excluded
- Remote export, dashboards, OpenTelemetry collectors.
- Automatic proposal of improvement PRDs (a human reads the report).

## Requirements
- `OBS-001` Events follow `telemetry_event.v1` and are append-only.
- `OBS-002` Every workflow step emits `step_start` and `step_end`; every
  boundary emits `handoff`.
- `OBS-003` Escapes, reclassifications, mode switches, stakeholder decisions,
  limits, and documentation are recorded.
- `OBS-004` Token values carry `token_usage_source`; `0` is never a placeholder.
- `OBS-005` `tools/telemetry.py` uses only the Python standard library and is
  deterministic.
- `OBS-006` `validate` fails on schema errors, broken span trees, or rejections
  without complete feedback.
- `OBS-007` `report` produces all metrics listed above, per step, actor, workflow,
  harness, and model.
- `OBS-008` No path or field is specific to a harness.
- `OBS-009` Every step event records `model_profile`, `model_tier`,
  `model_requested`, `model_actual`, and `model_source`, and `report --by
  profile|model` compares setups.

## Acceptance criteria
- `AC-OBS-001` A fixture trace with known rejections, escapes, and switches
  produces exact expected metrics in `report --format json`.
- `AC-OBS-002` `validate` flags a rejection without feedback, a span with an unknown
  parent, and an invalid enum.
- `AC-OBS-003` Running `report` twice on the same data yields identical output.
- `AC-OBS-004` No reference to `~/.codex` or `token_meter.py` remains in v4 runtime
  files.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: metrics answer iteration, escape, cost, and model-profile questions
- `UX` (weight 1): n/a: the report is a developer-facing artifact
- `Tech Lead` (weight 2): approve: deterministic stdlib tool; the schema includes model and mode fields
- weighted_result: `3/3` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-OBS-001` Agents forget to emit events. Mitigation: `validate` checks span
  completeness, and missing `step_end` is reported.
- `R-OBS-002` Estimated tokens mislead comparisons. Mitigation: the report always
  splits by `token_usage_source`.

## References and traceability
- PID: Observability section, `FR-024..FR-026`, `FR-029`, `NFR-007`, `DD-009`,
  `Q-002` (resolved).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-OBS-001` Should the report also aggregate across projects (a user-level
  directory)? Resolved: not in v4; local only.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-observability-01`
