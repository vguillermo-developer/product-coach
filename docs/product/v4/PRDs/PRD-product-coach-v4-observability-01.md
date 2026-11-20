# PRD - Product Coach v4 Observability (01)

## Metadata
- id: `PRD-product-coach-v4-observability-01`
- slug: `product-coach-v4-observability`
- sequence: `01`
- state: `DONE` (`TO REFINE -> READY -> QA -> DONE` on 2026-11-20; `acceptance_basis=delegated`)
- implementation pre-authorization: granted (`2026-11-20`, stakeholder go-ahead: "continue implementing")
- owner: `product-coach`
- date: `2026-11-19` (refined `2026-11-20`)
- pid_ref: `docs/product/v4/PID.md@ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd` (replaces `pid_baseline_from`/`pid_baseline_to`: `@2026-11-19-ready`)
- pid_ref_history: [`docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7`]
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
### Iteration 2 (2026-11-20, after the refinement of 2026-11-20)
- vote_iteration_count: `2`
- `PO` (weight 1): approve: the efficacy metrics measure stakeholder corrections and first-pass delivery acceptance, not only token cost, and are always split by `acceptance_basis` and `correction_class`; the `record` command follows the stakeholder decision `Q-OBS-002`
- `UX` (weight 1): n/a: the report is a developer-facing artifact
- `Tech Lead` (weight 2): approve: `record` is stdlib, validates against `telemetry_event.v1`, and appends under an exclusive lock; loss detection (unclosed steps, orphan handoffs, unpersisted `pending_events`) and duplicate `event_id`s are mechanically checkable; freshness, PID sync, closure, and correction events match the Increment (`W8`) and audit redirection contracts
- weighted_result: `3/3` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `TO REFINE -> READY` (2026-11-20)
- implementation pre-authorization: granted by the stakeholder ("continue implementing", 2026-11-20); it satisfies the go-ahead of Freshness and go-ahead (`W4.6`)
- note: committee emulated sequentially by a single model (bootstrap), as in the previous v4 PRDs

### Iteration 1 (2026-11-19, before the refinement)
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

## Freshness check record
- `2026-11-20` Technical Design & Planning (`W4.6`), before implementation
  (`python3 tools/pid_freshness.py check`): `pid_ref` `18b83e9`; current PID
  commit `ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd`; PID changed by three closed
  PRDs (`PRD-product-coach-increment-01`, `bd59d4b`;
  `PRD-product-coach-v4-audit-redirection-01`, `0599140`;
  `PRD-product-coach-v4-interaction-modes-01`, `ffdc64f`);
  `pid_worktree_dirty: false`; operations 1, 3, 4 `pass`, operation 2
  (section-level `ADD`) `skipped` for the semantic check -> `rebased`, no failing
  operations. Semantic check (Product Owner (`A2`)): those PRDs changed `W8`
  (freshness, closure, corrections), naming, roles and executions
  (`execution_mode`, independence, `FR-062`), the git policy, session recovery,
  corrections of closed work (`FR-066`), and the interaction modes (`FR-040`:
  losses of `pending_events` detectable by `validate`). The Observability
  tooling bullet and `Q-002` still read literally as the `before` texts; the
  process-quality metrics list has no execution or efficacy entry yet; no
  `FR-` covers efficacy metrics. No `after` text contradicts the current PID:
  they build on `FR-040`, `FR-062`, and `FR-066`. `pid_ref` updated to
  `ffdc64f`; the old ref moved to `pid_ref_history`.
- `2026-11-20` Review & Acceptance (`W7.2`) closure check, before the PID
  changes were applied: `pid_ref` `ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd`;
  current PID commit `ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd`;
  `pid_changed: false`, `pid_worktree_dirty: false`; result `fresh` (operations
  1, 3, 4 `pass`, operation 2 section-level `skipped`, 0 failing); semantic
  check not required.

