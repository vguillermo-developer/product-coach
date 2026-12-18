# Architecture design (W4.1 / W4.2 correction v2): local observability

## Status, authority and permitted destinations

- Work: `PRD-product-coach-v4-observability-export-01`.
- Real project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Owner: Tech Lead (A4), context `ses_da4531ed9ffesQXmSRjU7NBLNr`;
  execution `subagent`, independence `not_required`. Session model inherited;
  no verified model-per-role assertion.
- Updated: 2026-12-10, W4.2 correction v2 of the first rejected proposal;
  dependency adoption **not approved**, W4 overall **not complete**.
- Canonical input: READY PRD, all 995 lines, including its 28 requirements,
  36 acceptance criteria, measurement/delivery contract and unanimous W3 record.
  Do not repeat W2/W3. This document does not amend that definition.
- Current writes authorized: only this file, `dependency-resolution-v2.md`
  and own telemetry. Original proposal, standards, votes and reviews stay intact.
  The two documents are
  temporary operational planning records under `core/operational-artifacts.md`,
  not implementation, stories, configuration, or canonical product changes.
- W5/W6 operating root supplied by A1 as already verified/pinned:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Content ID: `537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  W4 uses project sources. No recheck/bootstrap/refresh was needed for W4.
  Every later W5/W6 context must retain this same project/work/root tuple and
  load operating instructions from that root, not newly edited live prompts.
- No subagents launched; A1 will arrange independent W4.2 participants.
  No Docker execution, package installation, native configuration change,
  provider/security/permission change, global installation or commit.
  Ordinary W4 progress/committee consolidation remains with A1/A4 coordination.
  Resumption after usage limit is not a new replan/evidence round.

## 1. Implementability and evidence baseline

**Verdict:** implementable at the PRD's qualified coverage levels. No new
product question or requirement rejection is justified. Release capability,
dependency security and UI fit are delivery gates, not evidence already passed.

Coherence check:

1. PID `docs/product/v4/PID.md`, Observability lines 674–735 and Harness
   portability 737–757 describe the accepted project-local baseline. The PRD
   explicitly supersedes export/file-only/real-time restrictions and supplies
   pending PID changes; neither PID nor closed dependencies is changed here.
2. `tools/telemetry.py` has strict v1 validation, locked/fsynced recording,
   event-ID dedup and deterministic reports; retain them, rather than migrate
   existing files or silently add fields to v1.
3. `core/schemas/telemetry_event.v1.yaml` includes free-form legacy fields
   (`reason`, `evidence_ref`, `ref`, tool/action/model names). Schema-valid
   does not mean safe to export. The new projection must select and validate
   numeric/enum/registered-ID fields, never serialize the legacy object whole.
4. `tools/adapter_build.py` explicitly inventories runtime resources/tools and
   `tools/adapter_install.py` only copies verified payloads. New service/glue
   assets need explicit inventory and a separate approved setup transaction;
   current copying is not an implicit authorization to edit native settings.
5. MANIFEST descriptions of “Draft”, real-time files and pending older adapters
   are stale summaries, not the READY PRD or its dependencies' authoritative
   state. PRD W3 notes about invalid A7 standard metadata are historical:
   current effective standards resolve **valid=true**, 61 rules, no disabled
   rules/errors. Supplied A7→A6 repair is already present; do not redo it.

Recorded command:
`python3 -B tools/standards.py effective --project /Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Its structurally unmodified JSON is `standards-effective.json`.
Most relevant: STD-STK-001/003 (stdlib tools/unittest),
STD-PRJ-001/002 (generated inventory and checks), STD-ARC/DEP/API/SEC/FE/TST.

## 2. Smallest end-to-end topology

```text
Each registered PC invocation / semantic producer
  + OpenCode V2 observer | Codex hooks | Copilot CLI-owned extension
       [filter native content IN MEMORY; emit allowlisted numeric metadata]
                |
       stdlib tools/observability.py
       identity + dispatch binding + schema/accounting + SQLite outbox
       legacy events.jsonl remains the semantic source
                |
       bounded OTLP/HTTP JSON POST 127.0.0.1:4318/v1/logs
                |
Docker Compose project productcoach-observability (one per local user)
  receiver [Gunicorn WSGI + official protobuf bindings + Psycopg]
       | atomic final-store commit, uniqueness index, fsync/WAL enabled
  PostgreSQL 18.7 (private Docker network; NO published DB port)
       | SQL over real stored observations and versioned views
  Grafana 13.4.0 + first-party PostgreSQL datasource 14.1.0
       | native variables/tables/time series/state timeline/node graph
  127.0.0.1:3000 provisioned overview + six perspectives + work detail
```

Three services, one database, no Collector, Loki, Tempo, Prometheus, queue
broker, host transporter or custom Grafana datasource backend. PostgreSQL may
also host Grafana's own metadata in a **separate database/role**, avoiding a
fourth storage technology; observation roles cannot read Grafana credentials.
Grafana never reads project directories, host registry/outbox or transcripts.

Future consumer root: `~/.productcoach/observability/`, with:

- `registry.json`: instance UUID, definition/schema revision, exact endpoint,
  approved component revisions, private project/checkout continuity aliases.
- `state.sqlite3`: transactional outbox, invocation/binding state, delivery
  receipts/backoff, startup lease and stable warning-condition acknowledgments.
- `releases/<definition-id>/`: immutable Compose definition, reviewed package
  locks, provisioning and build provenance; `ACTIVE.json` selected explicitly.
- `data/postgres/`: persistent bind mount (PostgreSQL 18 mount/layout respected);
  secrets generated for this stack under a private `secrets/` directory.
- Project fallback: `.productcoach/observability/outbox.sqlite3` when common
  writes are denied/unavailable and project writes permitted. Existing semantic
  `.productcoach/telemetry/<work-id>/events.jsonl` remains unchanged.

These are proposed **product** paths, not destinations used during this task.
Tests must substitute an explicit repository/scratch root for home. The local
frozen-toolset machinery/AGENTS/bootstrap is never distributed.

## 3. Backend decision and actual query route

Grafana documentation confirms PostgreSQL queries, table/time-series output,
variables, time macros and file provisioning. As of Grafana 13.2 the formerly
built-in datasource is externalized/preinstalled and auto-updates by default.
Therefore do **not** call an unpinned catalog download “built-in reproducibility”.
Package the official, signed `grafana-postgresql-datasource@14.1.0` explicitly
in a derived Grafana image during approved packaging/setup; disable plugin
auto-preinstall/update checks and usage reporting. Nothing downloads at ordinary
invocation/startup. Pin base image plus plugin package hashes; record the
resulting derived image digest when built. No unsigned-plugin allowance.

Alternative comparison:

| Route | Real Grafana query path | Assessment |
|---|---|---|
| PostgreSQL + first-party datasource | Grafana server SQL → `postgres:5432` → `pc_read` views | Proposed: joins, revisions, late correction cohorts, null semantics, durable dedup in one store; mature driver instead of hand-built PG wire protocol. |
| MySQL + built-in datasource | Grafana SQL → MySQL | Viable native family; no existing project advantage over PostgreSQL JSONB/transactions/ordered-set aggregates. More SQL adaptation, not fewer services. |
| SQLite + frser plugin 4.1.3 | Grafana backend plugin → mounted DB file | Viable for small history, fewer DB dependencies; adds community plugin, file/WAL sharing and filesystem access surface. Official plugin README warns about ATTACH and internal Grafana DB access. Not preferred. |
| SQLite + Infinity 4.1.9 HTTP | Grafana Infinity → custom read API → SQLite | Real only if we implement and maintain a query API, paging/filter/frame/error contracts. One more plugin/API vs native SQL; reject for minimum architecture. |
| Loki/Tempo/Prometheus with first-party Grafana integrations | LogQL/TraceQL/PromQL backends | Good signal stores, but do not inherently provide atomic batch+dedup final-store ack, cross-work late-correction joins or unlimited history defaults. Multiple stores/receivers and custom authority layer still needed. |
| Grafana internal SQLite as datasource or invented `/query` | None supported without plugin | Not a query architecture; explicitly rejected. |
| SQLite with fake PostgreSQL wire server | Native plugin → homemade protocol | Explicitly rejected: security/compatibility work unrelated to PC. |

Historical dependency evidence is in immutable `dependency-proposal.md`.
The current exact candidate and mandatory mitigation/closure profiles are in
`dependency-resolution-v2.md` §§2–8, superseding only the explicitly listed
decisions. Original A5/A7 rejects remain attributable to the original hash.
Adoption remains open pending new attributable votes on v2.

## 4. Modules, files and ownership contracts (proposed, not created)

Use cohesive capabilities; do not make separate “DB”, “API” and “UI” stories
that each claim the same future outcome. Files below are exact proposed
handoff boundaries, not story files or assigned implementation authorization.

