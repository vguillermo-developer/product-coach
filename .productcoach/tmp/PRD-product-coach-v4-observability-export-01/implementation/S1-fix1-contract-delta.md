# S1 first correction — contract delta, pending A8

Read with the original `S1-contract-map.md`; do not replace its historical
attempt-1 content. Owner remains S1; original reviewed story/bundle unchanged.
Only existing F001–F004 obligations are corrected. No new dependency or issuer
verification mechanism.

## F001: checkpoint / storage-path continuity

- `State.coordinate(project_root)` checkpoints against that explicit project's
  `.productcoach/observability/outbox.sqlite3`, even while common state works.
  Common/project shared metadata are written in one attached SQLite FULL
  rollback-journal transaction. Supported journal profile is DELETE; unsupported
  profiles stop safely rather than silently weaken multi-file commit behavior.
- Private shared tables preserve project/work/checkout/OTLP mapping,
  invocation provenance, semantic intent/original receipt, binding and dispatch
  snapshots. Aliases never enter the observation body or status as paths.
  Conflicts are errors, never last-writer-wins or a second semantic identity.
- Local forward completion of a pending intent is reconciled only with the
  same intent, source identity and a matching persisted canonical observation.
  A bind completion additionally needs its exact committed binding receipt.
  This is proof of local recording, NOT final-store acknowledgment.
- Queue checkpoints preserve original record/body and delivery state. Verified
  local ack is propagated only for the same immutable fact with actual ack
  evidence; copying pending data never creates an ack. Permanent/partial states,
  live leases, attempts and backoff survive restoration. Cursor advancement
  remains bounded by earlier unacked records in the coordinated stores.
- `open_state(common,project)` retains its `(state,scope)` API and performs at
  most one bounded recovery batch. `recover_known(limit=100)` handles one
  explicitly registered location, at most100 records, with a100ms SQLite
  progress budget. It returns copied/remaining or explicit storage uncertainty.
  Source files are retained. `sync` includes its bounded recovery result.
- Known locations are private registry entries, not filesystem discovery.
  Selection rotates with a persisted order (also under a frozen clock).
  Missing/inaccessible locations remain visible and are not recreated/scanned.
  Physical copied journals get distinct location handles when both old/new
  files are evidenced live; moves retain their handle.
- `status()` adds `known_locations`, `known_locations_remaining` and
  `backlog_complete`; scope is `known_local_ledgers`. Entries show opaque
  location ID, physical pending count, unique recovery remainder and as-of,
  or unknown/unavailable. Top backlog deduplicates namespace/record IDs across
  the selected ledger and up to8 known locations, with bounded read queries.
  It does not claim unregistered projects or unavailable locations are empty.
- Combined recording coordinates the explicit project before resolving its
  original invocation/intent. Original source version, timestamp and receipt
  survive common→fallback→common and fallback-first restoration/reopen.

## F002: combined logical association

Before any semantic intent, v1 append or binding receipt, compare normalized
work, workflow, actor, invocation/project, runtime/role contract and supplied
logical context/execution facts. Execution is the event's step span for
step_start/end; other events use their parent step span. A supplied
logical_context_id must match the producer's supplied agent_context_id.
Native session/thread identity is still distinct and remains adapter-evidenced.
Mismatch produces a safe conflict, with no activatable combined receipt.

## F003: full HTTP acknowledgment

The fixed client response profile now requires one decimal Content-Length,
bounded by the response cap, no Transfer-Encoding, and the complete declared
body consumed by the actual stdlib parser. Duplicate/mixed lengths, close-only
or TE framing, premature EOF and incomplete bodies never acknowledge data.
They retain retryable transport uncertainty without cursor advancement.
S2's owned challenge/log responses must emit Content-Length explicitly.
No HTTP parser is reimplemented; general-purpose HTTP/OTLP conformance is not
claimed. Existing total deadline/watchdog and proof-before-secret checks remain.

## F004: semantic lists

`safe_semantic` consults original schema `items`: integer lists retain bounded
nonnegative signed-bigint values (not booleans); string identity lists require
UUIDs. The100-element cap remains. Wrong types reject without reflecting
values. Original `telemetry_event.v1`, standalone recorder and report do not change.
