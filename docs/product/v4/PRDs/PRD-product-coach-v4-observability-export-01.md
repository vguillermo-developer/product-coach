# PRD - Product Coach v4 Observability Export (01)

## Metadata
- id: `PRD-product-coach-v4-observability-export-01`
- slug: `product-coach-v4-observability-export`
- sequence: `01`
- state: `READY`
- owner: `product-coach`
- date: `2026-11-19`
- refined: `2026-12-09`
- pid_ref: `docs/product/v4/PID.md@55805dff03b81bf09fdaf7edb333ac31b4123c78`
- pid_ref_history: []
- previous_baseline_label: `docs/product/v4/PID.md@2026-11-19-ready` (replaced during refinement; not a git pin)
- coverage_delta: `partial` (`FR-024`, `FR-026`, `FR-029`, `FR-040`, `FR-045`, `FR-067`, `NFR-007`, Observability, Scope excluded, Harness portability)
- depends_on: `PRD-product-coach-v4-observability-01`, `PRD-product-coach-v4-agent-roster-01`, `PRD-product-coach-v4-interaction-modes-01`, `PRD-product-coach-v4-harness-adapters-01`
- visual_slice: `true` (Grafana dashboards are a user-visible surface)
- scope_freeze_status: `frozen` (stakeholder-defined scope consolidated for the requested Readiness review, `2026-12-09`; no implementation authorization)
- implementation pre-authorization: not granted

## Summary
Provide reliable, structured information for the stakeholder to inspect Product
Coach's efficiency as an agent harness and assess improvements manually.
One local Docker Compose deployment with Grafana and persistent storage serves
all local projects and supported harnesses. Its definition and state belong to
`~/.productcoach/observability/`, not to a consumer project or a particular
harness installation.

Product Coach checks the service and attempts startup during ordinary
invocations. Harness integrations and recording helpers deliver metadata directly
to the stack's ingestion endpoint, without a dedicated host transport service.
Delivery is incremental, not subject to a real-time deadline. Work continues when
Docker, the dashboard, or delivery is unavailable; durable local metadata permits
later retry. Existing project JSONL telemetry and `validate|report` remain
supported; this PRD does not erase their historical records.

The supplied dashboard combines process/results, native token consumption,
context and handoff sizes, context lifecycle, timings, call counts, and Product
Coach version. No prompt, response, context, or handoff content is retained or
exported as observability data. The stakeholder owns evaluation and improvement.

## Stakeholder decisions (2026-11-19; superseded parts retained for traceability)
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

## Dashboard requirement confirmed during refinement (2026-12-09)
- `SD-OBX-007` Grafana must ship with a preconfigured evaluation dashboard,
  usable on first access without building queries or panels. It presents the
  local cross-project data from multiple angles: process and results, token
  consumption, context and handoff sizes, context reuse or recreation, and
  historical trends by Product Coach version.
- This addition is a requirement, not evidence of an implemented dashboard.

## Consolidated stakeholder decisions (2026-12-09)
- `SD-OBX-008` The outcome is visibility into Product Coach's efficiency, not
  automated evaluation, improvement proposals, or causal attribution.
- `SD-OBX-009` Use one common home directory,
  `~/.productcoach/observability/`, shared across projects and Codex, Copilot CLI,
  and OpenCode installations in the local user's environment.
- `SD-OBX-010` Check and attempt startup when Product Coach is invoked; do not
  wait for Grafana before working. Without Docker or after service/delivery
  failure, continue with local recording. Acknowledgment of a warning is
  persisted globally so that the same acknowledged condition is not repeated
  across future sessions or projects. Status remains inspectable.
- `SD-OBX-011` Fix token capture through native harness integrations instead of
  relying on the model to supply its own usage. Keep source, coverage, and
  attribution limitations visible.
- `SD-OBX-012` Measure both context size received by each step and handoff payload
  size, plus context reuse/recreation metadata. Prefer native sizes; use
  explicitly identified estimates when native sizes are unavailable.
- `SD-OBX-013` Record the version of Product Coach actually executing, with its
  source commit when available. A new release/versioning policy is out of scope.
- `SD-OBX-014` Collect metadata and sizes only, not conversation or transferred
  content.
- `SD-OBX-015` Include step/request durations and model/tool call counts.
  Distinguish human wait from active work when observable.
- `SD-OBX-016` Installation offers assisted setup of Product Coach's own native
  hooks/plugins, showing changes and obtaining approval per harness. Preserve
  providers, credentials, permissions, and unrelated configuration.
- `SD-OBX-017` Keep historical data queryable without automatic purging.
- `SD-OBX-018` No enforced real-time latency. Capture and deliver incrementally
  at ordinary operation/request/prompt boundaries. Prefer direct local API
  delivery, with local fallback, and no separate host transport daemon.
- `SD-OBX-019` Rely on the installed Docker/Compose environment; do not add an
  operating-system test matrix. Verify the container stack and the harness
  integration contracts, not assumed equivalence of their APIs.
- `SD-OBX-020` Provide optional import of compatible historical metadata, without
  inventing missing tokens, contexts, or versions and without importing content.

## Decision supersedes
- `decision-supersedes`:
  - `supersedes_decision_id`: `Q-OBS-001` of
    `PRD-product-coach-v4-observability-01` (no cross-project aggregation in
    v4), and PID Scope excluded "Remote or exported observability (e.g.
    OpenTelemetry collectors, dashboards)".
  - `new_evidence_refs`: `SD-OBX-004`, `SD-OBX-005`, `SD-OBX-006`.
  - `impact_assessment`: add local cross-project observability while preserving
    existing JSONL/report compatibility. The accepted observability PRD remains
    immutable; new behavior and PID changes belong here. No cloud export.
- `decision-supersedes`:
  - `supersedes_decision_id`: `SD-OBX-002`, the file-only/no-network restriction
    of `SD-OBX-004`, and the tentative 10-second target of `Q-OBX-007`.
  - `new_evidence_refs`: `SD-OBX-010`, `SD-OBX-011`, `SD-OBX-018`.
  - `impact_assessment`: remove per-event synchronous-before-next-action and
    real-time delivery obligations; allow native capture and direct delivery to
    the local ingestion endpoint. Local buffering covers downtime; there is no
    host transport daemon and no remote export.
- `decision-supersedes`:
  - `supersedes_decision_id`: the agent-only physical-write interpretation of
    `SD-OBX-001`.
  - `new_evidence_refs`: `SD-OBX-011`, `SD-OBX-016`, `SD-OBX-018`.
  - `impact_assessment`: semantic events remain attributable to their producing
    actors, never invented by Product Coach (`A1`) on another actor's behalf.
    Native observers/helpers may physically record usage and lifecycle metadata;
    recorder identity is separate from semantic actor identity.
- `decision-supersedes`:
  - `supersedes_decision_id`: tentative retention/release-placement/location
    proposals `Q-OBX-009`, `Q-OBX-010`, `Q-OBX-011`.
  - `new_evidence_refs`: `SD-OBX-009`, `SD-OBX-013`, `SD-OBX-017`.
  - `impact_assessment`: no automatic retention purge or mandated `4.1.0`
    release; distribute the service with Product Coach's package and manage its
    installed state in the common home directory. Source layout remains a
    technical choice, distinct from installed location.

## Change goal
- Inspect process, quality, consumption, and context behavior across local
  projects without manually assembling reports or dashboards.
- Locate repeated communication, context recreation, retries, and auxiliary
  work; compare historical measures by Product Coach version, harness, and model.
- Make measurement gaps explicit so incomplete data cannot look like savings.
- Keep collection lightweight and non-blocking, with no model call solely to
  calculate or transport metrics.

## Current gap
- Existing telemetry/reporting is project-local, without a supplied global
  dashboard or automatic service lifecycle.
- `tools/telemetry.py` validates supplied token counts but does not collect native
  usage or implement the skill's `char_div_4` estimate. With reusable context,
  missing step-end counts become `unavailable`.
- Native session/model-step counters are not automatically correlated with
  Product Coach workflow steps. Shared aggregate totals cannot establish exact
  actor attribution.
- Version provenance, context sizes/lifecycle, and request/tool counts are not
  defined as an integrated measurement contract.

## Scope included
### Capture and delivery
- Preserve actor-owned semantic step/handoff/rejection/decision events and
  `pending_events`. Native integrations collect objective usage/lifecycle
  metadata without asking a model to estimate its own consumption.
- Capture and send as ordinary operations complete, including request, step,
  handoff, and prompt-completion boundaries as supported by each harness.
  Collection fills the history incrementally, not only at PRD closure.
- Prefer direct delivery to the local stack's ingestion API, not Grafana's
  dashboard-management API. OpenTelemetry remains the interchange standard.
  A receiver inside the Docker stack is allowed; a separate host transport
  service is not required or introduced.
