# S1 fix3 — F001 semantic originality

Producer response under `S1-semantic-replay-continuation.json`, not an A8
resolution. Same loop, three rejections, revision15; F002–F005 remain resolved
according to A8. A4/A2 escalation3 strategy and scope are unchanged.

## Before → after

Before: fallback created a fresh pending intent before testing whether its
possible original was inaccessible. Enqueue then accepted the newly minted
receipt as its own historical proof. One legacy line could have two committed
projection/receipt identities.

After:
- Resolve project/work/event originality inside the reservation transaction,
  before `_semantic_receipt` or any fresh intent. Canonical main storage,
  proven known-upstream evidence or a genuinely new fallback can establish
  original/absence. An inaccessible possible original without prior admission
  raises existing `storage_unavailable`/`storage_busy`, not a new receipt.
- The existing CLI returns selected safe `pending_events`; the caller retains
  that source for retry. The exact A8 case already has its original durable v1
  source, which remains byte-for-byte unchanged. No second intent, observation,
  binding receipt or activatable binding is created while proof is unavailable.
- An admissible reservation is recorded atomically with its intent as a private
  `mappings` entry: exact project/work namespace, event ID and original projection
  receipt ID, kind `semantic_reservation`. This uses the existing registry schema;
  no public field, caller-supplied boolean, raw content or content fingerprint.
- Enqueue no longer accepts any semantics row matching a record ID. It resolves
  the exact semantic key and checks original invocation, event/body, measurement
  and record identity. A native candidate cannot borrow semantic admission.
- Readable registered upstreams resolve original partial or complete intents.
  Canonical invocation, projection, binding receipt and relevant OTLP aliases
  are checked/imported without assigning another identity. Only the existing
  proof-backed partial→complete transition reconciles differing rows; genuine
  conflicts remain conflicts, not last-writer-wins.
- Local and upstream originality lookup share one100ms progress deadline,
  bounded known-path reads (at most8), readonly upstream snapshots and remaining
  lock budgets. No scans, recursion, missing-ledger creation or transport.

## Compatibility and uncertain old state

Fresh common-only recording remains permitted and can complete if JSONL is
writable; JSONL failure retains an admissible pending intent. Fresh fallback
without a known upstream and genuine admitted partial/crash retries remain
usable, with original receipt/nonce and later recovery.

Unmarked legacy pending rows are **not** certified merely by reopening. While
upstream is inaccessible they remain pending. A matching canonical original or
proven absence later establishes admission; the original pending receipt can
then complete. A conflicting candidate identity is explicitly rejected and both
ledger facts are retained, never silently overwritten/deleted or promoted.
An orphan reservation is not treated as absence.

No public observation/v1/binding/receipt/CLI schema, dependency, DB migration or
storage redesign. No changes to native owner/recovery/mixed delivery, L/E/N,
scope/runtime/issuer trust, framing, typed lists, leases/backoff or cursor rules.
No engineering/PRD/PID/config/ignore/S2 changes.

## Evidence and gate

`S1-fix3-red-checks.json`: actual pre-production failures of the exact API/CLI
replay and wrong-work case; three genuine fresh/partial positive controls passed.
`S1-fix3-checks.json`: final70/70 focused tests, including exact restoration,
unproven candidate after reopen/direct enqueue, distinct project/work keys,
legacy partial proof return, native proof separation and retained F002–F005.
Patch applicability/whitespace and all fingerprints are bound to exact attempt3
source bytes. Legacy inputs remain unchanged: recorded39/40 with the known
ignore baseline failure, not a passing global suite.

Same A8 owns attempt4 disposition. No S1 freeze/approval, S2 start, QA transition,
provider/native/PG/UI or global PASS claim follows from producer checks.

## Work-local evidence retention

`closure-evidence-retention.json` explicitly preserves this PRD's tmp, exchanges,
decision logs and telemetry after acceptance/DONE for the stakeholder's later
analytical report. Preserve original/fix1/fix2/fix3/review evidence and source
bases; no purge at closure. This is not distributed Product Coach behavior or
an edit to frozen instructions.