| Boundary | Proposed files / changes | Responsibility |
|---|---|---|
| Shared observation semantics | `core/schemas/pc_observation.v1.yaml`; `tools/observation_contract.py` | Strict allowlist, normalized numbers/enums, safe error codes, canonical equality, source accounting and semantic projection. Pure stdlib, imported by helper and receiver; receiver uses the packaged same revision. |
| Offline-to-query capability | `tools/observability.py`, `tools/observation_state.py`, `observability/receiver/app.py`, `observability/receiver/store.py`, `observability/receiver/otlp.py`, `observability/sql/001-observations.sql` | Explicit CLI, host registry/outbox, atomic receiver ack, schema migrations and durable store; one capability owns its failure/replay tests across these files. |
| Runtime service package | `observability/compose.yaml`, `observability/receiver/Dockerfile`, `observability/receiver/requirements.lock`, `observability/grafana/Dockerfile`, `observability/dependencies.lock.json`, `observability/README.md` | Immutable versioned assets; isolated container requirements, plugin/image integrity, approved initial build/pull only. No imports from these dependency packages under `tools/`. |
| Queryable analysis | `observability/sql/002-analysis.sql`, `observability/metrics.v1.json`, `tools/observation_report.py`, `observability/grafana/provisioning/datasources/productcoach.yaml`, `observability/grafana/provisioning/dashboards/productcoach.yaml`, `observability/grafana/dashboards/{overview,process,tokens,contexts,time,history,coverage,work-detail}.json` | SQL views and panel SQL, definitions/units/populations, independently specified oracle fixtures, explicitly selected extended report. No custom read HTTP endpoint. |
| OpenCode capture vertical | `adapters/opencode/observability/{index.js,capabilities.json}`; optional own `package.json` with `type=module`, no dependencies | Local ESM default `{id,setup}`, zero npm runtime imports/lock/SDK; PC-only scoped subscriptions, cleanup, immediate sanitization, approved setup and installed contract evidence. |
| Codex capture vertical | `adapters/codex/observability/{hooks.json,mcp-registration.json,capabilities.json}`, `tools/codex_observability_mcp.py` | Approved project-local stdio MCP semantic sender + synchronous command hooks. Narrow stdlib MCP 2025-06-18 profile, host-injected issuer IDs and receipt verification; model-attempt IDs, nullable usage/lifecycle. No SDK, shell-output inference, listener HTTP or transcript parsing. |
| Copilot capture vertical | `adapters/copilot/observability/{extension.mjs,capabilities.json}` plus its capability/README data | Eager CLI-owned extension joining existing session; native usage/accounting IDs, typed lifecycle/events, content removal before helper pipe. No copied replacement SDK. |
| Compatibility/setup integration | `tools/telemetry.py`, `tools/adapter_build.py`, `tools/adapter_install.py`, `tools/build_adapters.py`, relevant adapter templates; `skills/record-telemetry/SKILL.md`, invocation/handoff instructions as narrowly needed; `MANIFEST.md`, `dist/README.md` | Preserve v1 recorder/validator/report; opportunistically project after durable semantic append; explicit inventories/generation, approved diff/consent setup. Package generated dist, never hand-maintain it. |
| Verification | `tests/observability/test_{contract,state,delivery,identity,report,adapters,dashboards}.py`, `tests/observability/fixtures/`; `observability/tests/test_stack.py` | Stdlib unittest harness, synthetic source contracts, SQL/Grafana API tests in authorized scratch Compose, native evidence separate from fixture success. |

Shared files (schema, normalization, helper API, receiver migrations, build/
install inventory, metric definitions, fixture oracle) require one owner or
explicit sequential integration. Three adapter directories can be independent
**after** their shared helper contract is stable. Dashboard families consume
the same SQL contracts; no competing edits to shared schema/provisioning.
Shared non-git resources: common registry/outbox, Docker daemon/context,
Compose identity, DB schema/data and host ports 4318/3000. Any future parallel
plan must isolate scratch instances/ports/DBs or serialize their users.

### Interfaces to freeze jointly before W4.4 completion

**Helper commands** (proposed public spelling; all accept explicit project and
runtime roots; test paths never derive from the real HOME):

- `observability.py invoke --project ROOT --runtime-root ROOT --harness H`:
  returns invocation/project/checkout/runtime handles and degraded state;
  registers PC activity, performs one health/start attempt off critical path.
- `bind --input` / `unbind --input`: stdin JSON `pc_binding.v1`, explicit
  invocation/native session/thread/agent plus logical step execution, effective
  bounds and optional native cursor. Producing actor and runtime known from
  caller, not guessed from event arrival.
- `observe --input`: accepts **sanitized** `pc_observation.v1` only; durable
  local commit before optional bounded drain. A native observer, not a model,
  supplies objective measurements. An unknown actor is valid for native facts.
- `sync --budget-seconds 30`, `status`, `start`, `stop`, `ack-warning CODE`:
  no delete/data-reset command; status is safe JSON metadata; stop retains data.
- `setup --harness H --dry-run` then an explicitly approved `--apply`:
  show package/native paths/diff, detect conflicts/current trust, retain
  unrelated settings and destinations. Separate consent per revision; no
  startup install, trust bypass, provider/credential/permission edits.
- `import --project ROOT --path EXPLICIT --format ...`: metadata formats only;
  summary counts/line numbers, not raw records/errors, no recursive discovery.
- `observation_report.py --project ROOT --format json`: explicit extended
  report over supplied local observations, never reinterprets default v1 report.

`--input` must support stdin, avoiding metadata in process arguments where
possible. Native glue cannot forward raw source JSON to a subprocess. Codex
hooks receive host JSON on stdin in the stdlib helper, which must immediately
select safe fields before *any* storage/error output. This is transient native
input, not the sanitized public `observe` contract.

## 5. Canonical data contract and materialization

### Observation envelope

The proposed YAML schema formalizes the PRD envelope, without adding to v1:

- Required: `schema="pc_observation.v1"`, `record_id`, `kind`,
  `observed_at`, `time_basis`, `invocation_id`, `project_identity_status`,
  project UUID or explicit unresolved invocation scope, `source_kind`,
  `source_version`, `source_instance_id`, `recorder_id`, `recorder_version`,
  `attribution_scope`, `privacy_contract="metadata-only-v1"`,
  measure-specific availability/coverage.
- Optional known IDs: checkout, work, workflow, step execution, actor and
  `role_identity_contract`, native session/thread/agent/request/attempt/context,
  native event/sequence, logical context-pack, trace/span/link IDs. Runtime
  version/source commit/build identity belong to the executing producer;
  recorder/exporter build identity is separate.
- Payload is a closed tagged union: `semantic_projection`, `usage`, `context`,
  `lifecycle`, `call`, `correlation`, `capture_status`. Each has enumerated
  fields; no `extra`, raw event, arbitrary error, description or metadata bag.
- Numeric counts: finite nonnegative integers (SQL bigint bounds checked);
  native reported zero preserved; null/missing remains unavailable, never zero.
  Every measure has source/coverage/reportedness/reason/accounting basis.
- Revisions: `measurement_id`, monotonic `source_revision` when supplied,
  optional `supersedes_record_id`. Immutable record history; one current
  materialized measurement, independent of arrival order. Unknown ordering or
  conflicting equal revision is visible, not last-write-wins.
- Registered opaque IDs for unknown custom project/work/model/context names;
  never truncate/redact arbitrary content and call it a safe identity. Native
  paths/branches/URLs/account identifiers and content hashes are excluded.
  Runtime **source commit** is allowed provenance, not a content fingerprint.

### PostgreSQL authoritative objects

- `pc_store.observations`: immutable canonical JSONB plus indexed typed columns
  `record_id`, `dedup_namespace`, `project_id`, `invocation_id`, `kind`,
  `source_at`, `observed_at`, `ingested_at`, `time_basis`,
  `measurement_id`, `source_revision`, `work_id`, `step_execution_id`.
  Unique `(dedup_namespace, record_id)`; canonical allowed metadata equality
  excludes delivery attempt/ingest time. Store no raw received OTLP request.
- `pc_store.schema_revision` and `pc_store.instance`: persistent contract/instance
  identity checked by health; migrations only via explicit approved setup/
  upgrade, never mixed in-flight invocations upgrading the store.
- `pc_read.current_measurements`, `semantic_events`, `steps`, `handoffs`,
  `usage_leaf`, `usage_reconciliation`, `context_snapshots`, `context_lifecycle`,
  `calls`, `observed_edges`, `work_closures`, `corrections`,
  `latest_capture_status`: SQL views over deduplicated observations. Initial
  indexes by project/work/source occurrence, measurement key, closure and
  correction target. No premature materialized views or time-series extensions.
- `pc_read` metric views and panel SQL expose value, numerator, denominator,
  missing count, population/filter applicability, accounting/source basis and
  query as-of. A stored `not_filtering` diagnostic is not projected into a
  newly evaluated dashboard verdict.