- Failed or offline delivery retains durable local metadata for later retry at
  subsequent invocations/boundaries or explicit synchronization. No daemon is
  needed to drain the queue, and no background-delivery guarantee is made when
  no invocation is running. Retries are bounded and respect harness permissions.
- Replayed records are idempotent. Explicitly identify source, recorder,
  producing actor when known, timestamps, and delivery/correlation status.
  Never replace unknown identity or usage with invented values.
- Existing JSONL recording and deterministic `validate|report` remain supported;
  agreement with Grafana applies to equivalent metrics over the same records.
  The durable format and retry acknowledgment contract are defined below.

### Project identity
- `project_id`: a stable identifier of the target project, resolved from
  existing explicit configuration when supplied, with automatic stable identity
  otherwise. Different projects with the same folder name must not collide.
- Associate new Product Coach invocations automatically; do not require manual
  project registration or directory scanning of unrelated projects. Scope is
  Product Coach activity, not every session in the host harness.
- Preserve project association across supported moves/worktrees and distinguish
  identical `work_id` values in different projects. Identity and continuity rules
  are defined below; unknown continuity must remain explicit.

### Local central service
- One shared stack, packaged with Product Coach, installs its definition and
  persistent observability state under `~/.productcoach/observability/`.
  Harness-specific integrations use that stack, not separate deployments.
- Required user-visible components are Grafana and persistent storage. Backend
  topology and any internal OpenTelemetry receiver are technical decisions.
- Docker/Compose is required for the central service, not for Product Coach
  work. Use the existing local Docker environment; do not install Docker,
  change its context, or run an operating-system test campaign.
- Check service health and attempt startup once per ordinary invocation, not
  once per subagent/event. Concurrent invocations must not start duplicate
  stacks or overwrite shared state. Work need not wait for readiness.
- If Docker is missing, inaccessible, or the service fails, continue with local
  metadata. Persist acknowledgment of the warning in common global state;
  do not repeat the same acknowledged warning. Operational status must still
  expose degraded capture and pending data. Harness permission prompts are
  separate and cannot be suppressed by this acknowledgment.
- Ports are local-loopback only (`127.0.0.1`); no remote Docker deployment or
  cloud telemetry destination is introduced. Transport must respect each
  harness's actual TLS/endpoint requirements, not disable certificate checks.
- Metadata history has no automatic purge and survives stack restarts and
  removal of a source project after ingestion. Storage growth and failures
  must be visible. Backends must not silently apply a shorter default retention.

### Native tokens and attribution
- Cover OpenCode, Codex, and Copilot CLI with assisted setup of Product Coach's
  own integration components. Show configuration changes and obtain approval;
  preserve unrelated plugins/hooks, providers, credentials, and permissions.
  A declined/unsupported integration is visible degradation, not a work blocker.
- Prefer provider/harness-reported per-request usage. Distinguish input, output,
  cache read/write, and reasoning according to each source's accounting
  semantics; do not add component counts to totals that already include them.
- Capture subagent and auxiliary usage, including compaction when exposed.
  Deduplicate native records and do not sum both parent aggregate totals and
  the child requests contributing to them.
- Correlate native session/request/context identifiers with project, work,
  workflow/step, and actor where evidence supports it. A native model step is
  not automatically a Product Coach workflow step.
- If attribution is only known at session/work level, keep that measurement at
  its known level. Do not assign the whole value to multiple roles or difference
  shared aggregates to manufacture precise per-step usage.
- Token consumption, context size, and handoff payload size are different
  measures. A tokenizer applied to visible text is not proof of actual model
  consumption. Local size estimation records method/model/tokenizer provenance;
  source gaps, partial coverage, and native/estimated/unavailable values remain
  distinct. No counts are fabricated to eliminate `unavailable`.
- Capability and verification evidence is per harness/API/provider combination,
  not an operating-system matrix or a claim that every provider reports all
  categories.

### Contexts, versions, timings, and calls
- Measure context received by each workflow step and transferred handoff
  payloads separately. Lifecycle metadata identifies actual context creation,
  reuse/resumption, recreation, and compaction when observable.
- A logical role/context-pack switch is not proof that a native session was
  recreated. Missing lifecycle evidence is unknown, not inferred reuse.
- Identify the version and available source commit of the Product Coach runtime
  actually executing, not the consumer project's current git commit. Preserve
  unknown provenance and legacy role-identity contracts instead of relabeling
  historical data as current.
- Record step/request elapsed durations and model/tool call counts from
  observable boundaries. Human wait, active work, concurrency, retries, and
  auxiliary work are distinguished where sources permit; unavailable breakdowns
  are not presented as measured active time.
- The following measurement/delivery contract fixes schema boundaries, formulas,
  provenance, and source limitations. Backend/package choices remain in
  Technical Design & Planning (`W4`).

### Preconfigured evaluation dashboard
- The stack provisions at least one ready-to-use dashboard and its data sources
  automatically. Custom dashboard authoring is not a prerequisite for observing
  Product Coach.
- Its default view aggregates the automatically associated local projects, with historical
  trends and breakdowns by project and Product Coach version.
- The dashboard provides these analysis views, as sections or linked views:
  - **Process and results:** workflow/step and actor activity, handoffs,
    iterations, rejections, escapes, first-pass acceptance, corrections, and
    rework.
  - **Token consumption:** usage by project, work item, workflow/step, actor,
    harness, model/profile, and Product Coach version. Input, output, cache,
    and reasoning are distinguished when available, without counting overlapping
    categories twice.
  - **Contexts and communication:** context size received by each step,
    handoff payload size and handoff counts between actors/workflows, and
    observed context reuse versus recreation. Sizes and lifecycle information
    carry their measurement source and availability.
  - **Time and calls:** step/request durations, model/tool call counts, retries,
    and auxiliary work, separating human wait when observable.
  - **Historical comparison:** the same process, result, token, and context
    measures over selectable time ranges and grouped by Product Coach version;
    no automatic causal attribution.
  - **Measurement coverage:** native, estimated, partial, and unavailable
    measurements, with missing-data reasons when known.
- Filters include time range, project, `work_id`, workflow/step, actor, harness,
  model/profile, and Product Coach version. Detailed rows and views retain the
  matching work/context identifiers without using them as metric labels.
- No-data and unavailable states are explicit, not displayed as zero usage.
  The dashboard does not display or require stored prompt, context, or handoff
  content.
- Default views expose data freshness and backlog/coverage state, without a
  real-time SLA. Graphs show observed relationships, not presumed communication
  between independently executing actors.
- Presentation baseline: global overview, followed by six provisioned
  perspectives (process/results, tokens, contexts/handoffs, time/calls,
  history/versions, coverage/status), with linked work/step/trace detail and
  native Grafana controls. Preserve filters and range when navigating back.
- Initially show the last 30 days, with an explicit effective range/time zone
  and access to all ingested history. This is a query default, not retention.
  Automatic dashboard refresh is off by default; manual refresh only queries
  stored data, never starts a host synchronization job.
- Operational status shows its observation time and known scope separately from
  analysis range. An unreachable Grafana cannot display its own outage: local
  Product Coach status/fallback remains the source for that condition.
- Present descriptive gate rejection/escape measures, not the legacy
  `not_filtering` verdict, efficiency scores, rankings, or recommendations.
  The existing deterministic report is not rewritten or reinterpreted.

### Tooling
- Commands/helpers for startup, shutdown without data deletion, status,
  explicit pending-data synchronization, assisted integration setup, and optional
  historical import. Exact names are technical choices.
- Historical import accepts supported metadata-only formats, is repeatable
  without duplicates, preserves provenance, and reports unsupported/invalid
  records. No content scanning or reconstruction of missing consumption.

## Scope excluded
- Remote, cloud, multi-machine, or multi-user deployment and access control.
- Capturing non-Product-Coach harness activity or retaining/exporting prompt,
  response, context, handoff, tool-argument, or tool-result content for this
  feature. Transient in-memory inspection solely to compute an authorized size
  is permitted; its output is numeric metadata only.
- Automated evaluation, improvement proposals, experiments, or causal claims.
- A dedicated host service/daemon solely to move telemetry, real-time deadlines,
  or a requirement to keep working until a queue drains.
- Installing Docker, changing credentials/providers/permissions, or registering
  consumer-project skills/tools unrelated to Product Coach's own package.
- Replacing existing JSONL validation/reporting or rewriting closed PRDs.
- Automatic historical purging, event editing/deletion through Grafana,
  alerting/notifications, and monetary billing calculation.
- New semantic-versioning/release policy or an operating-system test matrix.

## Use cases
- `UC-OBX-001` Product Coach is invoked in two projects. Their invocations
  discover the same service, attempt startup as needed, and incrementally
  populate the shared dashboard without manual project registration.
- `UC-OBX-002` The stakeholder compares two model profiles across projects in one
  dashboard.
- `UC-OBX-003` The service is down for a day. Work continues with durable local
  metadata. A later invocation or explicit sync delivers pending records
  idempotently; status shows the backlog until then.