## Implementation record
Implemented on `2026-11-20` (Implementation (`W5`)) by a single agent that
emulated the roster sequentially (`sequential_pack`, bootstrap): independence of
the Code Reviewer (`A8`) review and the QA Engineer (`A6`) validation was
`not_achieved` for this run and is left to the coordinator. No code was
committed.

### Summary
- `OBS-001`, `OBS-009`, `OBS-012`, `OBS-014`: full
  `core/schemas/telemetry_event.v1.yaml` (`status: ready`): common fields
  (including `event_id`, `write_path`, `execution_mode`, `independence`, the
  model and mode fields), `step_required_keys`, the 13 event types with their
  fields and required keys (`freshness_check`, `pid_sync`, `closure`, and
  `correction` added; the old `documentation` event removed), the reserved
  `work_id` rule (PRD id; increment PRD id), and rules `TE-001..TE-009`.
- `OBS-005`, `OBS-010`: `tools/telemetry.py record` (stdlib, no model call)
  validates against the schema, assigns `event_id` (uuid4 hex) and `ts` (UTC
  ISO 8601), sets `write_path=record`, and appends complete lines under
  `fcntl.flock` (a lock file where `fcntl` is unavailable); all-or-nothing per
  call.
- `OBS-006`, `OBS-011`: `validate` checks schema and enums, span tree
  (unknown parent, non-step parent, cycles, duplicate step spans),
  rejections with complete feedback, duplicate `event_id`s, invalid JSON lines,
  and the detectable losses; non-zero exit on errors; direct writes are
  validated the same way.
- `OBS-007`, `OBS-013`: `report` (JSON or Markdown, `--by
  step|actor|workflow|harness|model|profile`) with every metric of the PRD;
  Markdown shows actors, overlays, workflows, steps, and limits as
  `Name (code)`; JSON is sorted and stable (`AC-OBS-003`).
- `OBS-004`: token rules enforced by `record` and `validate`; reports never
  count a missing value as `0`.
- `OBS-008`: no harness-specific path or field; migration of the v3 metrics
  (see `D-17`).

### Files
- Schema and tool: `core/schemas/telemetry_event.v1.yaml`,
  `tools/telemetry.py` (new), `core/schemas/workflow.v1.yaml` (`correction` in
  `telemetry_event_types`, rule text), `workflows/W2-definition-refinement.md`
  and `workflows/W8-increment.md` (`correction` in `telemetry_events`).
- Checker: `tools/check_layout.py` (`token_meter` forbidden term,
  `check_telemetry`: tool and schema present, schema event types equal to the
  workflow vocabulary, `.productcoach/telemetry/` gitignored, no v3 token
  meter or metric templates).
- Docs: `skills/record-telemetry/SKILL.md` (`status: ready`),
  `core/operational-artifacts.md` (storage line, v3 metrics migration note),
  `MANIFEST.md`, `.gitignore`.
- Migration of this repository's workspace: removed
  `.productcoach/tools/token_meter.py` and the four
  `.productcoach/metrics/*.template.*` files; moved the untracked v3 metric
  files to `.productcoach/metrics/_v3-archive/` (read-only); updated
  `.productcoach/README.md`, `.productcoach/metrics/README.md`, and
  `.productcoach/.gitignore`.
- Tests: `tests/telemetry/test_telemetry.py` and the fixture
  `tests/telemetry/fixtures/report/.productcoach/telemetry/` (three work items,
  64 events).

### Decisions
- `D-1` Span model: `step_start` and `step_end` of one step execution share a
  step span; its `parent_span_id` is the causal span (optional; absent for the
  root). Every other event has its own `span_id`, and its `parent_span_id`
  (required) is the step span in which it occurs. Every parent must be a step
  span of the same trace.
- `D-2` Handoff spans: the receiver records the `handoff` event when it states
  the result, so the receiver span is its `parent_span_id`; the new required
  field `sender_span_id` names the sender's step span. A handoff whose receiver
  or sender span is not a step span of the trace is an orphan handoff (loss).