- `pc_read.observed_edges` includes relation kind, evidence record ID and
  logical/physical layer. Edge only from explicit handoff/native parent/fork/
  replacement/binding facts. Coexistence is never a relation.
- Coarse usage lives alongside leaf usage with explicit scope, never allocated.
  Parent aggregates are reconciliation rows, excluded from additive leaf totals.
  Estimates/native revisions for one measurement use explicit selection, not
  addition. Incompatible accounting bases are partitioned.
- Legacy live/import identity `(project_id, work_id, event_id)` maps to a stable
  projection key even across record/import paths. Equal content is replay;
  conflicting metadata is blocked, not another observation.

The Grafana datasource uses a read-only role with SELECT on reviewed `pc_read`
views only, read-only transactions, bounded statement timeout/result limits and
no schema creation/DML/superuser rights. Writer role cannot administer Grafana.
SQL variable values are IDs/enums with quoted SQL interpolation (`sqlstring`),
never interpolated identifiers or unescaped `raw` fragments. User-controlled
URLs cannot select another endpoint. Truncated results must show a warning/
visible count, not a complete-looking total; aggregate queries must compute
totals on the full selected population before limiting detail rows.

### Shared formulas

`observability/metrics.v1.json` is the proposed definition/traceability registry
(IDs, units, eligible set, null rule, filter applicability, percentile method,
SQL query reference and pure-Python expected-output reference), not a new
expression language or automatic evaluation engine. Native SQL implements
aggregates; stdlib Python implements the explicit extended report. Fixture
oracles independently specify expected values so copying an error into both
implementations cannot make parity pass.

All PRD dictionary rows are covered: iterations, handoffs/first pass,
rejections/repeated failures/escapes, W8/mode/execution health/model comparison,
corrections/acceptance basis/post-DONE components, tokens per accepted change/
rework/cache shares, sizes/lifecycle, durations/waits, calls/retries/auxiliary
and coverage/freshness/backlog. Legacy median is PostgreSQL `percentile_cont`
equivalent to Python median; new percentiles use nearest-rank (`percentile_disc`).
Ratios expose n/N and use null for N=0. Work wall time, interval union and
summed request-seconds are separate. Subtract waits only with complete evidence
for that actor's relevant interval, never from concurrent actors.

Activity is source-time based; observed-time fallback is separately labeled.
Results select closure cohorts; joins include later-known corrections as of
query time even outside the closure interval. Cross-project work keys always
include project UUID. Historical actor code is qualified by original v1/v2/
unknown identity contract. Unsupported cohort actor/model filters yield an
explicit not-applicable status, not ignored filters or invented closure actors.
Legacy same-record parity and native extended measures are separate populations.

## 6. OTLP durable delivery, retry and health

**Transport contract:** standard OTLP/HTTP JSON logs, not a bespoke wire
protocol. One `ExportLogsServiceRequest` carries sanitized observations in
LogRecord `body.stringValue` (canonical metadata-only JSON). Resource/scope
attributes are a bounded fixed allowlist; canonical body is validated again
inside the container. `timeUnixNano`/`observedTimeUnixNano` are decimal strings.
Mapped trace/span IDs, when present, are valid nonzero 32/16 hex. Persist the
mapping namespace `(project, logical trace/span)`; random collision-checked
mapping is stable across replay. No native causal parentage is invented.

Use official `opentelemetry-proto` generated messages plus protobuf JSON
mapping, not handwritten binary protobuf, gRPC, SQL protocol or a general
Collector implementation. **Generic protobuf JSON is not identical to OTLP
JSON:** normalize trace/span hex to bytes/base64 for the generated parser,
enforce numeric enums and lowerCamelCase; ignore unknown OTLP envelope fields
without storing them. Reject unknown *canonical PC body* fields. This thin
specified OTLP mapping needs conformance fixtures (including hex/base64 traps).
The helper emits only this fixed logs profile with stdlib `json`/HTTP.
Optional projections to completed spans/span events and low-cardinality metric
views are derived from canonical facts and never counted as new observations.
No independent `/v1/traces` or `/v1/metrics` ingestion service is needed to
query them. This is a PC logs ingestion profile, not a claim of full
general-purpose OTLP receiver or native-harness exporter conformance.

Receiver algorithm:

1. HTTP handled by Gunicorn, not Python development `http.server`. Bounded
   request length/depth/record count; at most 100 records / 256 KiB decompressed;
   allow identity/gzip with bounded decompression and reject oversize safely.
   No arbitrary MIME/redirect/body logging; content type `application/json`.
   Mandatory finite HTTP/auth/parser policy is §14 below; bytes alone do not
   bound trickle-client occupancy.
2. Validate every observation/privacy/namespace/revision before transaction.
   PostgreSQL transaction atomically inserts observations and uniqueness data;
   same-key same-canonical-metadata is replay. Verify concurrent unique-key
   conflicts against committed content, not `ON CONFLICT DO NOTHING` alone.
   An unequal record anywhere rolls back the **entire** batch (safe HTTP 400).
3. `fsync=on`, `synchronous_commit=on`, normal WAL/full-page safety, persistent
   data mount. Only return HTTP 200 `application/json` with `{}` (official empty
   `ExportLogsServiceResponse`, no partialSuccess) **after COMMIT succeeds**.
   A commit-outcome disconnect remains uncertain and safely replays.
   Database unavailable/full/read-only → no ack, safe retryable 503/status.
4. Acknowledgment covers ordinary restart on healthy persistent storage, not
   disaster recovery, observer kill before persistence or source omissions.
   No Collector-memory acknowledgment is treated as final storage.

Host sequence: local SQLite transaction with `synchronous=FULL` commits safe
observation plus source identity first; one due batch per ordinary boundary;
store full-ack receipt locally before advancing any source cursor. Queue states:
`pending`, `in_flight` (leased), `acked`, `retry_due`, `blocked`,
`uncertain_partial`. Crash expires delivery lease and replay uses original IDs.
Permanent same-ID conflict/schema/contract/permission failure retains records
and halts unchanged automatic retries. Unexpected `partialSuccess` even with
zero rejected count is uncertain/blocked for inspection, not ack and not
blind retry. Oversized singleton stays visibly blocked.

When a stable native event/measurement key already has a local receipt, compare
the newly selected source metadata and reuse the original canonical record
(including its original observed timestamp) if identical. Do not assign a new
observed timestamp/record ID and turn a source replay into a false conflict or
extra observation. Changed same-key source metadata without an explicit valid
revision is a conflict. With no stable native identity, the persisted receipt
only guarantees replay of that receipt, not universal callback deduplication.

HTTP 408/429/502/503/504, timeout/disconnect retain pending with persisted
backoff+jitter around 1 s initially / cap 5 min, honoring Retry-After.
No sleeps/polls. Explicit sync finite 30 s default reports remainder; teardown
honors tighter harness budgets and need not drain. SQLite cursor/lease lock
wait ≤100 ms; health/connect ≤250 ms, one send ≤1 s, inline helper ≤2 s;
bounded one-shot startup worker ≤10 s off the critical work path. Initial
approved setup builds/pulls packages; ordinary `up` forbids pull/build/upgrade
and readiness waits. Startup worker starts Docker services only: it is not a
host telemetry transporter or persistent worker.

`GET /healthz` is an actual receiver endpoint:
`{instance_id, contract:"pc-ingest.v1", schemas:["pc_observation.v1"],
ingestion_path:"/v1/logs", persistent_ready, observed_at}`. Ready depends on
expected migrated durable database/configuration. Check exact registry loopback
address, expected instance, health contract/content type and bounded response.
No redirects/proxies to unrelated port occupants. Health is a capability check,
not authentication of the port occupant or proof the next commit succeeds.
Before any secret/observation send, require the authenticated challenge and
stack ownership checks in §14; a copied public instance ID is insufficient.
`status` separately checks Grafana/
Docker/backlog/storage last-known state; Grafana cannot show its own outage.

## 7. Identity, invocation, lifecycle and capture

### Local coordination

Use SQLite stdlib for atomic host state, no host ORM. Registry JSON updates are
locked, temp-written/fsynced/renamed; shared mutable SQLite tables handle queue/
warning/startup transactions. Startup is a compare-and-swap lease under the fixed
Compose identity, not one process/stack per event/subagent. Invocation ID is
shared with descendants; subagents do not independently invoke lifecycle checks.
Do not silently migrate an incompatible active definition. Global acknowledgment
key is stable condition code + warning contract, independent of project,
session/release. Recurrence updates status but does not repeat the acknowledged
warning; new material condition has a different code. No acknowledgment is
fabricated merely because a warning was displayed.

Project IDs follow explicit valid config → durable marker/registry → UUID.
Local-only `.productcoach/project-identity.json` may be operational metadata.
Resolve git-common directory read-only to share linked worktrees, retaining
checkout/invocation IDs. Stable local filesystem continuity or retained marker
with old path absent supports moves. Separate live clones/copied markers never
silently merge; conflicting explicit IDs/aliases demand resolution and provisional
status. Native plugin location is not proof of each session's project. Denied
identity persistence gives a unique unresolved invocation scope, not a common
“unknown project”; register known pending paths without scanning other projects.
If both common/project persistence are denied, retain allowed pending metadata
in handoff and report the gap; never claim durable capture succeeded.