- `UC-OBX-004` A project is worked on without Docker installed. Work does not
  fail or wait for the missing service; metadata stays local.
- `UC-OBX-005` On first access to Grafana, the stakeholder opens the supplied
  dashboard, sees the cross-project overview, and filters or changes analysis
  views to inspect tokens, process, contexts, and historical version trends
  without creating queries or panels.
- `UC-OBX-006` The stakeholder compares versions and inspects a costly step,
  its native calls, context sizes, handoffs, and context lifecycle, seeing which
  values are native, estimated, partial, or unattributed.
- `UC-OBX-007` Docker is unavailable on another computer. After acknowledgment,
  future sessions/projects do not repeat the same warning and work continues.
- `UC-OBX-008` The stakeholder optionally imports old compatible metadata;
  missing token/context/version values remain visibly unknown.

## Requirements
- `OBX-001` Semantic process events retain their producing actor; native
  observers/helpers may record objective usage/lifecycle metadata with separate
  recorder provenance. Preserve `pending_events`; never fabricate another
  actor's decision.
- `OBX-002` Capture/deliver incrementally at supported ordinary boundaries,
  without synchronous per-event or real-time obligations (`SD-OBX-018`).
- `OBX-003` Parallel agents (`A5`/`A7`/`A8` instances) never produce corrupted or
  interleaved lines (`Q-OBX-006`).
- `OBX-004` Records carry stable project identity and source/recorder
  provenance; actor identity may be unknown for native-only records.
- `OBX-005` The Product Coach runtime works without the service. Retain durable
  local metadata during delivery failure and compatibility with existing
  JSONL/`validate|report`.
- `OBX-006` One local deployment serves all projects. Every service port is bound
  to `127.0.0.1` only.
- `OBX-007` Acknowledged stored records survive restart, and retried/imported
  records do not duplicate observations. Missing source data and delivery
  failures remain detectable rather than implying universal losslessness.
- `OBX-008` Events map to OpenTelemetry spans, span events or logs, and metrics.
  Metric labels exclude high-cardinality IDs. Trace and span IDs are unique
  across projects (`Q-OBX-012`).
- `OBX-009` Provisioned dashboards cover every `OBS-007` metric, with filters by
  project, `work_id`, workflow, harness, and model profile. Coverage is
  descriptive: show the rejection and escape measures underlying the legacy
  gate-filtering indicator, not its automatic `not_filtering` verdict.
- `OBX-010` Dashboard and deterministic reporting agree for equivalent measures
  over the same records. New measures have explicit shared definitions; do not
  compare a native global total with an incomplete legacy per-step total.
  Excluding the legacy diagnostic verdict from the dashboard does not change
  report compatibility or authorize automated evaluation.
- `OBX-011` Keep recording lightweight under `NFR-007`: no additional model call
  to measure/transport telemetry, mandatory heartbeat, or host transport daemon.
  Native usage/context/call metadata extends the previous event contract.
- `OBX-012` Third-party images (collector, Grafana, backends) go through
  `evaluate-dependency` in `W4` and are pinned by version.
- `OBX-013` Normalize native metadata into a common contract while documenting
  source-specific fields/limitations in each adapter; no single harness's paths
  or accounting conventions are assumed universal.
- `OBX-014` Grafana includes the preconfigured evaluation dashboard described in
  Scope included. Dashboard and data-source provisioning requires no manual
  query/panel authoring and provides cross-project overview, process/results,
  tokens, contexts/communication, time/calls, historical version comparison, and
  measurement coverage using metadata and sizes only (`SD-OBX-007`).
- `OBX-015` Package the common service definition/state at
  `~/.productcoach/observability/`, shared by all supported harness installations.
- `OBX-016` Automatically associate Product Coach invocations with projects;
  same-name project folders and repeated work IDs must not conflate their data.
- `OBX-017` Check/attempt startup without blocking work or racing concurrent
  invocations into duplicate deployments. Respect all existing harness blocks.
- `OBX-018` Persist local fallback data and global warning acknowledgment;
  expose failures/backlog in status and retry at later ordinary boundaries or
  explicit sync, not through an extra host daemon.
- `OBX-019` Offer approved assisted setup of Product Coach's own native
  integrations for OpenCode, Codex, and Copilot CLI, preserving unrelated
  configuration, providers, credentials, and permissions.
- `OBX-020` Collect native token usage, cache/reasoning breakdowns, and
  auxiliary/subagent consumption when available, without double counting.
- `OBX-021` Correlate native measurements only at evidenced attribution
  granularity; retain coarser/unattributed usage and source/coverage flags.
- `OBX-022` Measure context and handoff sizes separately and record evidenced
  native context lifecycle, not just logical role changes.
- `OBX-023` Record executing Product Coach version/available source commit and
  preserve historical provenance and identity semantics.
- `OBX-024` Include step/request durations and model/tool call counts, with
  observable wait/retry/auxiliary distinctions and explicit missing breakdowns.
- `OBX-025` Do not automatically purge stored historical data, including after
  a source project is removed; expose storage growth/failure.
- `OBX-026` Provide optional, validated, idempotent historical metadata import.
- `OBX-027` Do not collect/store/transmit conversation, context, handoff, or tool
  content as observability records; select allowed metadata before
  persistence/delivery. Computing size transiently in memory does not authorize
  retaining/transmitting that content or content-derived fingerprints.
- `OBX-028` Verify Docker stack and supported native integration contracts
  without introducing an operating-system test matrix.

## Acceptance criteria
- `AC-OBX-001` Two agent instances writing in parallel to the same work item
  produce only valid lines, and `tools/telemetry.py validate` passes.
- `AC-OBX-002` Ordinary capture boundaries from two projects populate the same
  Grafana deployment without manual project registration; project/work filters
  separate same-name folders and identical work IDs.
- `AC-OBX-003` A service outage leaves durable pending metadata and does not
  block work. A later invocation or explicit sync ingests it once; interrupted
  delivery and retry do not duplicate acknowledged records.
- `AC-OBX-004` For equivalent fixture measures, dashboard figures equal
  `report --format json`; added measures have independently specified expected
  values, sources, and aggregation rules.
- `AC-OBX-005` A run without Docker or without the service does not fail or block
  its workflow. Service errors remain visible in status without failing the work.
- `AC-OBX-006` No service port listens on an interface other than `127.0.0.1`.
- `AC-OBX-007` Validation distinguishes producing actor and recorder/source,
  accepts documented native-observer and pending-event paths, and flags invalid
  provenance/correlation rather than inventing an actor.
- `AC-OBX-008` Post-implementation visual review by `A3` approves the dashboards
  (`post_implementation_review_required=true`).
- `AC-OBX-009` A clean stack installation provisions the evaluation dashboard and
  its data sources. With a fixture containing two projects, two Product Coach
  versions, multiple actors, handoffs, and context reuse/recreation metadata,
  every analysis view is usable on first access without editing a query or
  panel. The dashboard remains available after a stack restart.
- `AC-OBX-010` For that fixture, the default overview includes both projects;
  each declared filter selects the expected records and computed figures, and
  historical views distinguish both versions. Native, estimated, partial, and
  unavailable measurements remain distinguishable; missing usage is not shown
  as zero. No prompt, context, or handoff content is needed or displayed.
- `AC-OBX-011` Concurrent invocations reuse a single service under the common
  home root and do not wait for Grafana readiness. Missing/inaccessible Docker,
  startup failure, or a denied action leaves work usable without a bypass.
  An acknowledged warning is not repeated in a new session or another project;
  status still exposes the condition.
- `AC-OBX-012` For each supported harness, verify its approved usage source and
  mapping against a versioned contract and an observed integration run before
  claiming native capture support. Fixtures cover missing usage and declined
  setup. Document the verified harness/provider versions; no OS matrix is needed.
- `AC-OBX-013` Known native request fixtures with cached/reasoning tokens,
  subagents, compaction, parent totals, and duplicate delivery yield the expected
  totals once. Missing correlation retains the known session-level value but
  does not fabricate per-role/step values.
- `AC-OBX-014` Fixtures distinguish measured input context size, transferred
  handoff size, and consumed tokens; native resume/recreation/compaction is
  distinguishable from a same-session logical role change. Estimates carry
  method provenance; unknown lifecycle remains unknown.
- `AC-OBX-015` Timing/call fixtures with retries, overlapping agents, auxiliary
  requests, and an observable human wait produce the specified counts and
  durations. Unobservable wait is not subtracted as if measured.
- `AC-OBX-016` Two executing Product Coach versions/commits remain filterable
  even when the consumer project's git HEAD changes. Legacy unknown provenance
  and role identities are not relabeled as the current runtime.
- `AC-OBX-017` Data older than the former 30-day proposal remains queryable.
  Stack stop/start and deletion of an already-ingested source project do not
  remove history. Storage failure is visible, not reported as successful delivery.