- `D-3` Pending events: an event returned in `handoff.v1.pending_events` gets
  its `event_id` and `ts` from the agent; the receiver's `handoff` event lists
  them in the new field `pending_event_ids`; an id that never appears in the
  work item is a loss. `record` keeps a pre-assigned `event_id` and skips an
  identical event recorded twice (idempotent persistence); different content
  with the same id is an error.
- `D-4` Fields beyond the PRD table, needed by the metrics: `sender_span_id`
  and `pending_event_ids` (handoff), `origin_work_id` (escape from closed work,
  for `post_done_defects`), `recommendation` and `chosen_path` (required on
  `stakeholder_decision` with `decision=path_decision`, for the Increment
  (`W8`) recommendation rate and overrides). `agent_context_id` is kept.
- `D-5` Required fields: the common keys on every event; on step events also
  `harness`, the five model fields, `required_mode`, `execution_mode`, and
  `independence` (`OBS-009`, `OBS-012`); `mode`, `mode_switch`, and
  `permission_outcome` stay optional (`mode` is omitted when undetectable).
  Fields not in the schema are rejected. `workflow_id` and `step_id` are
  required on every event; `workflow_id` is `W1..W8` (the kick-off PRD will
  add `W0` and `work_id=kickoff`).
- `D-6` Tokens: `unavailable` carries no counts; `native`/`estimated` need
  `total_tokens >= 1`; `estimated` needs `estimation_method` (the agent sets
  it, default `char_div_4`; `record` does not invent it); `total =
  prompt + completion` when all three are present.
- `D-7` Losses are errors (non-zero exit). `validate` is meant for finished
  steps; a step still in progress is reported as unclosed.
- `D-8` Process metrics: runs and iterations (mean, p50 = median, max,
  distribution) per group of step spans; first-pass acceptance, rejection
  categories, and repeated-failure rate are attributed to the sender span
  (first pass: `attempt=1` accepted / `attempt=1`; repeated failure:
  `repeated_failure=true` / handoffs with `attempt>1`); `rejection_rate` is per
  receiver (gate); `rejections_attributed` (by step) uses the suspected origin
  after the last reclassification.
- `D-9` Escapes: attributed to `origin_step` (or the `to_step` of the last
  `attribution_reclassified`); `escape_rate` = escapes / runs of that step; the
  gate-filtering signal `not_filtering` is set when the step received
  handoffs, `rejection_rate <= 0.10`, and `escape_rate >= 0.25`.
- `D-10` Tokens per actor, step, and workflow: sums by
  `token_usage_source`, `share` = fraction of ended spans per source,
  `known_total_tokens` = native + estimated, and `complete=false` when a span is
  `unavailable` or lacks `step_end`.
- `D-11` Efficacy (always split by `acceptance_basis` of the closed work and
  by `correction_class`): closed work = a `closure` event; corrections are one
  `correction` event per correcting work item; first-pass delivery acceptance
  = closed work with no correction of any class and no `reject` decision in
  Review & Acceptance (`W7`); `post_done_defects` = escapes whose
  `origin_work_id` is other closed work, plus `avoidable` corrections of closed
  work; `tokens_per_accepted_change` = known tokens of the closed work item plus
  those of its correcting work items (by class), per item and mean per basis;
  `rework_tokens` = steps with `iteration > 1` outside correction work items
  plus all tokens of correction work items (by class). Cross-work metrics need
  `--all`.
- `D-12` Increment (`W8`) health: path decisions, standard-path
  recommendations and rate, stakeholder overrides
  (`recommendation=standard_path`, `chosen_path=increment`), freshness results
  per checkpoint, escapes whose origin is a `W8` step, and corrections of work
  closed with `acceptance_basis=delegated`.
- `D-13` Mode health: mode switches and blocked actions per step and harness
  (harness of the parent step span), blocked actions per tool, and mode
  mismatches (`mode != required_mode`) with the number of steps without a
  detected mode. Execution health: `execution_mode` per actor and harness;
  `independence_not_achieved` rate for `A8` and `A6` over their steps with
  `independence != not_required`.
