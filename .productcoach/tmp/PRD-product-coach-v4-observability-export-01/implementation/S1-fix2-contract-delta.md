# S1 fix2 — contract delta, F001/F005

Producer response only. Both A8 rejections, revision12, original loop and
F002–F004 resolutions remain intact. Authority: durable
`S1-bounded-continuation.json`; scope/design: A2/A4 escalation memos.

## F001: operation ownership is not recovery selection

Before: recovery replaced the operation's mutable attachment; a native B fact
could checkpoint into A, then acquire another record/time on fallback replay.
Peer initialization also discarded an independently usable common ledger.

After:
- Explicit invocation/project evidence selects the operation's checkpoint.
  Recovery opens a separate, existing-only main/peer handle, verifies its ledger
  identity, and closes it in all exits. It never replaces the caller's attachment.
- Metadata and observations are filtered by owner. Native binding/snapshot
  ownership comes from its invocation; mappings use registered project/source
  evidence, not an unknown source or the last recovery location. Pre-dispatch
  aliases acquire checkpoint ownership when their binding is committed.
- Queue admission checks the owning checkpoint before allocating another fact.
  Original body, record/time, provenance and binding receipt survive replay.
  Missing ownership evidence is not inferred by cwd or recovery order.
  An explicit checkpoint retaining the original invocation plus a proven-absent
  old root preserves an evidenced move; a live copy/inaccessible root does not.
- Delivery refreshes selected owners before claiming. Main mutations commit
  durably, then bounded per-owner connections checkpoint delivery state.
  Only that owner's rows/cursors enter its checkpoint. Cross-owner batches are
  not claimed as one cross-project atomic commit. Failed coverage remains
  unknown; a cursor is not granted by failed checkpointing.
- A failed peer initialization/lock does not discard viable main storage.
  A failed coordinated SQL body rolls back before exposing success; the failed
  attachment is discarded for this handle, allowing a later main-only retry.
  Commit-result ambiguity is reconciled by stable keys, not a new identity.
- Existing private `known_ledgers` rows retain upstream continuity evidence
  (empty project anchor distinguishes an upstream from a recoverable project).
  Fallback can replay a proven original or resume its original semantic intent.
  If a new key's only possible original is inaccessible, it returns explicit
  storage uncertainty instead of minting a replacement. Fallback-first remains
  usable. Upstream coverage does not license a fallback cursor.
- Common-only semantic JSONL failure retains the original durable pending
  intent; common-only native facts can remain durable in main. Status never
  asserts complete coverage after failed coordination or unknown upstream.

Budgets remain: one fair registered recovery location, at most100 observation
rows,100ms progress deadline,100ms SQLite lock timeout; delivery owner work has
one100ms progress deadline per bounded batch. No filesystem discovery, missing
checkpoint recreation by recovery/sync, daemon, sleeps or raw bodies/paths in
observation output. FULL/DELETE coordination and incompatible-profile rejection,
conflict rejection, leases/backoff and ack-before-cursor are retained.

## F005: preserve domains

Removed only the invented `binding.logical_context_id == event.agent_context_id`
comparison. Event v1 supplies executor E, not logical pack L. Native session N
remains separate. L≠E≠N is valid and stored unchanged, including reopen/replay.
Known binding conflicts are rejected before creating a new semantic intent;
same-event executor/intent changes and logical/native binding conflicts remain
rejected without overwriting originals.

F002 normalized work/workflow, actor, step/parent, project/invocation, runtime
and role-contract checks remain. Issuer verification/ack/dispatch trust is not
widened. F003 framing and F004 typed-list production code are unchanged.

## Compatibility, checks and boundaries

No public observation/v1/receipt/CLI schema or dependency changes; no migration,
data deletion, S2 code, `.gitignore`, inventory, PRD/PID or standards edits.
Strict default legacy telemetry inputs still match the old evidence:39/40,
with the known LayoutTest ignore failure, not a new full-suite PASS.

`S1-fix2-red-checks.json` records actual pre-production failures. The final focused
run in `S1-fix2-checks.json` passes61/61, covering the finite A4 matrix and
affected F002–F004, privacy, ownership, leases/backoff and cursor regressions.
The low-level State fixture API is not proof of native attribution; public
`observe` continues to require registered invocation/binding/snapshot evidence.

No PG durability, real native/provider integration, UI acceptance or independent
review is claimed. Remaining gate: same A8 attempt3 disposition; no S2 start.