- `AC-OBX-018` Optional import of a supported historical fixture is repeatable
  without duplicates, preserves allowed metadata, unknown-value status, and
  provenance, excludes content/unallowlisted fields, and reports
  invalid/unsupported records safely.
- `AC-OBX-019` Synthetic content markers in prompts, responses, handoffs, and
  tool payloads do not appear in persisted observability records, queued data,
  outgoing observability payloads, or dashboard output.
- `AC-OBX-020` Assisted setup shows its changes, handles decline, and preserves
  unrelated native settings. Delivery uses ordinary helper/hook lifecycle calls
  to the local ingestion endpoint, with no installed host transport daemon and
  no hard real-time acceptance threshold.

## Visual slice
- `visual_slice=true`: the dashboards are the user-visible surface.
- UX (`A3`) runs `review-ui-ux` before readiness
  and again after implementation.
  UX cannot be `n/a` in Readiness (`W3`).
- `ui_review_pack_ref`:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/ui-review-pack.md`.
- `visual_evidence_ref`:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/dashboard-wireframe.md`.
- `visual_evidence_status`: `provided`;
  `visual_evidence_kind=annotated_static_markdown_wireframe`.
  This is proposed structure/navigation/semantics, not an implemented dashboard,
  screenshot, runtime accessibility check, or observed native integration.
- UX (`A3`) Definition & Refinement (`W2`) verdict:
  `ui-ready-for-solutioning`; `execution_mode=subagent`,
  `independence=not_required`. Readiness voting still follows consolidation of
  the technical/metric contracts; no UX vote is implied by the proposal.
- `post_implementation_review_required=true`.
  Pre-implementation technical fit and post-implementation visual review remain
  mandatory. Browser/E2E automation is not authorized by this proposal.

### Visual acceptance criteria
The following criteria adopt UX (`A3`)'s proposed `UX-01..16`, respectively,
as canonical acceptance criteria here. All are future checks, not test results.

| ID | Criterion |
|---|---|
| `AC-OBX-021` | First access with two projects/two versions shows the global overview and six perspectives with provisioned data sources; no query/panel authoring or mandatory Explore use. |
| `AC-OBX-022` | Initial range is the last 30 days, with visible zone/effective scope. Selecting all history or an absolute range reaches older ingested data without import/purge. Navigation preserves filters; reset states the restored scope. |
| `AC-OBX-023` | Applicable time/project/work/workflow/step/actor/harness/model/profile/runtime version/available commit filters select the correct records. Same-name projects remain distinct; unknown/legacy provenance remains selectable where present. A measure that cannot honor a dimension visibly states not-applicable instead of silently ignoring the filter. |
| `AC-OBX-024` | Figures expose units, population, source, coverage, and formula; rates show n/N. Empty denominators are not applicable, not zero. Escapes per originating run are not capped or mislabeled as a probability. |
| `AC-OBX-025` | Source, completeness, and attribution are independent dimensions: native can also be partial and unattributed. Reasons remain visible. Missing observations/empty populations are not zero; zero requires evidence and a supporting source contract. |
| `AC-OBX-026` | Overlapping input/cache and output/reasoning components, parent totals, and child requests do not double count. Coarse usage is not repeated or allocated to roles; filtering explains excluded coarser/unattributed usage. |
| `AC-OBX-027` | Consumed tokens, context received, and handoff payload sizes occupy separate panels/units. Size estimates expose method/tokenizer provenance, not actual consumption. Request sizes are not summed and labeled as one step context. |
| `AC-OBX-028` | Work detail has logical/physical trace tables with IDs and evidenced relationships; no edge inferred from coexistence and no context recreation inferred from a role change. Unknown lifecycle/correlation stays explicit. |
| `AC-OBX-029` | Durations expose observation boundaries and valid n/N; open steps remain separate. Concurrent durations are not summed as wall time; active/human wait needs evidence. Model/tool calls are not inferred from handoff/span counts. |
| `AC-OBX-030` | Historical comparison uses executing Product Coach version/available commit, compatible populations, samples, and coverage. Legacy provenance stays intact; no consumer HEAD substitution, efficiency verdict/ranking/recommendation, or causal improvement claim. Sorting a descriptive numeric table is permitted. |
| `AC-OBX-031` | Query, observed event, ingestion, and operational status times have explicit time bases. Old data/gaps do not imply an SLA failure. Refresh only queries; backlog/storage values show known scope/date or unknown. |
| `AC-OBX-032` | Loading, refresh with old values, empty installation/filter results, panel error, degraded capture, denied/declined integration, disabled, and legacy states are distinct. Errors/storage failure do not masquerade as no activity or delivery success. |
| `AC-OBX-033` | Actor and recorder/source remain separate in details. Synthetic prompt/response/context/handoff/tool-content markers do not appear in details or dashboard error text. |
| `AC-OBX-034` | Native time/filter/navigation/detail controls have labels, visible focus, and keyboard paths without traps. Data/definitions/traces remain available without hover/color/drag alone and have table equivalents. Final theme targets WCAG AA contrast and 24×24 CSS-pixel targets or equivalent spacing; verify rather than assuming native controls comply. |
| `AC-OBX-035` | At 1440×900/1024×768 and narrow 390-pixel reflow/200% zoom, filters, state, and units stay accessible; panels stack and wide tables scroll locally without hiding detail access. This is viewport review, not an OS test matrix or a new mobile app. |
| `AC-OBX-036` | Result panels retain process/quality alongside tokens; handoff acceptance differs from delivery acceptance, with explicit/delegated/unknown bases and correction classes. Cohort range and later-known corrections are explained; report equivalence uses the same records and definitions. |

## Dependency evaluation
- Pending for `A4` in `W4`, with `proposer_engineer` and `qa_security`. The
  candidates are Docker Compose, Grafana, storage/ingestion backends, any internal
  OpenTelemetry Collector, native integration SDKs, and an optional tokenizer.
  Pin adopted dependencies; research does not authorize installation.

## Measurement and delivery contract
This is the canonical definition adopted from Tech Lead (`A4`)'s
`.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/readiness-technical-definition.md`
and UX (`A3`)'s proposal. The PRD governs any difference from those temporary
inputs. These are interface/measurement requirements, not implemented features,
observed native conformance, or dependency adoption.

### Observation schema, provenance, and privacy
- Keep strict existing `telemetry_event.v1` unchanged for its existing callers.
  Add a separate, versioned `pc_observation.v1` envelope for
  `semantic_projection`, `usage`, `context`, `lifecycle`, `call`, `correlation`,
  and `capture_status`. Add an explicitly selected extended report contract;
  preserve the default legacy report and its formulas.
- Required observation metadata: schema/record ID, observed/source timestamps
  and time basis, invocation ID, project ID or explicit unresolved identity,
  source kind/version/instance, recorder identity/version, attribution scope,
  privacy contract, and per-measure availability/coverage. Measurement revisions
  identify the original measurement and source sequence/revision.
- Optional known dimensions include work/workflow/step execution, native
  session/thread/request/attempt/agent/context IDs, logical PC context, trace/span
  links, original actor/role-identity contract, runtime provenance, model/profile.
  Unknown native actor is valid; semantic decisions still require their actor.
- Allowlist only bounded identities, numeric counts/sizes/times, documented
  enum states/reason codes, and semantic fields required by the dictionary.
  Select these before persistence/transmission. No arbitrary metadata bags,
  native bodies, prompts, responses, handoff/context/tool content, summaries,
  descriptions, snippets, raw errors/stacks, URLs/headers, credentials, account
  identifiers, native paths, branch names, or content hashes/fingerprints.
  Deduplication hashes cover allowed metadata only.
- Validate identifiers; unknown custom identifiers may use registered opaque
  IDs instead of arbitrary content-like names. Necessary project paths remain
  in the private local registry, not indexed observation attributes. Failed
  validation reports safe reason/schema-path/count information, not payload text.
- In-memory UTF-8/size calculation is allowed without retaining its input.
  A native context API returning labels/fragments must be filtered immediately;
  its raw response must not enter logs, queue, storage, or diagnostics.
- OTLP logs carry canonical observations; known completed intervals may project
  to spans, semantic facts to span events, and aggregates to metrics. Projections
  are not additional observations. Persist a namespace mapping from legacy IDs
  to valid nonzero OTLP 32/16-hex trace/span IDs; preserve logical IDs separately.
  Native traces may be linked without inventing causal parentage.
- Group historical actors by original `role_identity_contract` and `actor_id`:
  v1 Frontend=A7/QA=A6, v2 Frontend=A6/QA=A7; unknown contract is undetermined.
  Resolve from explicit installation/import provenance, never date or current IDs.

### Native sources and accounting
Sources below were researched on `2026-12-09`. Source/API documentation is not
proof that a particular installed release/provider exposes every field.