### Explicit source binding, not arrival-time role inference

Generated integration exposes a narrow bind operation using the host's session/
thread/tool-call context; invocation/role-step helpers register effective native
bindings. That operation sends IDs/enums only, not conversation text. Child
binding is explicit or based on evidenced native descendant linkage; close it at
the native boundary. Snapshot binding when a request starts/dispatches; late
usage follows that immutable snapshot. If request identity or concurrent binding
is ambiguous, preserve session/work-level usage and gap reason.

Capture only registered PC scope and evidenced descendants/auxiliary requests.
Do not search session contents to find PC. A native session mixing PC/non-PC
cannot contribute a combined aggregate to PC totals; expose excluded/unavailable
coverage. If APIs do not expose enough boundary/identity, degrade explicitly.
Semantic decisions remain actor-owned; native observer cannot invent acceptance.

### Versioned capability targets (documentary support, NOT verified runs)

| Harness/API target | Native path and accounting | Limits and required evidence |
|---|---|---|
| OpenCode **2.5.0** V2 host capability target, **no separately adopted npm package** | Local JS default `{id,setup}` uses host-provided `ctx`. Public `ctx.event.subscribe` filters `session.step.started/ended/failed`, `session.usage.recorded`, evidenced lifecycle/tool events; `ctx.session.hook("context"/"compaction"/"generate"/"title")` only for metadata/size boundaries. Durable event ID+aggregate sequence/session/message identity. I=input+cache.read+cache.write; O=output+reasoning, all disjoint. | Loader/default export and accounting are supported by docs/tagged sources; feature-detect and clean up/abort, no host upgrade. Basis `harness_normalized_context_adjustable`, defaulted/rescaled values qualified. Aggregate updates not added; model steps not HTTP attempts. Immediate scope filtering, no raw logs. Installed/provider conformance still unverified. |
| Codex **0.175.0** (`rust-v0.175.0`), native hooks | Pre/PostModelRequest, request_id+thread_id+attempt_number+source instance; nullable token_usage/status; tagged schema also supplies kind, turn, agent IDs, optional response ID. Inclusive I=input_tokens, O=output_tokens, preserve reported T; cache/reasoning subsets. SessionStart/SubagentStart/Stop, compact and tool boundaries as available. | Official release docs warn main schema is not release guarantee; here use tagged schema plus feature detection. Distinguish shared session_id from issuing thread_id. Cache write default=0 is not reported zero. No transcript_path/error/prompt/tool body retention. Native `/hooks` review/trust is separate from assisted diff consent; never bypass it. |
| Copilot CLI **1.0.124**, host-injected SDK/API reference **2.0.11** | Approved eager `extension.mjs`, `joinSession()` into foreground session, typed `session.on(...)`; assistant.usage accounting identity/API/event ID, model-call/tool/lifecycle events. Inclusive I=inputTokens (includes caches), O includes reasoning. | No separately installed SDK, no second CopilotClient/session, no idle transporter. SDK is supplied by CLI; actual injected version must be recorded/verified, not assumed equal to independently published SDK release. Native cleartext OTLP exporter cannot target this HTTP endpoint; don't turn it on. Ephemeral usage may be lost before helper persistence; parent/child forwarding/checkpoint receipts need dedup. |

Each adapter capability file records exact harness/API/observer/provider/model
combination, accounting basis and per-field states: documented, fixture-tested,
observed-native or unavailable/declined/blocked. No wildcard “all providers
verified”. Unknown contract versions keep counters safely but no comparable total.
For unstable or `@experimental` optional host API fields, record a compatibility
risk/capability fallback; this is not adoption of a prerelease replacement SDK.
Do not use experimental WebSocket bodies or HTTP response bodies for usage.

OpenCode docs hooks can expose content; calculate approved sizes transiently
only in registered scope, drop references immediately. Context hook snapshots
are pre-dispatch request snapshots, not automatically one complete step-entry
snapshot; use a matched first snapshot only when dispatch/context evidence
permits. Record accessible PC-envelope UTF-8 bytes at logical step entry as
required fallback (`pc_pack_subset` when system/history inaccessible).
Optional `ceil(Unicode-codepoints/4)` is `char_div_4_unicode_v1` size estimate,
never actual consumption; no tokenizer dependency is proposed.

Handoff bytes are measured over the exact serialized transmitted envelope,
including reference strings, excluding dereferenced files. Replays of the same
handoff+attempt are duplicates; actual new retries/transfers are distinct.
Native context ID, logical pack and role are separate; creation/resume/reuse/
replacement need native evidence, fork relates a new context, successful
compaction advances epoch. Unknown lifecycle stays unknown.

Executing runtime provenance resolves once from the **loaded** runtime manifest/
build package. Bounded source-tree git lookup is allowed only for source
execution; consumer HEAD never substitutes. Late/imported usage retains original
runtime/role contract or unknown. Observer and exporter versions remain distinct.

## 8. Grafana-native UI fit proposal (W4.3 request)

Visual slice: true. A3 delivered `ui-ready-for-visual-implementation`, no blockers,
in `ui-preimplementation-review.md`; A6 fit advice was a same-context pack,
not independent validation. This closes preimplementation fit only.
Its §§4–9 are incorporated in §15 below, not a waiver of AC-021..036.

- Provision fixed dashboard UIDs `pc-overview`, `pc-process`, `pc-tokens`,
  `pc-contexts`, `pc-time`, `pc-history`, `pc-coverage`, `pc-work-detail` and
  datasource UID `pc-observations`. Default overview aggregates all projects.
- Use classic provisionable dashboard JSON and native grid/rows, stat/time series,
  table, bar/distribution and state-timeline panels. No React SPA, custom panel,
  CSS/script injection, renderer or mandatory Explore.
- Variables are labeled native query selectors: project UUID (label plus short
  ID), work scoped by project, workflow, step, actor+original identity contract,
  harness, model, profile, runtime version and available source commit.
  Unknown is an explicit value; All is a sentinel translated into reviewed SQL,
  not raw SQL. Expose which filters a cohort measure cannot honor.
- Initial `now-30d`→`now`, UTC explicitly displayed with effective endpoints;
  native absolute/relative picker can reach all history. “All ingested history”
  link uses earliest observed stored time from a small SQL scope table and
  propagates all selected variables. Reset explicitly restores All/30d.
- Dashboard links include current variable values and time range. Detail links
  add distinct detail-focus project/work/step IDs via URL-encoded fields, preserve inherited scope,
  and provide explicit overview/back links. No host paths in links.
- Coverage/status panels use separate as-of observation scope, not the analysis
  time filter; last source/ingest/query/status times and unknown backlogs explicit.
  Automatic refresh disabled. Manual refresh executes stored-data SELECTs only.
  No daemon, sync button calling host shell, data mutation or alerting.
- Metric definition/population/unit/n/N appear in visible definition/status
  tables, not hover alone. Missing/partial/unattributed/source are independent.
  Query errors/loading/stale previous-query values use native status plus
  static safe explanatory text; do not fabricate “0” to make stat panels render.
  Empty installation differs from a selected empty population; native error
  text cannot contain source bodies because none enter queries/storage.
- **Logical/physical trace:** required table queries return timestamp, layer,
  relation, source/target IDs, evidence ID, source/recorder, size/status and
  correlation granularity. Context lifecycle table plus native state timeline
  uses context IDs/epochs and observed transitions, not role switches.
- A small optional **native Node graph** in work detail can use SQL queries with
  refIds `nodes`/`edges`, supported in current Grafana docs. `edges` contains
  `id,source,target,mainstat=observed relation,detail__evidence`; `nodes` contains
  `id,title,subtitle`. Logical and physical panels stay separate; do not imply
  parentage from adjacency. SQL datasource emits table frames, not a fabricated
  service-map endpoint. Required trace tables remain authoritative and usable
  without graph interaction. If installed frame recognition differs, omit the
  optional graph rather than add a datasource/plugin merely for it.
- Table links/definitions/IDs are keyboard reachable without drag/hover/color.
  Accessible names/focus/contrast/24px targets/reflow/zoom require review of
  actual Grafana 13.4.0, not “native therefore compliant”. Two-column desktop
  panels stack; long tables scroll locally. Any unsupported filter wrapping/
  narrow viewport behavior is a W4.3 fit issue, not permission to waive AC-035.

## 9. Security, history and compatibility

