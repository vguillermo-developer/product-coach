# PRD - Product Coach v4 Observability Export (01)

## Metadata
- id: `PRD-product-coach-v4-observability-export-01`
- slug: `product-coach-v4-observability-export`
- sequence: `01`
- state: `DRAFT`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: PID change expected (see [PID requirement changes](#pid-requirement-changes)); synced at closure (`W7`)
- coverage_delta: `partial` (`FR-024`, `FR-026`, `FR-029`, `FR-040`, `NFR-007`, Observability section, Scope excluded)
- depends_on: `PRD-product-coach-v4-observability-01`, `PRD-product-coach-v4-agent-roster-01`, `PRD-product-coach-v4-interaction-modes-01`
- visual_slice: `true` (Grafana dashboards are a user-visible surface)
- implementation pre-authorization: not granted

## Summary
Add an optional local observability service, shared by every project on the
machine: a Docker Compose stack with an OpenTelemetry Collector, Grafana, and
storage backends. It collects the telemetry files written by the agents of every
registered project, tags each event with a `project_id`, and shows the
process-quality metrics of `PRD-product-coach-v4-observability-01` in near real
time.

The JSONL telemetry files remain the source of truth. Each agent keeps writing its
own events independently and in real time. The service only reads those files.

## Stakeholder decisions (2026-11-19)
- `SD-OBX-001` Every agent writes its own telemetry independently. Writing is not
  centralized in `A1` (confirms `CL-ROS-001` of `PRD-product-coach-v4-agent-roster-01`).
- `SD-OBX-002` Each agent writes its events in real time, as they happen.
- `SD-OBX-003` The event format is left to the implementation for now. The
  baseline is JSONL `telemetry_event.v1`.
- `SD-OBX-004` Collection reads the files (collector + Grafana), on condition
  that agents write in real time. Agents do not send events over the network.
- `SD-OBX-005` OpenTelemetry is the standard, not Prometheus push. Prometheus can
  only be an internal metrics backend.
- `SD-OBX-006` The service is local only and central to Product Coach (one
  deployment per machine, not per project). Every event carries a project
  identifier.

## Decision supersedes
- `decision-supersedes`:
  - `supersedes_decision_id`: `Q-OBS-001` of
    `PRD-product-coach-v4-observability-01` (no cross-project aggregation in
    v4), and PID Scope excluded "Remote or exported observability (e.g.
    OpenTelemetry collectors, dashboards)".
  - `new_evidence_refs`: `SD-OBX-004`, `SD-OBX-005`, `SD-OBX-006`.
  - `impact_assessment`: `PRD-product-coach-v4-observability-01` keeps its
    scope: local files, `validate`, `report`. This PRD adds an optional layer
    on top. The runtime still works without Docker. Its storage layout may need
    refinement depending on `Q-OBX-006` and `Q-OBX-012` (see
    [Impact on related PRDs](#impact-on-related-prds)). Cross-project
    aggregation is allowed only in the local service. Data never leaves the
    machine.

## Change goal
- See iterations, rejections, escapes, tokens, and model profiles across all
  local projects as they happen, without running `report` by hand.
- Keep the agent-side cost the same: agents only append to local files.

## Current gap
- Telemetry is per project and readable only through `tools/telemetry.py report`.
- Events have no project identifier, so data from several projects cannot be
  told apart.
- "Real time" is not required: an agent could write its events late or in a
  batch.

## Scope included
### Agent-side recording (all agents)
- Every agent (`A1..A8` and overlay instances) records its own events with
  `record-telemetry`. No agent records events on behalf of another, except when
  it persists `pending_events` received in a handoff.
- Real-time rule: each event is appended when it happens, as one complete JSON
  line per write, before the agent continues. For example, `step_start` is
  written when the step starts, `handoff` at the boundary, and `step_end` when
  the step ends. Events are never batched for the end of a step or session.
- Each event carries `project_id` and `recorded_by` (the actor that physically
  wrote the line; it equals `actor_id` except for persisted `pending_events`).

### Project identity
- `project_id`: a stable identifier of the target project, resolved from
  `.productcoach/config.yaml` (`telemetry.project_id`) with a default derivation
  (`Q-OBX-003`).

### Local central service
- Location in the Product Coach source: `services/observability/` (proposal,
  `Q-OBX-011`). It is not part of the harness `dist/` projections.
- One Docker Compose stack per machine: an OpenTelemetry Collector, Grafana, and
  backends for traces, events or logs, and metrics (`Q-OBX-002`).
- Every port bound to `127.0.0.1`. No authentication, because the service is
  local only.
- Project registration: the stack reads the telemetry folders of the projects
  registered on the machine (`Q-OBX-004`).
- Ingestion converts the events to OpenTelemetry:
  - a workflow step is a span (`trace_id`, `span_id`, `parent_span_id`);
  - handoffs, escapes, mode switches, decisions, and limits are span events or
    log records;
  - derived metrics use `project_id`, `workflow_id`, `step_id`, `actor_id`,
    `harness`, and `model_profile` as labels, never high-cardinality IDs.
  - The mechanism is decided in `Q-OBX-001`.
- Ingestion is idempotent and resumable. When the service starts after downtime,
  it catches up from the files without loss or duplicates.
- Grafana dashboards are provisioned as code. They cover the metrics of `OBS-007`
  and can be filtered by project, `work_id`, workflow, harness, and model profile.

### Tooling
- A command to start, stop, and check the service and to register projects
  (proposal: `tools/observability.py up|down|status|register|unregister|list`,
  Python stdlib only).

## Scope excluded
- Remote, shared, or multi-user deployment, authentication, and access control.
- Agents sending telemetry directly over the network.
- Alerting and notifications.
- Replacing the JSONL files or `tools/telemetry.py validate|report`.
- Ingesting the harnesses' native OpenTelemetry exports (future option).
- Editing or deleting events from the service.

## Use cases
- `UC-OBX-001` The stakeholder starts the local service once and registers two
  projects. While agents work on a PRD in one project, the dashboards show its
  steps, rejections, and tokens within the latency target.
- `UC-OBX-002` The stakeholder compares two model profiles across projects in one
  dashboard.
- `UC-OBX-003` The service is down for a day. After it starts, every event
  written meanwhile appears exactly once.
- `UC-OBX-004` A project is worked on without Docker installed. Nothing fails, and
  no step is blocked or slowed by the missing service.

## Requirements
- `OBX-001` Every agent and overlay instance records its own events. No agent
  records on behalf of another, except when it persists received
  `pending_events`.
- `OBX-002` Each event is appended when it happens, as one complete JSON line per
  write, before the agent's next action.
- `OBX-003` Parallel agents (`A5`/`A7`/`A8` instances) never produce corrupted or
  interleaved lines (`Q-OBX-006`).
- `OBX-004` Every event carries a stable `project_id` and `recorded_by`.
- `OBX-005` The files remain the source of truth. The service is optional, and
  the Product Coach runtime works fully without it.
- `OBX-006` One local deployment serves all projects. Every service port is bound
  to `127.0.0.1` only.
- `OBX-007` Ingestion is idempotent and resumable: no loss and no duplicates
  after downtime or restarts.
- `OBX-008` Events map to OpenTelemetry spans, span events or logs, and metrics.
  Metric labels exclude high-cardinality IDs. Trace and span IDs are unique
  across projects (`Q-OBX-012`).
- `OBX-009` Provisioned dashboards cover every `OBS-007` metric, with filters by
  project, `work_id`, workflow, harness, and model profile.
- `OBX-010` Dashboard figures for a fixed data set equal
  `tools/telemetry.py report --format json`.
- `OBX-011` Real-time recording respects `NFR-007`: no event types beyond those
  required by `OBS-002`/`OBS-003` (`Q-OBX-008`).
- `OBX-012` Third-party images (collector, Grafana, backends) go through
  `evaluate-dependency` in `W4` and are pinned by version.
- `OBX-013` No harness-specific path or field (`OBS-008`).

## Acceptance criteria
- `AC-OBX-001` Two agent instances writing in parallel to the same work item
  produce only valid lines, and `tools/telemetry.py validate` passes.
- `AC-OBX-002` A fixture with events from two projects shows both projects in
  Grafana, kept apart by `project_id`, within the latency target (`Q-OBX-007`).
- `AC-OBX-003` Events written while the service is stopped all appear exactly
  once after it starts.
- `AC-OBX-004` The dashboard numbers for a fixture equal `report --format json`.
- `AC-OBX-005` A run without Docker or without the service raises no error, and no
  step is blocked.
- `AC-OBX-006` No service port listens on an interface other than `127.0.0.1`.
- `AC-OBX-007` `validate` flags an event whose `recorded_by` differs from
  `actor_id` when the event did not travel as `pending_events`.
- `AC-OBX-008` Post-implementation visual review by `A3` approves the dashboards
  (`post_implementation_review_required=true`).

## Visual slice
- `visual_slice=true`: the dashboards are the user-visible surface.
- `A3` runs `review-ui-ux` before readiness (`ui_review_pack_ref`: pending) and
  again after implementation. `UX` cannot be `n/a` in `W3`.
- Visual acceptance criteria are pending the `A3` review: dashboard layout,
  default time range, empty states, and per-project filtering.

## Dependency evaluation
- Pending for `A4` in `W4`, with `proposer_engineer` and `qa_security`. The
  candidates are Docker Compose, the OpenTelemetry Collector (core or contrib),
  Grafana, and the trace, log, and metric backends, or an all-in-one image.

## Impact on related PRDs
- `PRD-product-coach-v4-observability-01` (`READY`):
  - adding `project_id` and `recorded_by` extends `telemetry_event.v1`
    additively;
  - if `Q-OBX-006` chooses per-agent-instance files, or `Q-OBX-012` fixes the ID
    format, its storage layout or schema changes. It must then be refined, which
    may move it back to `TO REFINE`, rather than being modified by this PRD.
- `PRD-product-coach-v4-agent-roster-01` (`QA`): no change.
  `record-telemetry` stays cross-cutting for every agent (`CL-ROS-001`,
  confirmed).
- `PRD-product-coach-v4-interaction-modes-01` (`READY`): telemetry writes stay
  allowed in every mode (operational writes, `workflows/README.md`), including
  `plan`-only agents such as `A8`.

## PID requirement changes
Synced by `A2` at closure (`W7`):
- Scope excluded: the item "Remote or exported observability (e.g. OpenTelemetry
  collectors, dashboards)" becomes "Remote, shared, or multi-user observability
  services and authentication".
- Scope included: add "Optional local observability service (OpenTelemetry
  Collector + Grafana) shared by all local projects".
- Observability section: replace "without committing to it in v4" with a
  reference to the optional local export, and add the real-time and
  per-agent recording rules.
- New FRs: per-agent real-time recording (`OBX-001`, `OBX-002`), `project_id`
  on every event (`OBX-004`), optional local central service (`OBX-005`,
  `OBX-006`).
- `FR-026` clarified: telemetry stays on the local machine. A local service may
  aggregate projects.
- PRD breakdown: add this PRD after `PRD-product-coach-v4-observability-01`.

## Risks
- `R-OBX-001` Real-time writes add tool calls and tokens per step. Mitigation:
  minimal event set (`OBX-011`). Measure the overhead with `report`.
- `R-OBX-002` Docker volume mounts per project complicate registration.
  Mitigation: one registry and a regenerated Compose override (`Q-OBX-004`).
- `R-OBX-003` The dashboards drift from `report`. Mitigation: `AC-OBX-004` on a
  shared fixture.
- `R-OBX-004` An agent forgets an event or writes it late. Mitigation:
  `validate` checks span completeness and `recorded_by`. The dashboards show
  open spans.

## Open questions
- `Q-OBX-001` Ingestion mechanism. Options:
  - (a) Collector `filelog` receiver plus transformations. Events become logs;
    converting them into spans is not standard.
  - (b) A small stdlib exporter that tails the files and sends OTLP/HTTP JSON
    (spans, span events, metrics) to the collector, running as a container in
    the stack.
  - Proposal: (b). Decided by `A4` in `W4`.
- `Q-OBX-002` Backends. Options:
  - an all-in-one image (for example Grafana `otel-lgtm`);
  - separate pinned images (Collector, Tempo, Loki, Prometheus, Grafana).
  - Proposal: separate pinned images for reproducibility. Decided in `W4`.
- `Q-OBX-003` Source and format of `project_id`. Proposal:
  `telemetry.project_id` in `.productcoach/config.yaml`. The default is the
  kebab-case name of the project root folder, and `A1` warns once when it is
  derived rather than set.
- `Q-OBX-004` Project registration, because Docker needs a volume mount per
  project. Proposal: a user-level registry (`~/.productcoach/observability/projects.yaml`)
  managed by `tools/observability.py register`, which regenerates a Compose
  override with read-only mounts.
- `Q-OBX-005` Real time versus `pending_events`. When the harness blocks a
  write, the event is persisted later by another agent. Proposal: accept this
  as the only exception. The event keeps its original `ts` and `actor_id`;
  `recorded_by` is the persisting agent.
- `Q-OBX-006` Concurrent appends. Options:
  - a shared `events.jsonl` with single-write line appends;
  - one file per agent instance (`events/<actor_id>-<span_id>.jsonl`).
  - Proposal: one file per agent instance, to rule out interleaving. This
    changes the storage layout of `PRD-product-coach-v4-observability-01`.
- `Q-OBX-007` Latency target for "real time" in the dashboards. Proposal: at most
  10 seconds from write to visibility.
- `Q-OBX-008` Recording cost: should real-time recording keep exactly the
  `OBS-002`/`OBS-003` event set, with no heartbeats? Proposal: yes.
- `Q-OBX-009` Retention in the service backends. Proposal: 30 days. The files
  are permanent, so older data can be ingested again.
- `Q-OBX-010` Release placement. Proposal: v4 minor (`4.1.0`), after
  `PRD-product-coach-v4-observability-01` is `DONE`.
- `Q-OBX-011` Location of the stack in the source (`services/observability/`)
  and its exclusion from harness `dist/` projections. Proposal: accept.
- `Q-OBX-012` Format of trace and span IDs, which must be unique across
  projects. Proposal: W3C/OpenTelemetry random hex (16-byte trace, 8-byte span),
  generated by the agent that opens the trace or span.

## References and traceability
- PID: Observability section, Scope excluded, `FR-024`, `FR-026`, `FR-029`,
  `FR-040`, `NFR-007`.
- Related PRDs: `PRD-product-coach-v4-observability-01` (`Q-OBS-001`, `OBS-002`,
  `OBS-003`, `OBS-007`, `OBS-008`), `PRD-product-coach-v4-agent-roster-01`
  (`CL-ROS-001`).
- Source: stakeholder conversation on 2026-11-19 (`SD-OBX-001`..`SD-OBX-006`).

## Readiness committee (W3)
- Not started. Next step: `W2` refinement by `A2` with `A3` (visual slice) and
  `A4` (feasibility, `Q-OBX-001`, `Q-OBX-002`, `Q-OBX-006`). Then
  `DRAFT -> TO REFINE`.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-observability-export-01`