| Source | Capture and identity contract | Normalization / limitation |
|---|---|---|
| OpenCode V2 public events/plugin API | Pair `session.step.started/ended/failed` by session/message IDs; use durable event identity. Include distinct auxiliary `session.usage.recorded` deltas, not additive `session.usage.updated` aggregates. Observe context creation/fork/compaction through evidenced APIs. | At researched V2 source, `input`, `output`, `reasoning`, `cache.read/write` are disjoint counters: I=input+cache.read+cache.write; O=output+reasoning; T=I+O. Basis is `harness_normalized_context_adjustable`, not asserted raw billing consumption. Defaulted zeros and context-based rescaling require source qualification. |
| Codex local model-request hooks | `PostModelRequest` carries nullable usage/status; feature-detect request/thread/generation/attempt IDs and `kind` against the installed release. Prefer source-instance/thread/request/attempt keys when present. Respect native hook trust; unstable transcripts are not the interface. | Responses accounting uses inclusive I=input_tokens, O=output_tokens, reported T=total_tokens. Cache/reasoning are components, not extra tokens. Release docs do not guarantee non-null usage or all fields found in generated main-branch schemas. |
| Copilot CLI-owned extension/events | Approved eager extension joins the existing CLI session and observes typed `assistant.usage`, lifecycle, and model/tool events; use accounting usage ID/API/event identity where exposed. Command hooks alone do not supply native token usage. | Inclusive input includes cache; output includes reasoning. Prefer leaf request observations, not additive `invoke_agent` totals/metrics. Ephemeral usage may be lost before local persistence; aggregate recovery cannot manufacture per-role detail. |

- Each mapping records actual harness/API/observer/provider/model versions and
  `accounting_basis`. Unknown/changed accounting keeps safe counters but no
  invented comparable total. Installed support must be verified before claims
  of native capture (`AC-OBX-012`); missing/declined/blocked sources degrade.
- Preserve source counters and any reported total. Derive a total only when
  inclusion semantics and both operands are known. Flag a source-total mismatch
  rather than silently correcting it. Actual reported zero differs from
  internally defaulted zero, absent usage, and an unavailable source.
- Source (`native|estimated|unavailable`), coverage
  (`complete_for_observed_scope|partial|unknown`), reportedness
  (`reported|harness_normalized_or_defaulted|unknown`), and attribution are
  independent. A native API delivering an estimate does not make it measured
  provider consumption.
- Never add estimated and native consumption for the same request. Extended
  views prefer the native observation while preserving history. Parent totals
  are separate reconciliation observations: never sum them with contributing
  children, even when leaf coverage is incomplete.
- Copilot's native OTLP exporter rejects cleartext HTTP, including localhost.
  The feasible baseline is its approved CLI-owned extension selecting metadata
  in memory and invoking the stdlib helper to persist/send sanitized data.
  This uses the host-injected API, not an SDK replacement session or idle worker.
  Do not enable raw file export, disable TLS checks, or mutate trust stores.
  Any alternative transport must pass Technical Design & Planning (`W4`).

### Correlation and context
- Register PC invocation/session/actor/step bindings explicitly, with effective
  bounds and native cursors/sequence when exposed. Native agent name, temporal
  overlap, or the role selected when usage arrives is not sufficient evidence.
  Late usage follows dispatch-time binding; ambiguity remains coarse/unattributed.
- Scope is registered PC activity and evidenced descendants/auxiliary calls.
  Exclude mixed PC/non-PC aggregates from PC consumption, report the coverage
  gap, and never collect unrelated harness sessions merely to find activity.
- Dedup namespaces source instance and native identity. Without stable native
  IDs, persist a receipt ID once and reuse it on replay; do not claim that this
  detects arbitrary duplicate source callbacks. Source identity limitations are
  visible. Same measurement revisions materialize once; conflicting same-key
  records are rejected, not silently overwritten.
- Native context/session, logical context-pack, and actor are separate.
  Creation needs native creation evidence; resume needs same-ID resume evidence;
  reuse needs native continuity; recreation needs old→new replacement plus
  creation evidence. Fork is a new related context, not necessarily empty.
  Successful compaction changes the observed epoch, not the session identity.
- Entry size is the first applicable pre-dispatch snapshot matched to that step
  and context. Keep request snapshots and labeled first/last/max separately.
  OpenCode's last measured window, Codex request input usage, and Copilot's
  asynchronously sampled currentTokens are not automatically exact entry size.
- Required fallback is in-memory UTF-8 bytes of the accessible PC envelope,
  labeled `pc_pack_subset` when system/history is inaccessible. Optional size
  estimate is ceil(Unicode-codepoints/4), `char_div_4_unicode_v1`, with scope and
  method/model provenance. A compatible tokenizer may be evaluated separately;
  it is not required for native usage or a reason to add Python dependencies.
- Handoff size is bytes of the actual serialized transferred envelope, including
  IDs/references but not dereferenced files. Measure in memory at send; retry
  attempts are separate transfers, replay of the same handoff/attempt is not.
  Do not convert bytes to consumed tokens or count inherited fork history again.
- Resolve executing PC version/source commit/build identity/role contract once
  from the loaded runtime's manifest/package, not the consumer git HEAD.
  Source execution may use bounded read-only lookup in that source tree;
  installed copies use build provenance. Recorder version is separate, and
  late/imported records never inherit the current exporter's runtime identity.

### Metric dictionary and filtering
All figures use valid deduplicated observations and explicit source/identity
bases. Every distribution shows n and missing count; every ratio shows n/N;
empty populations are null/not applicable, not zero. Unknown unobserved activity
does not become an assumed coverage denominator.

| Measure | Fixed definition |
|---|---|
| Steps / iterations | Count distinct step-start execution keys; iteration mean/p50/maximum/distribution over these starts, including unclosed starts, preserving legacy definitions. |
| Handoffs / first-pass acceptance | Receiver-owned results once; accepted sent handoffs at attempt=1 / all sent handoffs at attempt=1. Distinct from delivery acceptance. |
| Rejection / repeated failure | Rejected received / all received handoffs; category counts over rejected sent handoffs; repeated_failure=true on retry handoffs / all sent handoffs with attempt>1. Show missing flags separately. |
| Escapes | Count at last evidenced reclassified origin; escapes / originating step executions may exceed 1. Show descriptive rejection/escape measures, never the legacy automatic gate verdict in this dashboard. |
| W8 / mode / execution health | Preserve recorded route/recommendation/override/freshness counts; mode switches, blocks and mismatches with known-mode denominator; execution distribution and non-independent / independence-required starts under original role identity. Display past recommendation records, not new advice. |
| Model comparison | Applicable measures by actual provider/model and declared profile; requested≠actual / starts with both known in the extended view. Keep the legacy report denominator separately where it differs. |
| Corrections / first-pass delivery | Correction work-item count by class; closed works with neither linked correction nor W7 rejection / closed works, split by explicit/delegated/unknown acceptance basis. |
| Post-DONE defects | Cross-work escapes to closed work + linked avoidable correction work-items; retain components, not a claim of deduplicated unique defects. |
| Tokens per accepted change | Nonoverlapping known own and linked correction-work usage / closed works, with own/class/source subtotals and coverage. Legacy native+estimated step totals remain a separate labeled report-compatible view. |
| Rework tokens | Usage attributable to iteration>1 steps outside correcting work-items + correcting work-item usage by class; do not include an unallocatable coarse value in the precise subtotal or count a correction twice. |
| Request consumption / cache shares | Sum nonoverlapping compatible I/O/T observations; cache read or write / matched known I, reasoning / matched known O, using the same corresponding observation sets. Components are not added again. |
| Context / handoff sizes | Entry/request snapshot and transferred-envelope size as defined above, in bytes/KiB (1024 B) and separately identified token-size estimates/measurements; never one total with consumption. |
| Context lifecycle | Evidenced lifecycle counts; reuse share = reused-or-resumed entries / entries with known reused/resumed/new/recreated state. Unknown and compaction/fork axes remain separate. |
| Duration / concurrency | Seconds from valid paired start/end; same-observer monotonic clock preferred, otherwise qualified UTC difference. Open/missing/negative pairs are not completed durations. Work wall time, union of busy intervals, and summed request-seconds are distinct. |
| Human wait | Union of evidenced open-question/approval intervals intersected with the step. Subtract only with complete wait coverage; otherwise show known-wait and unclassified time, not measured active computation. One actor's wait does not subtract concurrent work elsewhere. |
| Model/tool calls / retries | Count evidenced dispatches/begun executions by success/failed/cancelled/open; blocked proposals are separate. Retry is an additional evidenced dispatch within a generation, not a workflow iteration. Preserve native count_basis when a logical model step hides transport attempts. |
| Auxiliary work | Usage/count/duration by primary/compaction/title/generate/other/unknown with source evidence. A coarse requestCount is not N invented per-request observations. |
| Coverage / freshness / backlog | Known values / observed eligible observations, separately per measure; unknown full universe remains unknown. Show source/ingestion/as-of dates and last known queued count/bytes/oldest age and storage state, not a live global guarantee or SLA. |