Threat boundary is one local user/machine, not multi-user access control.
Loopback alone is not protection against arbitrary local processes/web origins.
Use bounded HTTP with no CORS, reject unexpected Origin/Host, validate an
instance ingestion capability secret generated solely for this stack; it stays
in private setup state/HTTP authorization, never observations/diagnostics.
No host provider token, trust store or native credential is read/changed for it.
Grafana viewer access/local admin bootstrap is stack-owned; use non-default
generated admin secret, disable signup/anonymous editing and telemetry/update/
assistant outbound features. Do not mount Docker socket, host home/projects or
provider configs into containers; private data/config mounts only, non-root
where supported, no privileged mode. DB/Grafana roles are separated. Package
licenses and source/notice obligations must be reviewed before distribution.

Privacy has three independent enforcement points: source field selection,
helper schema/identity validation and receiver schema validation. Size inputs
remain in memory; no marker hashes/fingerprints, raw exceptions, body logs or
subprocess stdout dumps. Safe errors contain enumerated reason/schema path/
count/line number only. Native/project paths remain only in private registry,
not SQL dimensions. Test wrong-type fields, malicious custom IDs and errors as
well as obvious prompt fields. Existing legacy telemetry files are not cleaned
or rewritten by this feature; its new projections/queues/network/storage/UI
must exclude any unallowlisted legacy values.

No automatic TTL/drop partitions/retention jobs anywhere. `stop`/ordinary
restart does not remove volumes. PostgreSQL autovacuum/WAL housekeeping and
lossless acknowledged-outbox compaction are not history deletion. No backup/
disaster-recovery guarantee. Disk use/free-space and failures show last-known
observation time; history survives source-project removal after ingestion.
No silent pruning on receiver/Grafana restart or release updates.

Import accepts explicit-path v1 JSONL and new versioned observation JSONL/OTLP
profile only. Validate independent records, drop/count unallowlisted fields
before persistence, keep original IDs/unknown provenance/role contract; immutable
source, no transcript/Markdown/v3/archive scanning. Each accepted batch atomic;
summary reports accepted/duplicate/invalid/unsupported/dropped/unresolved counts
and safe line numbers. Reimport/live dedup share identity.

## 10. Verification strategy and acceptance coverage

No validation is claimed by this design. Future authorizations use repository/
owned scratch roots, explicit temporary home override, isolated Compose name/
ports/data and unmodified host provider/security/permissions. No OS matrix.
Runtime helper tests stay unittest/stdlb; isolated receiver tests run under its
approved container requirements. Never install them into `tools/` or host.

| AC | Planned executable/observed evidence |
|---|---|
| 001, 007 | Concurrent semantic writers + unchanged v1 validate; source/recorder/native unknown/pending provenance and invalid-correlation fixtures. |
| 002, 011 | Two same-name projects/same work, worktrees/move/copy/explicit conflicts; concurrent invocations, once-only startup, lease crash/reclaim, no readiness wait, acknowledged warning recurrence across sessions/projects. |
| 003, 005 | Outbox restart, missed local ack, receiver crash before/after commit, disconnect, duplicate/conflict inside and across batches, 429/Retry-After, partialSuccess, singleton oversize, denied Docker/network/write; fake clocks assert bounded attempts/no sleeps. |
| 004 | Same safe semantic fixture → unchanged `telemetry.py report --format json` vs SQL queried through Grafana datasource; compare equivalent process/legacy fields only. Independent numeric expected values for every new measure and all filter populations. Exclude automatic gate verdict. |
| 006 | Compose config published IP assertion, actual authorized Docker bindings/listeners, database port absent; no context/security changes. |
| 008, 034, 035 | A3 pre/post UI review; manual keyboard/focus/contrast/targets/1440×900/1024×768/390px and 200% zoom. Native controls not assumed compliant. Browser automation remains not authorized. |
| 009, 010, 021–023 | Clean scratch Compose provision, two versions/two projects/all filters/unknowns/old data; Grafana health/datasource/dashboard APIs and actual `/api/ds/query` execute stored SQL with variable/time scopes. Assert fixed UIDs, links, disabled auto-refresh and restart persistence, plus manual first-access navigation. |
| 012, 020 | Per-harness dry-run/decline/stale consent/conflicts preserving unrelated config. Versioned native integration run with real provider reported usage before claiming observed support; approved existing trust only. No synthetic fixture masquerades as native capture. |
| 013, 025, 026 | Source inclusive/disjoint token fixtures, parent totals+children, forwarded usage/accounting receipts, compaction/auxiliary, native defaulted zero vs reported zero, late revisions, mixed PC/non-PC and delayed/coarse correlation. |
| 014, 027, 028 | UTF-8/Unicode codepoint edge fixtures, entry vs request context vs handoff bytes, distinct retry transfers, logical switch/same-session/fork/recreate/resume/compact/unknown. SQL graph edges exactly equal evidence rows; trace table parity and no implied edges. |
| 015, 024, 029 | Overlapping spans/actors, valid/negative/open pairs, human wait union with partial coverage, retries vs iterations vs tool dispatch, median/nearest rank and n/N/null. |
| 016, 030 | Two executing runtime manifests/commits while consumer HEAD changes; old v1/v2/unknown role contracts and unknown legacy runtime preserved; compatible historical/cohort populations and descriptive copy. |
| 017, 031, 032 | >30-day data after stop/start and source deletion; full/read-only DB, status as-of vs query range, old values/loading/errors/empty/no activity distinction; no TTL/download on normal restart. |
| 018 | Explicit-path import with valid/invalid neighbors, repeated import/live collision, dropped unsafe fields, unmapped historical provenance, immutable source and safe line-number summary. |
| 019, 033 | Synthetic secret/content/path/error markers injected into every native/legacy/size/handoff/tool input. Scan newly persisted queue/DB/OTLP/Grafana frames/status/errors for plaintext and content-derived fingerprints; ensure no raw native persistence. |
| 036 | Explicit/delegated/unknown closure fixtures, later corrections outside range, avoidable/new-information classes, post-DONE components, no duplicated correction/rework usage or unsupported cohort filter. |

Numeric cross-source fixture baseline: Codex/Copilot I=1000 (cache-read 600
included), O=200 (reasoning 80 included) → T=1200, not 1880. OpenCode disjoint
input=400/cache-read=600/cache-write=0/output=120/reasoning=80 → normalized
I=1000/O=200/T=1200, qualified defaulted zeros. Parent reconciliation 1200 plus
these child observations must not contribute 2400 to one logical measurement.
Request context estimate=800 and handoff bytes=256 remain different panels.
Add failures/missing data where no total can be derived.

Global verification before QA retains repository commands:
`python3 -B tools/check_layout.py`,
`python3 -B tools/build_adapters.py --check`,
`python3 -B -m unittest discover -s tests -t .`, plus explicit native build/
fresh-check context for new adapter inventories. Source fixtures and Docker
tests do not prove installed harness/provider behavior.

Native evidence per harness must record exact installed CLI/API/plugin/provider/
model versions, consent/trust, sanitized request IDs/source counts, accounting
mapping, scope/auxiliary coverage and unavailable fields. A1 must arrange any
additional native run authorization/available harness; lack of one leaves
AC-012 open, never “PASS from fixture”. Copilot teardown budget may be 1 s;
persist continuously at event boundaries, do not rely on exit drain. A7 uses a
fresh non-producing validation context; A8 remains separate from producers.
Manual visual validation mode, E2E status `not_authorized`, manual owner A3/A7
must be recorded by later validation planning.

## 11. Technical decisions (A4-owned)

| ID | Decision / alternatives | Evidence | Confidence |
|---|---|---|---|
| TD-OBX-001 | Propose PostgreSQL+first-party SQL datasource, not SQLite plugin/HTTP bridge or multi-signal stores. | PRD durable ack/cohort/filter contract; official Grafana PostgreSQL/provisioning docs; SQLite plugin security README; dependency comparison. | high 0.90, contingent committee |
| TD-OBX-002 | Three-service stack, thin in-container receiver commits final store before ack; no Collector/broker/host transporter. | PRD 746–771; OTLP standard explicitly does not guarantee multi-hop final-store ack. | high 0.93 |
| TD-OBX-003 | Reuse stdlib `json`/HTTP/sqlite3 for host, isolated Gunicorn/Psycopg/protobuf dependencies only in service package. No ORM/web framework needed for two endpoints. | STD-STK-001; PRD 793–800; official generated schema/HTTP/DB adapters. | high 0.88, security gate open |
| TD-OBX-004 | Separate observation schema, immutable history/current views and explicit extended report; v1 unchanged. | PRD 554–590 and current Schema/Dataset/report. | high 0.96 |
| TD-OBX-005 | Durable local receipt before send, batch atomic dedup, local ack before cursor; partial/permanent errors retained and blocked. | PRD fixed delivery contract; SQL transactions and unique keys. | high 0.95 |
| TD-OBX-006 | Versioned native mappings/dispatch bindings; coarse truthful attribution, no transcript inference or raw exporter. | Tagged V2/Codex/Copilot sources; PRD source/accounting/privacy contract. | high for design 0.90; native support unverified |
| TD-OBX-007 | Required trace tables + state timeline, optional native SQL Node graph; no graph plugin/query service. | AC-028, wireframe optional graph; Grafana node graph frame/refId API. | high tables 0.94; graph fit 0.82 pending actual frames |
| TD-OBX-008 | Version-pin and prepackage externalized PostgreSQL datasource; suppress update/telemetry/download-on-start behavior. | Grafana 13.2+ docs, 13.4.0 defaults, catalog signed 14.1.0 package. | high 0.92 |
| TD-OBX-009 | No tokenizer/OTel SDK/ORM/HTTP query bridge in stdlib tooling. Optional size estimate only; use generated proto messages in receiver. | PRD fallback size formula; native-first dependency rule; stdlib constraints. | high 0.95 |
| TD-OBX-010 | Build proposal around vertical offline→query and per-harness scenarios, not layer-only stories. | `core/delivery.md`, shared resources/files above. | high 0.96 |

