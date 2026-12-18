# S1 produced interface baseline — pending independent A8 review

Work `PRD-product-coach-v4-observability-export-01`, story content
`sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`.
Schema/API owner S1. Changes by consumers require A4 reconciliation, not silent
extensions. This is producer documentation, not acceptance or an A8 verdict.

## Authority and separation

- Project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Operating ProductCoach root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
- Live schema/tools/skill changes are the product, not in-flight instructions.
  No frozen files, provider/trust settings, global/home installation or git index
  have been changed. S1 runs sequentially, uncommitted.

## Schema and pure functions (`tools/observation_contract.py`)

`core/schemas/pc_observation.v1.yaml` owns the closed envelope, seven payload
unions, runtime, binding, receipt, per-counter reportedness and safe-code lists.
All UUID handles use canonical nonzero UUID strings. OTLP IDs use nonzero
lowercase 32/16 hex. Required unknown custom/content-like identities reject;
do not truncate/hash content or silently create semantic identity/actor.

- `validate(observation)`, `validate_binding(binding)`,
  `validate_receipt(receipt)`, `validate_runtime(provenance)` return the validated
  object, or `ContractError` containing a fixed schema-owned code.
- `safe_semantic(event, registered_work_id=None)` selects known safe v1 metadata; drops optional
  free-text/custom fields, rejects unsafe required fields, validates with original
  strict v1. A semantic event still requires its producer's actor.
- `canonical(value)` is sorted compact UTF-8 JSON equality, not a content hash.
- `parse_json(bytes)` bounds bytes/depth/string/number lexemes, rejects duplicate
  keys, invalid UTF-8/nonfinite numbers. Limits: 262144 B, depth16, string8192 B,
  numeric lexeme20. Native adapters select safe fields BEFORE piping anything.
- `usage_totals(payload)` derives comparable I/O/T only with known operands and
  inclusion semantics. Reported T stays in payload, including mismatches.
  Parent/aggregate accounting scopes are reconciliation, not additive leaves.
- `measure_size(text, scope="pc_pack_subset")` returns bytes/codepoints/
  `ceil(codepoints/4)` with `char_div_4_unicode_v1`; retains no input/hash.
- `otlp_logs(records)` emits ONLY fixed OTLP/HTTP JSON logs: resource service.name
  product-coach, scope productcoach.observability/version1, canonical observation
  in body.stringValue, decimal-string nanosecond times, optional hex trace/span.
  At most100 records. Unknown native causal parentage is never synthesized.
- `metric_labels(observation)` returns ONLY kind/source_kind/availability/
  coverage/attribution_scope. IDs are detail, never metric labels. Projections
  are references to one source measurement, not new observation leaves.

## State API (`tools/observation_state.py`)

`State(path, clock=time.time, jitter=<0.8..1.2>)`; tests inject clock/jitter.
Private SQLite registry/outbox, synchronous FULL, transactions, busy timeout100ms,
schema user_version1 (unsupported revisions stop, no silent migration).

- `open_state(observability_root, project_root) -> (State, scope)` tries explicit
  `<observability-root>/state.sqlite3`, then explicit project fallback
  `.productcoach/observability/outbox.sqlite3`. No HOME resolution. Both denied:
  explicit pending metadata/error, no durable-success claim. Project fallback
  does not pretend to persist a global warning acknowledgment.
- `enqueue(observation, source_key=None, cursor=None) -> original observation`.
  `source_key` is an opaque stable native receipt/key. Optional cursor is exactly
  `{source_id: <same source_instance_id>, sequence: <nonnegative int>}`.
  Source replay compares selected metadata before substituting the original
  record/time. Same-key changed content without a valid explicit revision fails.
- Native dedup namespace is project/unresolved-invocation + source instance.
  Semantic namespace is project + safe work handle + original event measurement.
  `current_measurement(observation)` selects highest explicit revision, never
  arrival order; unknown ordering is visible. History remains immutable.
- `claim(limit=100, lease_seconds=2) -> {lease_id, records}` expires crashed
  in-flight leases. `release_tail(lease_id, keep)` returns unsent tail.
  `finish(lease_id, state, reason="none", retry_after=0)` commits local ack before
  advancing known source watermarks; never skips an earlier queued unacked cursor.
  States: pending/in_flight/acked/retry_due/blocked/uncertain_partial.
- `status()`, `record_state(record_id)`, `cursors()` expose safe local/as-of scope.
  Pending semantic intents remain separately visible.
- `warn(code)` / `ack_warning(code)` use stable global code + pc-warning.v1,
  independent of project/session/release. Display is NOT acknowledgment.
- `acquire_lease(name, seconds)` / `release_lease(name, owner)` are durable CAS
  leases (startup/lifecycle); `lease(name, seconds)` is the synchronous context
  manager. Startup workers retain the explicit owner after invocation returns.
- `map_otlp(project_namespace, logical_trace_uuid, logical_span_uuid)` persists
  random collision-checked stable namespace mappings.
- `register_native_id(source_instance_uuid, kind, native_id)` maps validated
  host UUID/hex/prefixed ID shapes to opaque UUIDs. Aliases stay private, not in
  observations; arbitrary labels, paths, account names/content are rejected.
- `register_work(project_namespace,work_id,project_root)` resolves an explicitly
  named existing canonical `docs/product/v4/PRDs/<work_id>.md` to a stable opaque
  handle, or accepts an existing `PRD-<UUID hex>` handle. No directory scanning.
  Raw work aliases remain private; the public receipt includes its opaque work_id.
- `bind(pc_binding.v1, event_id=None)` commits an idempotent binding receipt.
  Invocation/project/runtime must match. `unbind(binding_id,effective_end)`
  cannot reopen an ended interval.