- `D-14` `correction` is part of the `workflow.v1` vocabulary and is emitted in
  Definition & Refinement (`W2`) and Increment (`W8`), where correcting PRDs are
  written.
- `D-15` `interaction_channel` keeps the values of `core/modes.md` (single
  source); the PID's `none` is expressed by omitting the field.
- `D-16` `record` also accepts a JSON list (to persist pending events in one
  call) and `--event -` (stdin); a truncated last line is never extended.
  `report` excludes schema-invalid events and counts them in
  `invalid_events_excluded`; `--all` is the default selection.
- `D-17` Migration in this repository: the v3 token meter, its templates, and
  its `finalize` mutation are gone; the v3 data are archived read-only and
  untracked. `AC-OBS-004` is enforced by `tools/check_layout.py`.
- `D-18` `OBS-003` "documentation" is covered by the `freshness_check`,
  `pid_sync`, `closure`, and `correction` events (`OBS-014`), as decided in the
  refinement.

### Test results
- `python3 tools/check_layout.py`: OK (2665 checks).
- `python3 tools/build_adapters.py --check`: OK.
- `python3 -m unittest discover -s tests -t .`: 193 tests OK (31 new in
  `tests/telemetry/test_telemetry.py`): `AC-OBS-001` (`ReportTest`: process
  quality, escapes and gate signal, tokens, mode and Increment health, model
  comparison), `AC-OBS-002` and `AC-OBS-006` (`ValidateTest`: rejection
  without feedback, unknown parent, invalid enum, unclosed step, unpersisted
  pending event, orphan handoff, duplicate `event_id`, direct writes,
  truncated line), `AC-OBS-003` (`test_ac_obs_003_deterministic`, JSON and
  Markdown), `AC-OBS-004` (`LayoutTest`), `AC-OBS-005`
  (`test_ac_obs_005_concurrent_record`: 2 processes x 200 events, 400 complete
  valid lines, unique ids), `AC-OBS-007` (`test_ac_obs_007_efficacy`),
  `AC-OBS-008` (`test_ac_obs_008_sequential_pack_not_achieved`).

## Closure record
- PID commit used by the closure freshness check:
  `ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd` (`W7.2`, `fresh`).
- PID changes applied to the working tree on `2026-11-20`
  (`python3 tools/pid_freshness.py status`: 4 `applied`, 0 `pending`, 0
  `unknown`; operation 2 is section-level and was also confirmed by hand):

| # | Op | Target | Final ID | Status |
|---|---|---|---|---|
| 1 | MODIFY | Section "Observability", tooling bullet | - | applied |
| 2 | ADD | Section "Observability", process-quality metrics | - | applied |
| 3 | MODIFY | `Q-002` | `Q-002` | applied |
| 4 | ADD | `FR-NEW-1` | `FR-067` | applied |

- No PID item outside the table was edited.
- State `READY -> QA`. Code Reviewer (`A8`) and QA Engineer (`A6`) gates,
  stakeholder acceptance (`W7.1`), `QA -> DONE`, and the closure commit are left
  to the coordinator.

## Gates and closure (2026-11-20)
- Code Reviewer (`A8`), independent subagent: 3 findings, fixed by the
  coordinator: escapes without a resolvable origin span disappeared from every
  grouping except `--by step` (now attributed through the origin step, cross-work
  spans resolved, and the remaining ones counted in
  `summary.escapes_unattributed_in_groups`); `independence` was accepted as
  reported (now `achieved` requires `execution_mode=subagent`, and
  `not_required` is rejected on steps that require independence); `report
  --work-id` missed corrections recorded in other work items (efficacy now reads
  every work item and focuses on the selection). Regression tests added.
- QA Engineer (`A6`): `check_layout.py` OK, `build_adapters.py --check` OK, 196
  unit tests OK; AC-OBS-001..008 covered by `tests/telemetry/`.
- Review & Acceptance (`W7.1`): delegated by the stakeholder ("continue
  implementing", 2026-11-20). `W7.2` freshness `fresh`; PID changes applied
  (`FR-067`). `QA -> DONE`.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-observability-01`