- Use median for legacy p50; nearest-rank for newly added percentiles, labeled
  and shared by deterministic extended report and dashboard. Never average
  percentages or means without their underlying compatible populations.
- Activity series use source occurrence time; missing source time uses a visibly
  separate observed-time basis. Result metrics select cohorts by closure time
  and closure-known runtime/basis. Include their later-known linked corrections
  as of query time, even outside the selected closure range, labeling those
  contributions and their own provenance. Historical values may therefore change.
- Actor/step filters include only evidenced attribution and explain excluded
  coarser usage. Result/cohort panels expose their applicable dimensions; if a
  selected dimension cannot apply, show not-applicable rather than silently
  ignoring it or inventing a closure actor/model.
- Version comparison groups measurements by their actual runtime provenance;
  closure-cohort measures identify closure provenance and separately expose
  usage/correction provenance when versions differ. Unknown/mixed remains
  explicit; no causal claim or efficiency verdict is computed.

### Common root, identity, and bounded delivery
- The future installed common root is `~/.productcoach/observability/`; its
  registry owns installation/instance ID, definition version, exact local
  endpoint/ports, approved integration revisions, warning acknowledgments,
  project aliases, and delivery status. Validate local state and write atomically.
  This defines consumer behavior, not permission to install this working copy.
- Approved setup shows target paths/diffs and preserves unrelated native
  settings/OTel destinations. Native trust and managed restrictions still apply.
  Record consent per harness/integration revision; conflicts or stale trust
  degrade, never overwrite or bypass.
- Fixed Compose project identity and a bounded shared startup lease prevent
  duplicate deployments. Ordinary invocations check/attempt approved startup
  once; subagents reuse invocation state. No readiness wait, image pull/build,
  Docker installation/context change, or upgrade during ordinary work.
- Contract default budgets: health/connect ≤250 ms, inline helper ≤2 s with one
  network attempt ≤1 s; startup is off the work-critical path, bounded to 10 s.
  Honor tighter native shutdown budgets. These bound overhead, not data freshness.
  Initial approved setup handles required images and packaging.
- Persist warning acknowledgment by stable condition code/contract, independent
  of project/session/stack version. The same acknowledged condition stays quiet
  after recurrence; status still updates. A materially different condition may
  be reported separately; native permission prompts remain untouched.
- Project identity: valid explicit existing ID, then durable local identity
  marker/registry association, otherwise generated UUID. Names, remotes, and HEAD
  are not identities. Conflicting explicit IDs/aliases outside known continuity
  are surfaced for resolution, not silently merged.
- A private `.productcoach/project-identity.json` marker may be written as
  operational metadata when permitted, without editing project config. Linked
  worktrees share project identity via registered git-common directory, with
  distinct checkout/invocation IDs. Non-git projects use marker/registry.
- Same-filesystem continuity or retained marker with old location absent
  supports moves. Separate live clones/copied markers do not silently merge;
  ambiguous/inaccessible continuity stays provisional. Denied persistence yields
  an explicitly unresolved invocation identity and allowed local fallback,
  never one common ID for all unknown projects.
- Preserve current locked/fsynced semantic JSONL recording. Persist sanitized
  native observations with stable IDs before attempting delivery, in a common
  local ledger or permitted project-local fallback. Status records known pending
  locations; do not scan unrelated projects. Keep ingested history independently.
- Helper → loopback receiver inside Docker → durable observation store → Grafana.
  Use OTLP/HTTP JSON `POST /v1/logs`; never Grafana's management API or Prometheus
  push. A bounded `GET /healthz` returns instance ID, contract/schema support,
  ingestion path, and persistent-ready status. Verify expected instance and
  exact loopback endpoint; reject redirects or unrelated port occupants.
- A full-success HTTP 200 response acknowledges only an atomic durable commit
  of the whole batch and dedup index, not intermediate in-memory/Collector
  acceptance. Same ID/same allowed metadata is replay; conflicting same-ID data
  is an explicit validation failure. Persist local acknowledgment before moving
  a cursor. Lost acknowledgment safely replays after restart.
- Default batches: at most 100 records or 256 KiB uncompressed. Validate before
  commit; no partial acceptance by this receiver. A larger singleton is retained
  as visibly blocked, not dropped. Unexpected OTLP partialSuccess is uncertain
  delivery, not a full ack or a blindly retried batch.
- Timeouts/disconnects and HTTP 408/429/502/503/504 remain pending; persist
  backoff/jitter (about 1 s initially, cap 5 min, honor Retry-After) for later
  ordinary boundaries. Do not sleep/poll or create a host delivery service.
  Permanent schema/conflict/contract/permission failures retain safe records and
  stop unchanged automatic retries until explicit repair.
- One bounded batch per ordinary drain boundary; coordinate shared cursors with
  ≤100 ms lock wait before deferring. Explicit sync has a finite caller budget
  (default 30 s) and reports remainder. Exit need not drain the queue.
- Durability covers acknowledged records across ordinary restart on healthy
  persistent storage, not disaster recovery. Native omission, observer kill
  before persistence, pre-commit disk failure, or removal of un-ingested source
  data may lose observations; expose gaps where evidence permits.
- No historical TTL or silent backend expiry. Storage growth/failure remains
  visible. Lossless internal journal compaction is allowed, not data purging.

### Historical import and verification boundary
- Minimum supported import is explicit-path `telemetry_event.v1` JSONL and this
  feature's versioned `pc_observation.v1` JSONL/OTLP representation, with known
  import mapping. No native transcripts, v3 archives, Markdown token tables,
  recursive discovery, or content reconstruction.
- Preserve allowed original metadata/IDs/provenance and unknown values; resolve
  role semantics only from known historical contracts. Drop/count unallowlisted
  fields without logging their values. Do not mutate sources or run old tools.
- `(project_id,work_id,event_id)` deduplicates legacy import/live projection;
  native keys retain their source namespace. Return accepted/duplicate/invalid/
  unsupported/dropped-field/unresolved-provenance counts and source line numbers,
  no raw lines. Valid independent records can import despite invalid neighbors,
  while each accepted batch remains atomic.
- Deterministic fixtures cover all acceptance criteria, including mixed PC/non-PC
  scopes, source/defaulted zero, late revisions, copied/moved/worktree identities,
  actor-contract history, concurrent waits, failed requests, auxiliary costs,
  lost acknowledgments, full/read-only storage, partial responses, and privacy
  markers in queue/network/dashboard/error paths.
- Final backend/receiver topology, dependency/version selection, package layout,
  command names, ports and native capability registry are Technical Design &
  Planning (`W4`) work, constrained by this contract. Helpers under `tools/`
  remain Python stdlib; native glue uses supported host APIs in isolated adapter
  packaging. A proposal requiring a standards exception needs separate approval.
- Actual native capture verification, Docker execution, browser/E2E validation,
  and implementation remain future authorized gates. Readiness is an
  implementable definition, not their execution or successful outcome.

## Impact on related PRDs
- All four dependencies in Metadata are `DONE`; their historical scope and
  evidence remain unchanged.
- Observability: new source/correlation/context/version/call metadata and retry
  delivery extend the current contract here. Preserve JSONL/report compatibility
  and define any schema transition explicitly; never reopen the closed PRD.
- Agent roster and interaction modes: semantic event ownership and permission
  restrictions remain. Objective native observers are not a delegation of
  another actor's decisions to Product Coach (`A1`).
- Harness adapters: package Product Coach's own observer/setup integration and
  verified capability mappings as new behavior. Documentary/static evidence from
  the closed adapter PRD is not evidence that native token capture works.

## PID changes
Pending changes against `pid_ref`, applied only by Product Owner (`A2`) at
Review & Acceptance (`W7`). The READY PID is not edited during definition.

| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Scope excluded, observability bullet | Remote or exported observability (e.g. OpenTelemetry collectors, dashboards). | Remote, cloud, multi-machine, or multi-user observability. Local cross-project observability is permitted. |
| ADD | Scope included, observability | - | Optional common-home Docker observability service with Grafana and durable storage, shared by all local Product Coach projects and supported harnesses; metadata only, without automatic purge or a host transport daemon. |
| MODIFY | `FR-026` | "Telemetry is local and harness-agnostic." | Telemetry is local and harness-agnostic; a shared local service may aggregate Product Coach activity across projects and normalize native harness metadata. |
| MODIFY | `FR-029` | "Telemetry attributes token usage to `actor_id`, `step_id`, and `workflow_id`, and marks each value with its `token_usage_source`." | Telemetry collects native usage when available, attributes it to actor/step/workflow only at evidenced granularity, preserves coarser/unattributed values, and marks source, coverage, and accounting semantics without double counting. |
| MODIFY | Observability, collection and interpretation | Project JSONL recording/reporting; future export not committed; native usage often unavailable to agents. | Retain existing JSONL/report compatibility; add approved native integrations, direct local ingestion at ordinary lifecycle boundaries, durable fallback/retry, and visible measurement coverage. No real-time deadline or model-computed consumption. |
| ADD | `FR-NEW-1` | - | Automatically discover/check/attempt startup of the shared service, associate projects, and continue work with local recording when Docker or delivery fails; preserve global acknowledgment without repeating the same warning. |
| ADD | `FR-NEW-2` | - | Ship a ready-to-use cross-project Grafana dashboard for process/results, tokens, contexts/communication, time/calls, historical runtime versions, and measurement coverage, with filters and no stored content. |
| ADD | `FR-NEW-3` | - | Measure context received and handoff sizes separately, evidenced native context lifecycle, executing Product Coach version/available commit, step/request durations, and model/tool call counts; identify unavailable measurements. |
| ADD | `FR-NEW-4` | - | Offer approved assisted setup of Product Coach's own native capture integrations and optional idempotent import of compatible historical metadata, preserving unrelated native settings and original provenance. |
| ADD | `NFR-NEW-1` | - | Observability remains local and metadata-only, lightweight, non-blocking, and durable without automatic historical purging. Verify Docker and harness integration contracts without an OS test matrix. |

## Risks
- `R-OBX-001` Real-time writes add tool calls and tokens per step. Mitigation:
  superseded by ordinary-boundary/native collection; measure integration overhead
  without adding inference solely to measure telemetry (`OBX-011`).
- `R-OBX-002` Concurrent invocations race service startup and retries. Mitigation:
  one shared lifecycle/acknowledgment contract and idempotent records.
- `R-OBX-003` The dashboards drift from `report`. Mitigation: `AC-OBX-004` on a
  shared fixture.
- `R-OBX-004` An agent forgets an event or writes it late. Mitigation:
  native collection reduces self-reporting dependence but cannot establish
  missing semantic decisions. Expose open spans, gaps, and coverage.
- `R-OBX-005` Native accounting and API capabilities vary by harness/provider.
  Mitigation: versioned mappings, native verification, explicit degradation;
  distinguish cached/reasoning components and aggregate versus request records.
- `R-OBX-006` No automatic purge can exhaust disk. Mitigation: visible storage
  status and failure, durable acknowledgment semantics, no false delivery success.
- `R-OBX-007` Native exports may contain content or reject local cleartext OTLP.
  Mitigation: metadata allowlist before persistence/delivery and source-specific
  endpoint/privacy review; do not disable TLS checks.
- `R-OBX-008` A source event can arrive after a logical step ends, or span shared
  roles. Mitigation: stable native IDs, explicit late/coarse attribution, and no
  fabricated exact allocation.

## Definition dispositions and planning deferrals
Product Owner (`A2`) consolidated the Tech Lead (`A4`) contract and UX (`A3`)
proposal on `2026-12-09`. No stakeholder information or unresolved
requirement/interface choice blocks the readiness candidate. The original
question IDs below retain their disposition instead of silently disappearing.

| ID | Owner | Definition needed before readiness/planning |
|---|---|---|
| `Q-OBX-001` | Tech Lead (`A4`) | Resolved: direct OTLP endpoint, atomic durable ack, explicit retry states and finite budgets in Measurement and delivery contract. |
| `Q-OBX-002` | Tech Lead (`A4`) | Required persistence/ingestion behavior fixed; final backend/receiver topology and dependency evaluation/pinning remain W4 architecture work, not missing product behavior. |
| `Q-OBX-003` | Tech Lead (`A4`) | Resolved: project UUID/explicit identity, markers/registry, worktree continuity, move/copy ambiguity and conflict handling defined above. |
| `Q-OBX-004` | Tech Lead (`A4`) | Resolved: common registry, approved setup, bounded shared startup, automatic association and global condition acknowledgment defined above. |
| `Q-OBX-005` | Product Owner (`A2`), Tech Lead (`A4`) | Resolved: semantic/recorder separation, dispatch-time late attribution, offline ledger and existing pending-event compatibility. |
| `Q-OBX-006` | Tech Lead (`A4`) | Resolved: preserve existing semantic JSONL locks; transactional native ledger/cursors and bounded contention. No gratuitous layout migration. |
| `Q-OBX-012` | Tech Lead (`A4`) | Resolved: explicit native/logical binding, replay/revision identity, OTLP namespace mapping, separate envelope and extended report. |
| `Q-OBX-013` | Tech Lead (`A4`) | Resolved at interface/feasibility level: source capability table, accounting bases, truthful per-measure degradation and later native verification. Exact installed version support is verified during authorized delivery, not claimed now. |
| `Q-OBX-014` | Product Owner (`A2`), Tech Lead (`A4`) | Resolved: canonical dictionary, source populations, closure cohorts, applicable filters, size/lifecycle and version provenance above. |
| `Q-OBX-015` | UX (`A3`) | Resolved in the W2 proposal: annotated wireframe and review pack referenced in Visual slice; criteria AC-OBX-021..036 adopted. Final metric semantics and W3 vote remain separate gates; no implemented-UI approval is claimed. |
| `Q-OBX-016` | Tech Lead (`A4`) | Resolved: allowlisted separate envelope, supported-source transport path, minimal explicit-path historical import and safe rejection/dedup rules above. |

### Resolved or retired original questions
- `Q-OBX-007`: no real-time latency target (`SD-OBX-018`).
- `Q-OBX-008`: no mandatory heartbeat or extra measuring inference; additional
  objective usage/context/time/call metadata is in scope (`SD-OBX-011`,
  `SD-OBX-012`, `SD-OBX-015`).
- `Q-OBX-009`: no automatic historical purge (`SD-OBX-017`).
- `Q-OBX-010`: release policy/versioning initiative deferred; record runtime
  version now (`SD-OBX-013`).
- `Q-OBX-011`: installed common-home location and shared packaging confirmed;
  source path chosen during technical design (`SD-OBX-009`).

## References and traceability
- PID: Observability section, Scope excluded, `FR-024`, `FR-026`, `FR-029`,
  `FR-040`, `NFR-007`.
- Related PRDs: `PRD-product-coach-v4-observability-01` (`Q-OBS-001`, `OBS-002`,
  `OBS-003`, `OBS-007`, `OBS-008`), `PRD-product-coach-v4-agent-roster-01`
  (`CL-ROS-001`).
- Source: stakeholder conversation on 2026-11-19 (`SD-OBX-001`..`SD-OBX-006`).
- Source: stakeholder refinement conversation on 2026-12-09
  (`SD-OBX-007`..`SD-OBX-020`, `OBX-001`..`OBX-028`).
