# PRD - Product Coach v4 Observability (01)

## Metadata
- id: `PRD-product-coach-v4-observability-01`
- slug: `product-coach-v4-observability`
- sequence: `01`
- state: `TO REFINE` (was `READY`; refined on 2026-11-20, see [Refinement record](#refinement-record-2026-11-20))
- owner: `product-coach`
- date: `2026-11-19` (refined `2026-11-20`)
- pid_ref: `docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7` (replaces `pid_baseline_from`/`pid_baseline_to`: `@2026-11-19-ready`)
- coverage_delta: `partial` (`FR-045`, `FR-024..FR-026`, `FR-029`, `NFR-007`, `DD-009`, `UC-009`, Observability section, `Q-002`)
- depends_on: `PRD-product-coach-v4-workflows-handoffs-01`, `PRD-product-coach-v4-interaction-modes-01`, `PRD-product-coach-increment-01`, `PRD-product-coach-v4-audit-redirection-01`

## Summary
Replace the v3 Codex-bound token CSVs with local, harness-agnostic, trace-based
telemetry. Agents record `telemetry_event.v1` JSONL events through
`tools/telemetry.py record`, or append them directly when the harness cannot run
the tool. The same deterministic stdlib script validates the events and reports
process-quality metrics: iterations, first-pass acceptance, rejection
categories, repeated failures, escapes, tokens per actor and step, Increment
(`W8`) health, mode health, execution health, and efficacy metrics
(stakeholder corrections, first-pass delivery acceptance, defects after `DONE`,
tokens per accepted change, and rework tokens).

## Change goal
- Find steps that consistently cause unwanted iterations.
- Detect gates that let problems escape.
- Show where tokens go, per actor and step.
- Compare behavior across harnesses and models.
- Measure whether the process reduces stakeholder corrections, not only its
  token cost. Token savings alone are never evidence of improvement.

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
- `work_id`: the PRD id; for increments, the increment PRD id.

### Event schema (`core/schemas/telemetry_event.v1.yaml`)
Common fields: `schema` (`telemetry_event.v1`), `event_type`, `ts`, `trace_id`,
`span_id`, `parent_span_id`, `work_id`, `workflow_id`, `step_id`, `actor_id`,
`overlay`, `harness`, `model` (alias of `model_actual`), `model_profile`,
`model_tier`, `model_requested`, `model_actual`, `model_source` (`default` |
`project`), `mode`, `required_mode`, `mode_switch`, `permission_outcome`,
`interaction_channel`, `execution_mode` (`subagent` | `sequential_pack` |
`shared_context`), `independence` (`achieved` | `not_achieved` |
`not_required`), `event_id` (unique; assigned by `record`, or by the agent on
direct writes), `write_path` (`record` | `direct`).

| `event_type` | Additional fields |
|---|---|
| `step_start` | `iteration` |
| `step_end` | `iteration`, `outcome` (`completed` / `escalated` / `aborted`), `token_usage_source`, `prompt_tokens`, `completion_tokens`, `total_tokens`, `estimation_method` |
| `handoff` | `handoff_id`, `from_workflow`, `to_workflow`, `attempt`, `result`, `rejection_category`, `suspected_origin_step`, `self_check_result`, `repeated_failure`, `feedback_complete` |
| `escape` | `detected_in_step`, `origin_step`, `origin_span_id`, `rejection_category`, `evidence_ref` |
| `attribution_reclassified` | `handoff_id` or `escape_span_id`, `from_step`, `to_step`, `reason` |
| `mode_switch` | `from_mode`, `to_mode` |
| `permission_blocked` | `action`, `tool`, `escalated_to` |
| `stakeholder_decision` | `decision` (`go_ahead` / `accept` / `reject` / `risk_override` / `path_decision` / `commit_authorization`), `ref` |
| `limit_reached` | `limit_name`, `value`, `escalated_to` |
| `freshness_check` | `checkpoint` (`pre_implementation` / `closure`), `result` (`fresh` / `rebased` / `conflict`), `pid_ref_from`, `pid_ref_to`, `failing_operations` |
| `pid_sync` | `operations_applied`, `operations_skipped` (already applied on resume), `commit` |
| `closure` | `acceptance_basis` (`explicit` for Review & Acceptance (`W7`) / `delegated` for Increment (`W8`)), `prd_state` |
| `correction` | `corrects` (`work_id`), `correction_class` (`avoidable` / `new_information`) |

- Token fields: `native` when the harness exposes usage to the agent; otherwise
  `estimated` (`char_div_4` default) or `unavailable`. Never record `0` as a
  substitute.
- Field names follow OpenTelemetry conventions (`trace`/`span`); no exporter in v4.

### Tool (`tools/telemetry.py`, Python stdlib only)
- `record --work-id ID --event JSON`: validates the event against
  `telemetry_event.v1`, assigns `event_id` and `ts` when missing, and appends one
  complete line under an exclusive lock, so parallel agents never interleave or
  corrupt lines. It never calls a model.
- Direct writes remain the fallback when the harness cannot run the tool
  (`write_path=direct`); `validate` checks them the same way.
- `validate [--work-id ID | --all]`: schema check, span tree consistency, every
  `rejected` handoff having `feedback_complete=true`, duplicate `event_id`s, and
  detectable losses: `step_start` without `step_end`, handoffs without a sender
  or receiver span, and `pending_events` announced in a handoff but never
  persisted. Non-zero exit code on errors.
- `report [--work-id ID | --all] [--by step|actor|workflow|harness|model|profile]
  [--format md|json]`:
  - per step: runs, first-pass acceptance rate, iterations (mean, p50, max,
    distribution), rejection category distribution, repeated-failure-after-feedback
    rate;
  - escape rate per originating step, and the gate-filtering signal (low rejection
    plus high escapes);
  - tokens per actor, step, and workflow, with the share by `token_usage_source`;
  - Increment (`W8`) health: recommendation rate and stakeholder overrides,
    freshness results, escapes, and corrections of closed increments;
  - mode health: mode switches per step and harness, actions blocked by harness
    permissions, and mode mismatches;
  - execution health: `execution_mode` distribution per actor and harness, and
    the rate of `independence=not_achieved` for Code Reviewer (`A8`) and QA
    Engineer (`A6`) steps;
  - efficacy:
    - `stakeholder_correction_count`, split by `correction_class`;
    - `first_pass_delivery_acceptance`: closed work with no `correction` and,
      in Review & Acceptance (`W7`), no stakeholder rejection; always split by
      `acceptance_basis`;
    - `post_done_defects`: escapes and `avoidable` corrections that point to
      `DONE` work;
    - `tokens_per_accepted_change`: all tokens of a work item and of the work
      items that correct it, per closed work item;
    - `rework_tokens`: tokens of retries after a rejection and of correction
      work items;
  - tokens only; monetary cost is out of scope;
  - every actor, workflow, step, and limit is shown as `Name (code)`;
  - harness and model comparison of all the above;
  - **model profile comparison**: every metric grouped by `model_profile`, and by
    agent and `model_actual` within a profile, plus the rate of
    `model_requested != model_actual` per harness.
- Agents use `record` through the `record-telemetry` skill; direct writes are
  the fallback.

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
- `OBS-010` `record` validates each event and appends it atomically under a
  lock; direct writes are accepted as a fallback and marked `write_path=direct`.
- `OBS-011` `validate` reports detectable losses (unclosed steps, orphan
  handoffs, unpersisted `pending_events`) and duplicate `event_id`s.
- `OBS-012` Every step event records `execution_mode` and `independence`.
- `OBS-013` `report` produces the efficacy metrics, always split by
  `acceptance_basis` and `correction_class`.
- `OBS-014` Freshness checks, PID syncs, closures, and corrections are recorded
  as events.

## Acceptance criteria
- `AC-OBS-001` A fixture trace with known rejections, escapes, and switches
  produces exact expected metrics in `report --format json`.
- `AC-OBS-002` `validate` flags a rejection without feedback, a span with an unknown
  parent, and an invalid enum.
- `AC-OBS-003` Running `report` twice on the same data yields identical output.
- `AC-OBS-004` No reference to `~/.codex` or `token_meter.py` remains in v4 runtime
  files.
- `AC-OBS-005` Two processes calling `record` concurrently on the same work item
  produce only complete, valid lines with unique `event_id`s.
- `AC-OBS-006` `validate` flags a `step_start` without `step_end` and a
  `pending_events` entry that was never persisted.
- `AC-OBS-007` A fixture with one delegated closure, one explicit closure, and one
  `avoidable` correction produces the expected efficacy metrics, split by
  `acceptance_basis`.
- `AC-OBS-008` A fixture with a Code Reviewer (`A8`) step in `sequential_pack`
  reports it in the `not_achieved` rate.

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
- `R-OBS-003` The `record` call itself costs tokens. Mitigation: one short
  command per event, no model call; `report` compares `write_path` overhead.
- `R-OBS-002` Estimated tokens mislead comparisons. Mitigation: the report always
  splits by `token_usage_source`.

## References and traceability
- PID: Observability section, `FR-024..FR-026`, `FR-029`, `NFR-007`, `DD-009`,
  `Q-002` (resolved).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-OBS-001` Should the report also aggregate across projects (a user-level
  directory)? Resolved: not in v4; local only.
- `Q-OBS-002` (stakeholder, 2026-11-20) Is there a record command? Resolved: yes,
  a minimal `record` with schema validation and locked appends; direct writes
  stay as the fallback.
  - `decision-supersedes`:
    - `supersedes_decision_id`: PID `Q-002` ("there is no custom record tool").
    - `new_evidence_refs`: v4 audit `AUD-06` (unreliable direct LLM writes);
      `OBX-003` of `PRD-product-coach-v4-observability-export-01` (parallel
      agents must not corrupt lines); `SD-RED-012` of
      `PRD-product-coach-v4-audit-redirection-01`.
    - `impact_assessment`: one extra tool call per event; metrics are still
      computed only by `report`, never by a model.

## Refinement record (2026-11-20)
- Origin: `PRD-product-coach-v4-audit-redirection-01` (audit `AUD-06`,
  `AUD-12`) and `PRD-product-coach-increment-01`.
- Changes: `record` command; execution fields; freshness, PID sync, closure, and
  correction events replace the `documentation` event; Increment (`W8`) health;
  efficacy metrics; loss detection in `validate`.
- State: `READY -> TO REFINE` (scope change). A new Readiness (`W3`) vote is
  required.

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Section "Observability", tooling bullet | "Tooling: agents append events directly following `telemetry_event.v1`. A deterministic stdlib script offers `validate` (schema check) and `report` (metrics below); there is no record command." | "Tooling: agents record events with `tools/telemetry.py record`, which validates each event and appends it under a lock; direct writes are the fallback when the harness cannot run the tool. The same stdlib script offers `validate` (schema, span tree, and detectable losses) and `report` (metrics below)." |
| ADD | Section "Observability", process-quality metrics | - | "**execution health**: `execution_mode` per actor and harness, and the rate of `independence=not_achieved` for `A8` and `A6`; **efficacy**: stakeholder corrections by `correction_class`, first-pass delivery acceptance by `acceptance_basis`, defects after `DONE`, tokens per accepted change, and rework tokens. Token savings alone are never evidence of improvement; monetary cost is out of scope." |
| MODIFY | `Q-002` | "`Q-002` Telemetry tooling (accepted by stakeholder): agents append events directly; there is no custom record tool. A small deterministic stdlib script provides `validate` and `report` only, because LLM-computed metrics are not reproducible and cost tokens. Harness token reports are visible to the stakeholder but usually not to agents, and they do not split usage by agent or step." | "`Q-002` Telemetry tooling: superseded on 2026-11-20 by `Q-OBS-002` of `PRD-product-coach-v4-observability-01`. A minimal `record` command validates and serializes writes; direct writes are the fallback. Metrics are still computed only by the deterministic `report`, never by a model. Harness token reports are visible to the stakeholder but usually not to agents, and they do not split usage by agent or step." |
| ADD | `FR-NEW-1` | - | Telemetry reports efficacy metrics (stakeholder corrections, first-pass delivery acceptance, defects after `DONE`, tokens per accepted change, rework tokens), split by `acceptance_basis` and `correction_class`. |

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-observability-01`