W3 feasibility remains valid. Explicit v2 superseding decisions:

| ID | Supersedes | Current proposal and reason |
|---|---|---|
| TD-OBX-011 | Original OpenCode npm choice / §4 boundary | D1 `use-framework-native`: local ESM default export, no npm runtime/lock. Docs V2 + loader 2.5.0 accept the object without `define`. |
| TD-OBX-012 | Original Codex receipt assumptions in PO-2 | D2 native local stdio MCP issuer + synchronous hook join, §13/ resolution §4; PostToolUse has no thread_id and Bash is not Code Mode. |
| TD-OBX-013 | Incomplete TD-OBX-008 packaging controls | Grafana derived profile: no Jaeger load/package, no startup/catalog installs, exact Alpine libssl3/libcrypto3 3.5.10-r0 delta. |
| TD-OBX-014 | Incomplete TD-OBX-003 HTTP/health policy | Sync two-worker kill timeout, bounded parser/queue/DB, safe OTLP Status and authenticated pre-send challenge + ownership, §14. |
| TD-OBX-015 | §8 preliminary fit request | Incorporate delivered A3 §§4–9; preserve actual manual gates, §15. |

## 12. Residual gates and handoff

1. **W4.2 open:** A5/A7 rejected the original, iteration 1, preserved verbatim.
   `dependency-resolution-v2.md` closes requested definition deltas for a new
   attributable review of this exact revision, within the same correction loop.
   Current gate decision remains `continue-search`; no unanimity/adoption.
2. **W4.3 pre-fit delivered:** A3 `ui-ready-for-visual-implementation` with no
   blockers. Actual reflow/accessibility/manual post-review remains pending.
3. **W4.4/5 future:** joint A2/A4 vertical slicing and exact interfaces/ownership,
   definition-backed AC mapping, shared-resource serialization. No stories yet.
4. **W4.6 future:** A2 freshness and A1 plan presentation/go-ahead before W5.
   Original request to implement is not used to skip this specific plan gate.
5. **W5/W6 evidence pending:** actual Docker/Grafana query path, atomic durability,
   privacy and per-harness/provider native capture; no native “supported” claim
   until AC-012 evidence. No global current-copy install as a test shortcut.
6. **Standards status:** valid; no historical metadata blocker. Isolated service
   deps do not change the stdlib tooling stack. If committee interprets
   STD-STK-001 as prohibiting *all* product container dependencies, stop and
   seek a separately approved scoped clarification/exception; do not weaken it.

Return to A1 with this design and `dependency-resolution-v2.md`; no PRD/PID edit,
new readiness round, deployment, code or commit is requested by this handoff.

## 13. Responses to Product Owner (A2)'s planning input

Read `product-acceptance-input.md` (235 lines), especially outcomes, common
obligations, §7 technical questions and §8 non-conformance boundaries. Its
28-requirement/36-AC/8-UC mapping remains the product acceptance input; no
outcome, evidence obligation or proposed scope is weakened here. These are
technical responses for co-construction, **not** stories or PO confirmation
of a `story_content_ref`.

### PO-1: receiver, store and query

TD-OBX-001/002/005/008 and §§3/5/6 resolve the proposed final-store transaction,
atomic dedup, full-success-after-COMMIT and real SQL query route. Exact stable
image/plugin/library pins are in dependency-resolution-v2, subject to W4.2. No TTL,
expiry/partition drops or read-source dependency; fault/restart/query V2-P3
must use real PostgreSQL/receiver, not the V1 mock. Approval/security evidence
is open, not backend semantics or a fictitious Grafana endpoint.

### PO-2: concrete native bindings and dispatch-time ownership

Freeze one common `pc_binding.v1` record:
`binding_id, invocation_id, project_id|unresolved_invocation_id, work_id?,
actor_id?, role_identity_contract?, workflow_id?, step_execution_id?,
logical_context_id?, native_source_instance_id, native_session_id,
native_thread_id?, native_agent_id?, effective_start, effective_end?,
native_start_cursor?, native_end_cursor?, binding_basis, runtime_provenance`.
Producer knows its own logical role; observer supplies native IDs from host
execution context, never by reading conversation labels. Native ID shapes
are validated or replaced with registered opaque IDs. Ambiguous overlapping
bindings cannot assign native consumption to the latest role.

Provide a combined producer path, not separate measuring inference:
`observability.py semantic-record --input` calls existing v1 `telemetry.record`
and appends a safe observation/binding request. Existing `telemetry.py record`
callers/default output remain unchanged. The combined command returns only a
`pc_binding_receipt.v1` with opaque receipt ID, invocation/step IDs and outcome;
the receipt is first committed locally with expected project/producer contract.
Native integration acknowledges that receipt against actual host tool/session
context; receipt replay is idempotent. This binds at ordinary existing
step-start/semantic recording, not one new model request per measurement.

The combined path first validates/selects **safe semantic metadata**, including
bounded/registered replacements for content-like legacy identifiers, before
its own v1 append as well as before observation persistence. It must not pass a
raw `reason`, path-like evidence/ref, tool body or arbitrary error into v1 and
only sanitize afterwards. Required unsafe source fields give a safe validation
failure or require an explicitly valid opaque reference, not silent semantic
invention. Legacy files/default standalone callers keep their existing contract;
historical unsafe fields are source input only and are never exported wholesale.

| Harness | Registration and source dispatch | Late/ambiguous/failure behavior |
|---|---|---|
| OpenCode | Plugin offers PC-owned metadata/semantic recording tool via native `ctx.tool.transform`; execute context supplies actual session/message/tool call identity. `invoke` or step-start wrapper registers receipt and logical context. At `session.step.started`, freeze applicable binding with assistantMessageID and durable sequence; ended/failed reuse that key. Public auxiliary usage retains its evidenced source/session scope. | Context hook may lack request identity; do not equate its current role to later usage. Late ended events use frozen message binding. Tool/step retry carries its own ID. Unknown simultaneous or pre-registration usage stays coarse/excluded with reason. Plugin instance location is not session project. |
| Codex | PC-owned approved local **stdio MCP** semantic tool selects metadata and calls the combined recorder; Codex injects `_meta.callId/sessionId/threadId` at dispatch. Sender commits receipt against those IDs, approved registration/revision and source instance, not model arguments. Synchronous PostToolUse validates its exact MCP server/tool and complete own CallToolResult/structuredContent, session_id+turn_id+tool_use_id against the unique committed issuer receipt. PostToolUse has **no thread_id**; resolve issuing thread from verified native MCP metadata, never copy session→thread. Freeze next PreModelRequest by source instance+thread_id+request_id+attempt_number. | Root, ThreadSpawn and hosted issuer rules, receipt negative matrix and ordering are fixed in resolution §4. Bash strings/Code Mode objects/arbitrary stdout are never binding inputs. Late usage uses start snapshot, no retrospective binding of the request that invoked registration. Unknown locality/registration/issuer, mixed or incompatible scope is excluded/coarse at evidenced scope; actual model hooks still capture PC-qualified counters. |
| Copilot CLI | PC-owned native tool registered through the CLI-owned extension's `joinSession` tool definitions wraps the same helper and gets actual current session context. Root invocation/step receipt is verified locally. Native `assistant.turn_start` can freeze an evidenced logical-turn binding; `model.call_finished` supplies a logical-dispatch outcome/duration with turnId. Usage uses its own accounting/API/event identity. **The researched event schema has no `model.call_started`, and assistant.usage does not universally expose turnId; do not assume a usage→turn join.** | Baseline usage remains source-session/native-agent/work scoped where PC-only ownership is evidenced; exact PC-step/actor usage requires additional supported keyed evidence, otherwise coarse/unattributed. A shared native session used by several PC works cannot donate the same usage to each work. `agentId` is not a PC actor, parentId is chronology not causal request parentage, and accounting sequence arriving late is not a dispatch timestamp. Model-call counts retain logical-dispatch count_basis, not provider HTTP attempt count. |

The Codex path is selected, not an unspecified future wrapper choice.
`dependency-resolution-v2.md` §4 fixes its MCP 2025-06-18 subset, approved local
registration evidence, native issuer join, receipt consumption and PC interval
rules. Only a whole known MCP result is decoded in memory (one compact own
receipt); unknown wrappers, stale approval or missing source identity degrade.
No shell scripts/results or transcript are searched; no raw output is archived.

