# S1 fix4 — unified identity admission, F001

Producer response under `S1-identity-admission-continuation.json`, not an A8
resolution. Original loop, four rejections and index17 retained; F002–F005 remain
resolved according to A8. The complete escalation4 contract is implemented as
one admission path, not another guard after a mutating normalizer.

## Mutation inventory → ordering

| Dependency | Readonly resolution | Admitted effects |
|---|---|---|
| invocation / owner / checkpoint | Existing keyed rows and explicit owner, including evidenced moves; no coordinate/shared_get/State initialization as getter | Owner attachment only after first admission; original rows import only in the locked admitted transaction |
| canonical work | Exact project/work-name mapping in main, own checkpoint and registered upstream snapshots | New UUID only after authoritative absence; work mapping reserved with the dependent set |
| work/trace/time normalization | Pure selected metadata, original W1 and original time for omitted replay timestamps | No provisional W2 used to search for absence |
| original / reservation / binding / projection | Exact fully scoped key, proof-backed partial reconciliation, original receipt/body/OTLP facts; all conflicts checked before import | Original facts applied as a validated set; no import helper subcommit |
| trace/span | Original aliases or projection evidence, not newly generated substitutes under uncertainty | Missing admissible aliases reserved with work/record receipt/certificate/intent |
| outbox / bind / completion | Uses already reserved original identities | After fsynced v1, one transaction includes enqueue, binding and semantic completion; binding nonce/receipt remains distinct from the original projection receipt |

`_SemanticReadSet` uses readonly keyed snapshots, at most8 registered upstreams,
one aggregate100ms progress deadline, no recursive discovery or filesystem
scans. Missing known evidence is unknown, not absence. A canonical file merely
authorizes that input; it is not evidence that no upstream work alias exists.
Unknown returns existing safe pending-source output without durable dependent
assignments. A known W alone does not establish event absence.

After readonly resolution, `admit_semantic` takes the existing FULL/DELETE write
transaction and resolves the entire read-set again. Changed facts/coverage
return pending instead of committing stale absence. No UUID/nonce assignment
from the first preflight is persisted. New work, OTLP aliases, record receipt,
certificate and intent commit together; failures roll back the whole set.
Collision probes are reads, not imports of unrelated identities.

Existing copying/allocating helpers remain available to their original callers,
but are not used as preflight getters. Enqueue/bind can participate in the
admitted completion transaction instead of confirming helper-owned substeps.
An error before completion commit retains the pending receipt, never a falsely
committed result. JSONL and SQLite are still **not** cross-file atomic: a failed
append/completion leaves a retryable admitted intent and stable aliases.

## Outcomes and compatibility

- Exact canonical common-only → old checkpoint → common outage replay has
  zero new work/trace/span/certificate/intent/observation/binding rows. Repeating
  and reopening does not alter v1 bytes. Restored replays return exact W1/R/O,
  timestamp/provenance and mappings from the first actual persistence.
- UUID and explicitly pre-registered canonical controls retain originals.
  Fresh canonical fallback and common-only writes remain allowed.
- Genuine admitted partials keep their receipt/nonce and identities. Unproven
  legacy candidates still wait for evidence. Native ownership, source facts,
  mixed delivery/ack/cursor, privacy and resolved domain checks are retained.
- Real work/trace/intent contradictions remain errors with both ledger facts
  intact. No historical W2 is deleted, overwritten or silently repaired.
- No new public/private schema, migration, dependencies, transport, bootstrap/
  native-registration redesign or changes to v1/receipt/CLI contracts.

## Actual finite checks

`S1-fix4-red-checks.json`: canonical missing-alias repro failed before production
edits; UUID and already-checkpointed canonical controls passed.
`S1-fix4-checks.json`: final77/77 focused tests pass, including:
readonly unknown-path assertions, exact W1/R/O recovery, pre-registration,
joint rollback without orphans, post-reservation append failure, changed
read-set, concurrent canonical writers, actual work/trace/intent conflicts,
deadline/path cap and affected F002–F005/native/delivery regressions.

Two exact-base/reverse patch checks pass. Frozen-helper fingerprints and15 source
hashes are current. Old legacy inputs still match recorded39/40 with the known
ignore baseline failure; no global or legacy campaign rerun/PASS claim.

Same A8 owns attempt5 disposition; S1 is not approved/frozen and S2 remains
pending. No native/provider/PG/UI or QA acceptance claim.

Preserve all tmp/exchanges/decision logs/telemetry, reviews, checks, patches and
source bases even after acceptance/DONE under `closure-evidence-retention.json`,
for the stakeholder analytical report. No purge or distributed-rule change.