- `acknowledge_binding(receipt, issuer)` requires the committed whole bind
  receipt and exact source/session/thread/call/registration tuple. Native
  trust/locality/channel verification is additionally the adapter's obligation.
- `snapshot(binding_id, request_id, attempt, require_ack=False,
  dispatched_at=None, native_cursor=None)` freezes dispatch metadata. Explicit
  cursor bounds require a cursor. Ended/ambiguous scopes cannot create a new
  precise snapshot. Late/replayed requests retain the original one.
- `observation_scope(observation)` checks explicit native binding/source/session;
  actor/step attribution requires the persisted matching dispatch snapshot.
  No cwd/time/current-role inference. Coarse unknown actor is valid at evidenced
  scope, not allocated to steps or copied between works.

## Recorder, client and CLI (`tools/observability.py`)

`invoke(project,runtime_root,state,harness=...,explicit_id=None,lifecycle=None)`
returns a persisted invocation handle with identity/provenance/degradation.
Linked worktrees share git-common identity, not checkout/invocation. Move needs
inode/marker continuity with the old location absent; live copies, conflicting
markers and reused paths remain provisional/distinct. Paths stay private.
`runtime_provenance(root)` reads loaded-root runtime-provenance.json
(`schema:pc_runtime.v1`, version, role contract, optional commit/build UUID).
Source execution may read git only at that exact root; loose installed copies
stay unknown, never inherit consumer HEAD or the recorder's version.

`semantic_record(project,state,request)` accepts exactly
`{schema:"pc_semantic_record.v1",invocation_id,event,binding?}`.
Safe event/trace/span/context/model IDs are opaque UUIDs; safe v1 work reference
is `PRD-<UUID hex>` or kickoff. Existing explicitly named canonical PRD IDs also
resolve through register_work: their known work/trace are preserved for local v1
callers/default reports, and selected opaque IDs enter the observation body.
Semantic recording additionally verifies the explicit project against the
invocation's private project anchor. No legacy migration is performed.
Intent is committed before bounded
v1 append; then observation/binding and complete receipt are reconciled by stable
event ID. Cross-session replay retains the original invocation/provenance.
No native activation before both required commits. Return is one closed
pc_binding_receipt.v1; pending is not delivery/activation.

`observe(state,observation,source_key=None,cursor=None)` validates registered scope
before enqueue. `drain(state,transport,budget_seconds=2,clock=monotonic,
max_bytes=262144)` sends ONE due batch, never sleeps/polls. Explicit sync default
30s is a ceiling, not a requirement to drain. PartialSuccess → uncertain_partial;
permanent contract/permission failures → blocked retained; 408/429/502/503/504/
disconnect → persisted exponential jitter/backoff (initial~1s/cap5min) respecting
Retry-After. Oversize singleton stays blocked, unsent tail stays queued.

All CLI commands require `--project`, `--runtime-root`, `--observability-root`.
Commands in S1: invoke, semantic-record, bind, unbind, observe, sync, status,
start, stop, ack-warning CODE. JSON input is `--input -` (default) or explicit
metadata file. Stdin EOF wait≤250ms; usage/errors never reflect input/paths.
Observe optionally accepts --source-key/--cursor-source/--cursor-sequence.
Ordinary nonblocking v1 lock never waits; original standalone telemetry defaults,
strict schema and default report are unchanged.

### Exact S2 integration seams (not Docker implementation in S1)

- `lifecycle.check_start(timeout=0.25,startup_budget=10,lease_owner=<UUID>)` must
  return within health budget, scheduling any bounded≤10s startup off-path.
  Returns ready/starting/service_unavailable/docker_unavailable/permission_denied.
  Starting retains durable lease until worker release/expiry. No pull/build/
  upgrade/readiness wait at ordinary invocation. S2 owns actual lifecycle/setup.
- `Transport(endpoint,instance_id,definition_id,proof_key,ingest_key,
  ownership,clock=monotonic)` implements direct stdlib HTTP with no ambient
  proxy/redirect. Endpoint is exactly http://127.0.0.1:PORT (no user/path/query).
  Keys: independent private proof32 bytes and ingest64hex, never observations.
- `ownership()` is a context manager holding lifecycle ownership through send;
  yields `{generation: <immutable container generation>, verify: callable}`.
  `verify()` must affirm the SAME registered container/generation, reviewed
  definition label/mount and exact loopback publication, before/after challenge.
  Unknown ownership prevents even a connection. S2 supplies real inspection.
- Challenge POST /pc/challenge sends ONLY `{nonce:<fresh32-byte hex>}`. Response
  exact keys nonce/instance_id/definition_id/contract/mac. Contract pc-ingest.v1.
  MAC = HMAC-SHA256(Kproof, canonical JSON list
  ["pc-server-proof.v1",nonce,instance_id,definition_id,"pc-ingest.v1"]).
  definition_id is an opaque UUID for the approved definition revision.
  Verify constant-time, one-use≤1s and recheck ownership. Only then POST /v1/logs
  Authorization Bearer Kingest. Full ack ONLY 200 application/json `{}`.
- Connect≤250ms; complete send/challenge interval≤1s; a close-only one-shot socket
  watchdog also bounds trickle headers (it never transports metadata).
- S1 CLI start/stop report absent/unverified service honestly; sync with no
  installed provider retains retryable pending data. S2 wires the verified
  installation/ownership/lifecycle and its real final store into these seams.
  Setup/import/inventory generation are their planned later owners, not S1.

## Evidence conventions

Independent expected fixtures FIRST: fixtures/shared/{oracles,observation}.json.
Tests: test_contract/state/delivery/identity. Scratch roots explicit under this
work's validation-sandbox. In-memory HTTP contract receiver is NOT PostgreSQL
durability/native conformance. See S1-checks.json and S1-completion.md.