Every native request freezes scope before dispatch where API permits. The first
bootstrap model request may precede explicit invocation registration; unless
native invocation/skill metadata establishes PC origin, it is not silently
back-attributed. Record that initial capture gap and do not ingest unrelated
session aggregates to hide it. Automatic helper registration associates PC work
without manual project enrollment, but does not promise universal source
coverage. All-unavailable fixtures cannot discharge AC-012: actual integration
with observed native usage remains required per supported announced harness.

### PO-3: F versus F+V1; vertical value and shared interfaces

**Recommend merging discussion group F into V1** for joint slicing. The schema
and ledger alone are enablers; a demonstrable first outcome is offline/noDocker
record→reopen→status→bounded replay against a contract receiver, with warning
ack and minimal identity continuity. Its acceptance explicitly does not claim
PostgreSQL durability or complete Grafana/native support.

Next build a consultable real ingestion→SQL→Grafana scenario with two safe
projects and visible coverage. A narrowly named ingestion milestone may prove
durable queryability but cannot claim V2-P2/six-perspective first access. V3/V4
should each deliver their report/query + visible detail/analysis capability over
that stable path. A6 owns composing the first-access navigation/provisioned UI
as those capabilities land; full V2 acceptance depends on all six complete
perspectives and A3 review, not placeholder panels or a final layer-only
“integration story” that contains all product value.

V1's schema/binding/source keys/safe error/receipt/OTLP profile and outbox API
are shared dependencies of VO/VC/VP. V3/V4 consume normalized observations,
metric definitions and current-measurement SQL views, not host-specific raw
events. V5 consumes the same identity/dedup/provenance model; minimum identity
and restart-safe history cannot be deferred from V1/V2 to V5.
These are recommended discussion boundaries only. Final sequencing, exact
stories and planning_version=2 agreements still require A2/A4 after W4.2/3.

### PO-4: extended report, units and independent expected oracles

`pc_extended_report.v1` is the proposed explicit output schema of
`tools/observation_report.py`: metric ID, value/null, unit, numerator,
denominator, eligible count, missing count, source/coverage/reportedness,
attribution/accounting basis, applied/inapplicable filters, occurrence vs
closure-cohort range, cutoff and runtime/role provenance. Input selection and
cutoff are explicit; legacy `report` continues emitting telemetry_report.v1
with its original formulas and diagnostic verdict.

`metrics.v1.json` declares OTel-compatible descriptors as well as definitions:
metric name/unit, sum/gauge/histogram projection, temporality and bounded
dimension allowlist. Work/session/request/context/trace/span IDs are retained
in log/span detail, never metric labels. Completed step/request intervals map
to spans, semantic facts to span events, unpaired facts to logs, counts/
distributions to metric projections. Projections reference their observation
IDs for reconciliation and are not additive new facts. Contract tests validate
standard generated-message shapes and metric labels without adding separate
receiver transports or new query stores.

For **every PRD metric dictionary row**, propose check-ID family
`OBX-ORACLE-<metric-id>` with independently authored expected observation sets,
n/N/null/missing results and corner-case arithmetic. A7 owns independent
validation of those oracles; implementers must not generate expected outputs by
calling SQL or the Python report under test. A2 owns product populations/
applicability, A4 resolves SQL/Python type/cutoff contracts, A5/A6 implement and
run focused tests, A8 reviews actual changes separately.
PO fixtures VO-P1 (I=1700/O=280/T=1980), inclusive VC-P1, VP-P1 leaf1500,
global1800/coarse300, UTF-8 `á🙂`=6 B, overlapping durations 15/20 s and
closure1000+late correction200=1200 are explicit independent expected cases,
in addition to this architecture's examples. Query parity is necessary but
cannot substitute for these oracles.

### PO-5: sandbox and non-conformance boundaries

Reserve `.productcoach/tmp/<work-id>/validation-sandbox/` for future authorized
tests, with subdirectories per stack/native fixture, unique Compose project/
loopback ports and explicit observability-root override. Native host config/
state homes must also be explicitly isolated using **documented installed**
options, not guessed environment variables or real global config edits.

- OpenCode: scratch project's plugin/config with an authorized private
  `--standalone` service; isolate documented XDG/config/data roots when needed.
  Do not attach test glue to this live shared service or live project plugins.
- Codex: documented `CODEX_HOME` pointing at owned scratch plus scratch
  trusted project hook source, ordinary native review/trust. No
  `--dangerously-bypass-hook-trust` or copied credential files.
- Copilot: documented `COPILOT_HOME` scratch and scratch project extension
  source; maintain host-injected API. Experimental extension support, existing
  managed trust or approved activation must be explicit; no global feature/
  sandbox/security switch. CLI docs deprecate `--config-dir`, so do not design
  around it when `COPILOT_HOME` is available.

These are environment proposals, not commands run or native acceptance proof.
Fake HOME/event injection/packaging/listing can prove controlled discovery and
preservation behavior only. Real provider usage may require authorization or
credentials not available in a clean sandbox; do not copy credentials, alter
providers or infer permission for paid model requests. If representative
observed usage cannot run under the existing authority, AC-012 stays
`pending_not_run` and A1 receives the exact needed authorization/environment.
`fixtures_pass`, `stack_verified`, `native_observed`,
`visual_review_approved` remain distinct states.

### PO-6: visual fit and actual manual-evidence owners

W4.3 pre-fit delivered by A3 as recorded in §8/15. Later responsibility split: A6
captures actual first-access/navigation/state/viewports/zoom evidence from the
authorized local stack; A3 performs pre/post visual and keyboard/contrast/
target/reflow review; fresh A7 independently validates applicable functional
and accessibility criteria/evidence. If native UI tooling/manual access is
unavailable, A1 must arrange an authorized operator and record the assignment;
do not make the stakeholder an unagreed test owner or mark static JSON/wireframe
as actual visual evidence. Browser/E2E automation remains not authorized.

Common PO obligations Q-PRIV/HONEST/LIGHT/DUR/COMPAT/VIS/DEP/NATIVE are single
definitions referenced by each affected facet above, not cloned end-to-end AC
in each layer. No final PO `planning_agreement`, `po_ref` or content approval
is recorded or inferred from this input; A2 will read definitive contents.

## 14. Frozen v2 receiver, authentication and packaging policy

These are mandatory proposed implementation contracts, not executed tests.
Resolution §§3/5–7 supply exact artifact pins and primary-source traceability.

### Connection occupancy and safe errors (SEC-HTTP-04)

- Gunicorn `worker_class=sync`, `workers=2`, `threads=1`, `timeout=5`,
  `graceful_timeout=5`, `backlog=8`, `keepalive=0`. No gthread/async/extras,
  reuse_port, HTTP/2 or fourth proxy. Each sync worker accepts/processes one
  blocking connection and closes it; it does not heartbeat during that request.
  Arbiter kills a silent worker with SIGABRT, then SIGKILL if still present.
  This bounds pre-auth/header/body occupancy by worker silence timeout plus
  arbiter/scheduling/reap delay, **not an exact 5 s request SLA**. Two occupied
  workers can deny service until recycled; a continuous local flood can keep
  denying it. Queue is nominal kernel backlog 8 (OS may round), not eight active
  requests or a bound on kernel connection residence; client total deadline 1 s
  also covers queue wait. No infinite retries/waits on the helper path.
- `limit_request_line=2048`, `limit_request_fields=16`,
  `limit_request_field_size=2048`; strict default parser, no permissive obsolete
  folding/case/spacing flags. `forwarded_allow_ips=""`, no proxy protocol,
  forwarded auth or alternate method headers. Validate exact Host endpoint,
  path/method, Origin and auth before reading/decoding body.
- Only fixed Content-Length, 1..262144 encoded bytes for logs; no
  Transfer-Encoding, CL+TE, duplicate/ambiguous length/auth/encoding or chunked
  profile. Gunicorn rejects malformed HTTP; application rejects unsupported
  profile. Read incrementally, stop at declared/encoded cap and require exact
  length; identity or one gzip member only, decompressed cap 262144, no trailing
  data/concatenated members/bombs. Reject unsupported media/encoding.
- Before object construction enforce JSON depth ≤16, individual string ≤8192
  UTF-8 bytes, numeric lexeme ≤20 characters; reject duplicate keys, nonfinite
  values and invalid UTF-8. Then enforce ≤100 records, bounded resource/scope
  lists and PC ID/type/enum rules. Unknown OTLP fields are not retained, but
  still consume these lexical/memory budgets. No parse-after-unbounded-read.
- DB connections created after fork, at most one per worker; fixed DSN from
  stack secret only. `connect_timeout=1`, `statement_timeout=2000ms`,
  `lock_timeout=250ms`, `idle_in_transaction_session_timeout=3000ms`,
  `transaction_timeout=3000ms`. Pool/extras not selected. Fsync/WAL and atomic
  commit/dedup remain §6; client/worker death never implies successful ack.