- Token-capture research, not observed integration acceptance:
  - repository `skills/record-telemetry/SKILL.md`, `tools/telemetry.py`
    (`with_context`, token validation/summary), and adapter capability registers;
  - [OpenCode V2 API](https://opencode.ai/docs/api) and
    [server plugins](https://opencode.ai/docs/build/plugins/server):
    `session.step.ended`, auxiliary usage, context/lifecycle APIs;
  - [Codex hooks](https://developers.openai.com/codex/hooks):
    `PostModelRequest` reports usage when available;
  - [Copilot OpenTelemetry](https://docs.github.com/en/copilot/reference/enterprise-administrators/opentelemetry-reference):
    per-request/agent metadata and accounting/privacy/transport constraints;
  - [tiktoken](https://github.com/openai/tiktoken): candidate for compatible
    text-size estimates, not a replacement for measured consumption.
  - OpenCode V2 accounting source:
    `anomalyco/opencode@b096e689f75682e38f200a0061a0aac127e157ab`,
    `packages/schema/src/token-usage.ts`, `packages/core/src/session/usage.ts`;
    development-source evidence, not installed-release verification.
  - Codex hook/Responses schema source:
    `openai/codex@d2d9d1a5a3963bd544bba188f71b8ae194450ca1`; generated-source
    fields are feature-detected against release capabilities.
  - Copilot CLI-owned extension/events:
    `microsoft/copilot-sdk@67f6efd7da86747f2abbe2c2f5f816a40b19d02c`,
    `nodejs/docs/extensions.md`, `nodejs/src/generated/session-events.ts`.
  - [OTLP specification](https://opentelemetry.io/docs/specs/otlp/):
    transport/full versus partial success; final-store durable acknowledgment is
    this PRD's additional receiver requirement, not a universal OTLP guarantee.

## Freshness check record
- `2026-12-09`, definition readiness preparation:
  `python3 -B tools/pid_freshness.py check <this PRD> --repo <project>`;
  `result=fresh`, pinned/current PID commit `55805df`, PID working tree clean,
  no failing operations. Identified-item literal before texts pass; section
  operations require semantic review.
- Product Owner (`A2`) semantic scope review: local aggregation supersedes the
  old export exclusion explicitly; native capture/source coverage, common service,
  metadata-only sizes/version/time/calls and dashboard are pending deltas here.
  Accepted PID/closed PRDs remain unchanged. Mandatory pre-implementation and
  closure freshness checks must still run at their own gates.

## Implementation record
- Pending authorized implementation, review and validation; no implementation,
  native capture conformance, dependency adoption, global install or E2E run is
  claimed by this definition.

## Closure record
- Not started. PID changes remain unapplied; no acceptance, DONE, commit or
  runtime refresh is authorized by the Readiness request.

## Readiness committee (W3)
### Iteration 1 — 2026-12-09
- `vote_iteration_count`: `1`.
- `vote_record_id`:
  `vr-PRD-product-coach-v4-observability-export-01-readiness-1`.
- `vote_record`:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/vote-record-1.json`.
- Accepted definition handoff:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/W2-W3-handoff.json`.
- `reviewed_definition_sha256`:
  `fec7acfa443bb545ba0481f7881008dbee991c71c871784ce79b17d2cab4dc68`.
  The hash covers the UTF-8 PRD prefix before this Readiness section,
  normalizing only Metadata `- state:` to `- state: <review-state>`.
  All three voters independently checked this same candidate hash; the final
  state/committee record does not change the reviewed definition.

| Voter | Vote | Weight | Checklist | Attributable rationale |
|---|---|---|---|---|
| Product Owner (`A2`), `PO` | `approve` | 1 | `PASS` | Outcome/scope, 8 use cases, 28 requirements, 36 criteria and PID changes are complete and testable. Measurement limits and later delivery gates are explicit. Full vote: `readiness-vote-A2.json`, context `ses_da4e22dfcffe8V3I65O4fJHhRh`. |
| UX (`A3`), `UX` | `approve` | 1 | `PASS` | Proposed wireframe and criteria resolve W2 findings, including metric/cohort/filter semantics and descriptive rather than automatic gate evaluation. Actual UI/accessibility remains subject to later review. Full vote: `readiness-vote-A3.json`, context `ses_da4ef1109ffeYkEPWUMcyUuImg`. |
| Tech Lead (`A4`), `TL` | `approve` | 2 | `PASS` | Capture/accounting, correlation, privacy, identity, durable ingestion/retry and compatibility contracts are implementable with explicit fallbacks. Backend/dependency selection and native observations remain future gates. Full vote: `readiness-vote-A4.json`, context `ses_da4ef63a6ffeCAJXpcLj0STp7w`. |

Individual vote paths are relative to the exchange directory of `vote_record`.

- `weighted_result`: `4/4` (analysis only).
- `unanimity_result`: `pass`; eligible votes `3/3`.
- `readiness_decision`: `TO REFINE -> READY`, recorded by Product Owner (`A2`)
  after Product Coach (`A1`) consolidation. Prior transition `DRAFT -> TO REFINE`
  followed W2 contract and UX consolidation on the same day.
- `dissent_summary`: none; no outstanding product-definition blockers or new
  stakeholder information is required.
- Readiness exit handoff:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/W3-W4-handoff.json`,
  explicitly accepted by Tech Lead (`A4`) as input for future planning.
  Technical Design & Planning (`W4`) has not started; its local operational
  prerequisite below remains unresolved.
- Execution: role votes used separate subagent contexts, with
  `independence=not_required`; A1 consolidation/A2 recording used this session.
  This is not independent code review/QA, native conformance, an implemented-UI
  approval, or verified use of configured per-role models.
- Residual risks remain recorded, not waived. W4 must evaluate/select
  dependencies and technical fit; subsequent authorized delivery must prove
  native capture, durability, privacy, reporting equivalence, and visual criteria.
- Repository-local execution prerequisite, not product behavior: invalid
  engineering-standard role metadata remains documented in the progress file
  and must be resolved before W4 relies on effective standards. This readiness
  decision does not repair it or authorize a configuration change.
- A READY PRD may remain idle. No implementation pre-authorization, installation,
  native capture run, browser/E2E execution, commit, PID application, DONE, or
  frozen-toolset refresh is granted by this state transition.

## W4 execution decision record — accepted Docker isolation risk

- `2026-12-10`, stakeholder decision
  `SD-OBX-DOCKER-ISOLATION-RISK-20261210`, explicitly collected by Product Coach
  (`A1`) through native UI and durably recorded at
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/docker-isolation-risk-override.json`.
- The stakeholder accepted continuing W4 planning with the existing Docker
  environment **without** the additional safe-engine/backend and effective-routing
  fail-closed guard requested by QA-Security. Older engines or incompatible routing
  may expose localhost-published services to network peers. This is a bounded
  accepted platform-trust risk for this work's exact proposed v2 profile, not
  verified isolation or blanket compatibility for future releases/findings.
- The decision identifies candidate set
  `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266`
  and the exact resolution/architecture hashes. Preserve all published ports at
  `127.0.0.1`, the remote-access exclusion, endpoint authentication and genuine
  ownership/generation checks, metadata-only privacy, durable local fallback,
  bounded delivery, retention, pins, mitigations and legal/source obligations.
  No intentional remote access, host upgrade/reconfiguration or permission bypass
  is authorized.
- Affected assurance: `OBX-006` / `AC-OBX-006` and dependency-risk disposition
  `OBX-012`, finding `SEC-HTTP-04`. Configured loopback publication is not proof of
  effective host isolation; the affected isolation assurance remains
  **unverified / risk accepted**, not fully proven or `PASS`. Future evidence of
  configured publication and effective isolation must remain distinct.
- Dependency committee revision 2 remains `weighted_result=2/3`,
  `unanimity_result=fail`, `decision=continue-search`, QA-Security `reject`.
  Votes, feedback and loop history are unchanged. The risk decision is separate
  from committee approval; Tech Lead (`A4`) owns recording the operational
  continuation/gate disposition under that override. This note does not close
  that gate or claim unanimous third-party adoption.
- Product Owner (`A2`) records this accepted exception without changing the
  reviewed definition, requirements, acceptance criteria, PID delta, state or
  historical W3 votes. The W3 definition hash still identifies its original
  prefix, not this later decision. Detailed product disposition:
  `.productcoach/tmp/PRD-product-coach-v4-observability-export-01/planning/docker-risk-override-product-disposition.md`;
  the durable decision above retains the risk beyond temporary-artifact cleanup.
- W4.6 plan presentation/go-ahead, dependency-gate treatment, implementation,
  native capture, Docker stack and actual visual validation remain separate.
  No implementation, global installation, provider/credential/trust changes,
  paid native/browser/E2E runs, commits, PID application or runtime refresh is
  authorized by this risk record.

## W4.6 execution freshness record — before plan go-ahead

- `2026-12-11`, Freshness and go-ahead (`W4.6`), Product Owner (`A2`)
  freshness component only: `result=fresh`; pinned and current PID commit
  `55805dff03b81bf09fdaf7edb333ac31b4123c78`; `pid_changed=false`,
  `pid_worktree_dirty=false`. Current PID bytes equal `git show` at the pin.
- Executed:
  `python3 -B tools/pid_freshness.py check docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md --repo /Users/domn/.local/share/opencode/worktree/649932/calm-cactus`;
  exit `0`, no failing operations. Seven mechanical operations pass; section
  operations 1, 2 and 5 are correctly skipped by the helper and reviewed
  semantically by A2. The old export exclusion is explicitly narrowed for local
  aggregation, the optional common service extends existing local observability,
  and collection/native coverage changes preserve JSONL/default-report
  compatibility. Provisional additions are coherent pending deltas, not applied
  PID behavior. No rebase, `pid_ref`/history change or PID edit is needed.
- Actual result and per-operation rationale:
  `.productcoach/tmp/PRD-product-coach-v4-observability-export-01/planning/pid-freshness-w4.6.json`.
  Persisted plan SHA256:
  `ae10a33f5f5e1606f076811c743d09f886beab5f7ee5e390dde582f71fdb60b7`;
  all ten story contents and genuine PO/TL agreement references were compared
  and remain identical to their approved targets. No new story review occurred.
- This activity record is outside the original W3-reviewed prefix; definition
  SHA256 remains
  `fec7acfa443bb545ba0481f7881008dbee991c71c871784ce79b17d2cab4dc68`.
  Whole-file bytes change only by this execution note; the plan's prior
  full-file PRD hash remains its historical review target. Requirements,
  criteria, PID delta, state `READY` and story agreements are unchanged.
- The accepted Docker risk and QA rejection remain as recorded above; freshness
  is not dependency unanimity, effective-isolation verification or AC-006 PASS.
  Product Coach (`A1`) must now present the architecture/plan and collect the
  explicit W4.6 go-ahead. W4.6 as a whole remains pending; no W5, Docker scratch
  or native/provider/browser permission, installation/global write, commit,
  PID application, QA transition or runtime refresh is granted by this check.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-observability-export-01`