- WSGI errors use `application/json`, fixed google.rpc.Status JSON profile
  `{"message":"<safe_enum>"}`, no details/code object dependency. Mapping:
  400 `invalid_request`/`record_conflict`, 401 `unauthorized`,
  403 `forbidden_origin`, 404 `not_found`, 405 `method_not_allowed`,
  413 `payload_too_large`, 415 `unsupported_media`,
  429 `busy`, 503 `store_unavailable`, 500 `internal_error`.
  Retryable responses may add fixed safe Retry-After. Never raw exceptions,
  SQL/DSN/headers/body/reflected values. HTTP parser rejection or killed worker
  may disconnect before WSGI; that is uncertain delivery, not a conforming OTLP
  error body. Success remains only post-COMMIT 200 `{}`; no partialSuccess.
- Disable access/body/query logging and core dumps. Receiver/Gunicorn error
  sink emits only allowlisted event codes, status, counts and worker IDs,
  never arbitrary original `LogRecord` message/args/exc_info. DB statement/
  parameter logging off; Grafana query error details are safe fixed SQL
  errors/identifiers, not payloads. Validate all three error surfaces with
  synthetic markers. Do not promise stock logging safely sanitizes exceptions.

### Authenticate before sending (SEC-DEP-01 review §6)

Use stack-private, independent 256-bit proof key Kproof and ingestion key Kingest
(directories 0700, files 0600; no provider credentials). A public health response
only diagnoses readiness. Before each bounded drain:

1. Hold the stack lifecycle lease through challenge/send so approved PC stop/
   upgrade cannot release/reassign the port. Verify via bounded read-only Docker
   inspection the registered immutable container ID/start generation, reviewed
   definition label/hash, expected receiver mount/config identity, running state
   and exact `127.0.0.1:4318` publication. Unknown/conflicting ownership blocks
   the drain; do not repair/start a foreign occupant.
2. Send only a fresh random 32-byte nonce to fixed `POST /pc/challenge`, no
   Authorization, capability, project/work IDs or observations; no ambient
   proxies/redirects. Challenge body ≤256 B, response ≤1024 B, same HTTP bounds.
   Server returns nonce, instance, definition revision, contract and HMAC-SHA256
   of their canonical fixed tuple with domain `pc-server-proof.v1`, using Kproof.
   Verify nonce/context/MAC using stdlib constant-time `hmac.compare_digest`;
   use once within 1 s and recheck same running/published container generation.
3. Only after proof+ownership success send the logs request with Kingest in
   Authorization, never in URL. Receiver verifies auth constant-time before
   body processing; separate proof key never leaves helper/receiver. No secret
   is sent to authenticate the server. Failure leaves outbox intact.

Challenge and send are separate HTTP connections (sync worker closes each).
HMAC is not encryption/TLS nor channel binding: lifecycle ownership is required
as well, not a reusable health ticket. This profile rejects a preexisting fake
listener and prevents approved lifecycle rebind during send; it does not promise
security against hostile same-UID/Docker-admin lifecycle races or local network
interception. Such principals can read keys/control the stack and are outside
the single-local-user threat boundary. If verified exclusive publication cannot
be established, no observation/capability send, even after a valid old proof.
No new generic crypto protocol/library, daemon or native credential integration.

### Immutable Grafana package and license contract

Keep Grafana 13.4.0, but **not its unmodified runtime closure**:
omit any package/manifest with plugin ID `jaeger`, set
`[plugins] disable_plugins=jaeger,grafana-assistant-app`, no Jaeger datasource.
The real Jaeger plugin ID is `jaeger` (tagged docs), not
`grafana-jaeger-datasource`. Preinstall disabled, preinstall_auto_update false,
preinstall/preinstall_sync empty, GF_INSTALL_PLUGINS absent, plugin admin off,
unsigned allowances empty. PostgreSQL 14.1.0 is copied/verified during build,
never installed on startup; catalog mutation/download paths disabled.
Analytics/update/plugin-update checks, Assistant/Cloud migration/Faro outbound
instrumentation/export are disabled. Package inventory must prove no Jaeger
load, not just a hidden panel/button.

Only OS delta: libssl3 and libcrypto3 **3.5.10-r0**, verified APKs per target,
offline signed install without floating upgrade; every other OS package held
to the pinned base inventory. Derived image digest/inventory recorded after
approved build; missing artifact/signature/inventory discrepancy stops packaging.
CVE-2026-88965 is fixed in 13.4.0; CVE-2026-89048 and CVE-2026-111006 are
mitigated by eliminated preconditions, **not** claimed fixed or scanned clean.
Exact recipe/hashes and source/notices/replacement duties: resolution §§3/7.

## 15. Incorporated A3/A6 visual contracts and manual gates

- Preserve all eight §8 UIDs and matrix in A3 §4: overview balances process/
  quality and known consumption; perspectives cover process/results, tokens,
  contexts/handoffs, time/calls, history/versions, coverage/status; detail gives
  work/step/request and logical/physical trace. No placeholder-only perspective
  or last integration story carrying all first-access acceptance.
- Same named selectors across dashboards, IDs as values, unique qualified
  labels, initial All truly global. Unknown/legacy distinct from All.
  Incompatible chained selection remains visible invalid/empty, never silently
  reset to first project/work. Use repeated `var-X=value` parameters for
  multivalue, URL encoding, `from`/`to`/`timezone`, not ambiguous CSV.
- Detail-focus variables (`focus_project`, `focus_work`, `focus_step`) are
  distinct from inherited analytical filters. Header shows both. Return links
  preserve current inherited filters and time/timezone; changing filters in
  detail updates visible scope. Reset explicitly All/30d UTC. All-history start
  is minimum relevant occurrence/closure/fallback, not ingest time; empty store
  has explanation and absolute-range alternative.
- Every result frame carries its own `query_as_of`, effective range, filters,
  population and applicability **in the same response**. Old frame labels stay
  with old values during refresh, never replaced solely by new variable titles.
  Status uses separately declared latest-known/as-of scope independent of the
  analysis range and reports dimensions it cannot honor. Unsupported cohort
  actor/model filter returns `not_applicable`, not silently unfiltered numbers.
- Coarse exclusion warning is calculated at the same superior scope with only
  unsupported actor/step dimensions removed; it cannot filter away its own
  coarse rows then report zero. Leaf1500 + nonoverlapping coarse300 → known
  global1800; actor1500 with300 excluded; parent1500 not added. No unknown
  volume invented. Ratios sum n/N, not means of percentages; percentiles
  recomputed over full population, not averages of percentiles.
- Visible metric tables give value/null, unit, n/N/missing, method/population,
  source/accounting/reportedness/coverage/attribution, reason and filter status.
  Null/N=0/unknown/defaulted zero differ. No fill(0), last-non-null masking,
  interpolation or reducer replacing SQL formulas. Bounds/row truncation visible;
  full-population aggregates computed before limit. Bytes/KiB, context-size,
  transfer bytes and consumption stay separate. Open starts count as executions,
  not completed duration; waits subtracted only with complete actor coverage.
- Explicit states: loading, old result while refreshing, empty store vs empty
  selected population, safe query error, native/estimated/partial/unavailable/
  unattributed, stale/late, degraded/denied/declined, disabled/not-applicable,
  legacy and backlog/storage unknown. A status row is not a measured record.
  No SLA inferred from inactivity, zero implied by missing data or bypass-trust
  buttons. Refresh SELECT only, auto-refresh off; outage uses local PC status.
- Required accessible trace tables include full source/target/evidence IDs,
  time/base, logical/physical layer, relation, project/work/step/request,
  native context/epoch if known, actor+contract, recorder/source, size/unit,
  attribution/status/reason. No inferred edges/lifecycle from coexistence or role
  switch. Node graph remains optional and may be omitted without replacement.
- Manual gates unchanged: `planned_manual_visual_plus_non_e2e_contract_checks`;
  E2E/browser automation `not_authorized_not_run`. A6 captures real evidence,
  A3 owns post-review/visual decision, fresh nonproducing A7 validates
  independently, A8 retains code-review authority. No assigning stakeholder
  manual tests without agreement. If no interactive access, A1 arranges an
  authorized operator; evidence remains pending meanwhile.
- Carry A3 VIS-01..07: actual eight-view first access, filters/detail/back/reset,
  arithmetic/provenance/cohort oracles, trace/lifecycle/time, every state and
  privacy/error fixture, keyboard/focus/Escape/labels/no traps, 1440×900,
  1024×768, 390 px, zoom200%, measured AA contrast and 24px targets/spacing.
  Record actual versions/theme/fixture/query scope/operator and expected vs
  observed. SQL/URL/API tests do not prove keyboard, reflow or visual quality.
  Static wireframes are fit evidence only, not post-implementation approval.
