# S1 — independent Code Reviewer (A8), attempt 5

**Verdict: rejected; escalate.** The canonical W2 defect is corrected, including
the exact old-checkpoint/common-only recovery sequence. However, the unified
admission path removes the existing wrong-project physical-checkpoint guard:
recording B's valid event through A's project-checkpoint `State` now commits B's
invocation, identity assignments and observation into A's checkpoint.
The exact attempt-4 code rejects this without writes. This is a directly
affected ownership regression in the existing **F001** family.

`review_kind=story`; `story_ids=[S1]`; `review_cycle=5`.
Strict receiver result/full rejection feedback: `S1-handoff-5.json`.
Temporary context accepted as usable and reviewed; implemented story rejected.
F002–F005 remain resolved. No new finding ID, scope expansion or accepted bug risk.
**Not eligible for A4 approved-interface freeze or S2. No automatic attempt 6.**

## Authority, continuity and exact target

- Same nonproducing reviewer `A8-obx`, actual `OPENCODE_SESSION_ID`
  `ses_d9b00838cffeafL90q7Q2OhKP1`; producer
  `ses_d9b010c37ffe2sGI2OQ0ihKIyN`. Independent subagent execution achieved.
- Same family `obx-shared`, original loop
  `PRD-product-coach-v4-observability-export-01/S1/W5.2`; read index revision 17
  with all four rejected handoffs and earlier continuation authorities.
- Read request-5's complete wrapper and actual payload/temporary references,
  red/check/completion/contract/telemetry records, A4's complete mutation inventory
  and finite admission strategy, A2's disposition and retention decision.
  New bounded authority:
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/S1-identity-admission-continuation.json`,
  decision `SD-OBX-S1-IDENTITY-ADMISSION-CONTINUATION-20261216`.
  This authorizes this correction/review, not bug acceptance or another retry.
- Real project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
  Verified frozen operating root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Operational roles/rules/helpers remain frozen; live prompts are product only.
- Fix4-only patch SHA256:
  `dfa7641c155d21d640cc308b796c53ae8d0080b8f85cd6d51141d2a4e6a97d02`.
  All 15 retained baseline hashes match the reviewed attempt-4 bytes.
  Reconstructed the patch in memory and compared all target bytes.
  Exactly three changed files, all inside S1:
  `tools/observation_state.py`, `tools/observability.py`,
  `tests/observability/test_state.py`.
- Verified all 15 current product hashes, three protected user PRD/standard
  hashes and 46 historical artifact hashes in `S1-fix4-checks.json`.
  S1 content ref remains
  `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`;
  plan SHA256 remains
  `95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`.

## Current evidence reuse and independent checks

Frozen `delivery.fingerprint` reproduced:

| Producer check | Matching content ref | Actual scope/result retained |
|---|---|---|
| `CHK-S1-FIX4-FOCUSED-v1` | `sha256:533d9353e9c4d5268e0896641ddd5e22a9440d60d5bb8dd0a66559e2fa8f3e06` | Producer 77/77 PASS |
| `CHK-S1-FIX4-DELTA-REVERSE-v1` | `sha256:121f1533ef283ef2505f4e0326c4b2960bfee6435f4814e1af2d4910a242d823` | Reverse applicability PASS |
| `CHK-S1-FIX4-DELTA-BASE-v1` | `sha256:ae58938c8e549f4ea04b87fabf4c68211d9faa28f972229056b6f3515b3f71ae` | Exact-base applicability/whitespace PASS |

Relevant environment matches: Python 3.15.3, macOS 27.0 arm64, SQLite 3.55.0,
bytecode disabled. Legacy failed fingerprint still matches
`sha256:57fb6fe608b31c816b198bf461060503eb5636d6eaef747852ac805b7eda2d2c`:
39/40 with the known ignore-baseline failure, **not PASS**.
No full focused or repository campaign was repeated.

Independently executed **11 directed tests: 11 PASS, exit 0, 3.183 s**:

```text
python3 -B -m unittest -v
  tests.observability.test_state.StateTest.test_fix4_canonical_unknown_has_zero_assignments_then_exact_original_recovery
  tests.observability.test_state.StateTest.test_fix4_preregistered_canonical_work_does_not_prove_event_absence
  tests.observability.test_state.StateTest.test_fix4_joint_canonical_reservation_rolls_back_or_survives_append_failure
  tests.observability.test_state.StateTest.test_fix4_changed_read_set_is_pending_without_a_stale_assignment
  tests.observability.test_state.StateTest.test_fix4_readonly_deadline_and_known_path_cap_never_allocate
  tests.observability.test_state.StateTest.test_fix4_concurrent_canonical_writers_publish_one_assignment_and_fact
  tests.observability.test_state.StateTest.test_fix4_real_work_trace_intent_conflicts_preserve_both_facts
  tests.observability.test_state.StateTest.test_fix3_legacy_partial_requires_proof_then_resumes_its_original_receipt
  tests.observability.test_state.StateTest.test_fix2_native_owner_survives_other_project_recovery_and_outage
  tests.observability.test_state.StateTest.test_f002_combined_binding_checks_normalized_logical_association_before_commit
  tests.observability.test_delivery.DeliveryTest.test_fix2_mixed_project_delivery_updates_only_each_owner_checkpoint
```

Separately executed the exact five-step API/CLI reproduction with three inputs:
**canonical work not pre-registered**, UUID work and pre-registered canonical.
For each:

1. Invoke with common+project; preserve the old checkpoint.
2. Deny only `.productcoach/observability`, leaving v1 writable.
3. Commit common-only and retain actual R/O/work/trace/span/reservation mappings,
   timestamps/provenance and JSONL bytes as independent original evidence.
4. Restore the old checkpoint; make common inaccessible. Two offline reopens
   return `storage_unavailable`. Every dependent table is unchanged, and the
   semantic call has **zero `total_changes`**, including invocation/known-ledger
   rows. No rival work, trace/span, certificate, intent, binding or observation.
   CLI exit 1 carries the same selected safe event; a custom prompt/path marker
   is excluded from stdout/stderr and the pending source.
5. Restore original common; two reopens/replays return **exact R/O/mappings**,
   including work identity, source/observed time and runtime provenance.
   Legacy remains one byte-identical line, the outbox stays pending and no
   cursor/ack is fabricated.

The code inspection agrees: preflight uses keyed readonly snapshots, not
`coordinate`, `shared_get`, `register_work` or importing getters. It re-resolves
and compares the read-set under the write transaction before `reserve`/`apply`.
The original canonical-W2 failure is genuinely closed; it is not the reason
for this rejection.

## OBX-S1-F001 — blocking ownership regression in unified admission

**Severity: high. Family: fallback-ledger-continuity.**
Obligations: S1-C1/C2/C3; C1/C3, Q-DUR/Q-COMPAT, operation-owned checkpoints.
Relevant standards: STD-ARC-005, STD-API-001/003, STD-SEC-002, STD-TST-001.
Original F001 already includes wrong-project physical-checkpoint placement
(`S1-review-2.md`, F001); this is not a new domain/feature or reopening F002–F005.

### Cause and source locations

- The previous entry called `state.coordinate(project)` before recording.
  The still-existing guard in `tools/observation_state.py:121-126` refuses to use
  A's physically project-owned `outbox.sqlite3` for project B.
- `tools/observability.py:261,310-315,404` replaces this with readonly invocation
  resolution and `admit_semantic`. Validating B's invocation/anchor is necessary,
  but does not validate the ownership of the supplied main ledger.
- `tools/observation_state.py:495-527` sets `self.project_root=B` and attaches
  B's checkpoint when the selected main ledger is A's checkpoint. It does not
  reject that contradictory main-ledger owner.
- `_SemanticReadSet.invocation` at 1532–1549 accepts the correctly owned B
  invocation from B's checkpoint/known common storage. Then `apply` at 1578–1590
  and `shared_write` at 537–551 write it and its dependent facts into **main A**;
  ownership filtering is applied only to `continuity`, not main.
- The new in-transaction `enqueue` branch at 592–596 skips
  `select_invocation`/`coordinate`, so the former guard is not reached later.

### Independent reproduction and before/after control

Only public product APIs and normal registered metadata were used:

1. Create owned scratch projects A and B plus one explicit common root.
   `open_state(common,A)` → `invoke(A)` → close; independently
   `open_state(common,B)` → `invoke(B)` → close.
2. Open `State(A / ".productcoach/observability/outbox.sqlite3")`, an actual
   project-owned checkpoint produced by those APIs, not a forged database.
3. Use a valid `StateTest.semantic_request(invocation_B)` with UUID work and
   explicit timestamp; call `semantic_record(B, state_A, request_B)`.
   B's invocation/project are mutually consistent; the contradiction is the
   physical main checkpoint.
4. Inspect both checkpoint files and repeat the same event through the correct
   `State(B / ".productcoach/observability/outbox.sqlite3")`.

Current observed result:

```json
{
  "operation_project": "B",
  "selected_main_checkpoint": "A",
  "outcome": "committed",
  "main_A_contains_B_invocation": true,
  "checkpoint_A_B_observations": 1,
  "checkpoint_B_B_observations": 1
}
```

A separate before/after control executed the exact retained **attempt-4
state/helper modules** in another interpreter, using the unchanged
contract/telemetry bytes and explicit live runtime fixture root:

| Source | Selected main | Result for valid B event | Selected main after call |
|---|---|---|---|
| Exact attempt 4 | A checkpoint | `binding_scope_conflict` | Completely unchanged; zero dependent rows |
| Exact attempt 4 | B checkpoint | `committed` | Correct B fact only |
| Current fix4 | A checkpoint | `committed` | B invocation, 3 mappings, 1 intent and 1 observation imported/written into A |
| Current fix4 | B checkpoint | Original committed replay | No further changes |

This is not a claim of two measurement identities, duplicate PostgreSQL
ingestion or a native-provider leak. It is an actual regression of an existing
owner/physical-storage invariant in the changed semantic admission consumer.
The correct-owner and exact-old-source controls rule out malformed metadata,
unavailable storage and a new desired architecture as explanations.
The current native-owner positive test uses the correct selected main and
therefore does not exercise this removed guard.

### Required disposition and finite next verification

Escalate through **A4 → A2 → A1 → stakeholder**. The attempt-5 bounded authority
is consumed; no automatic attempt 6.

Any further explicitly authorized correction must retain the existing
wrong-project physical-main rejection **without reintroducing mutating
preflight**. A readonly contradiction check is an existing contract obligation,
not a requirement to redesign storage or make `coordinate` the preflight getter.
A4 owns the solution. Do not repair this by deleting cross-owned evidence,
disabling conflict checks or accepting the wrong main as a generic common store.

Finite check: register A/B normally; submit B through A's project-owned
checkpoint and require `binding_scope_conflict` with no assignments/imports/v1
append; positive controls use B's checkpoint and the legitimate shared common
ledger. Preserve the now-passing exact canonical recovery, joint rollback,
fresh fallback/common-only admission, genuine/legacy partials, concurrency,
changed-read-set and true-conflict cases. No broad campaign is required merely
for a bounded resubmission.

## Other dispositions and limits

- F002–F005 remain resolved. Same-domain binding checks and distinct logical/
  executor/native identities are retained; the directed combined test passes.
  HTTP framing/list handling are unchanged and have matching current evidence.
- Inspected readonly known-path snapshots, the eight-upstream cap, aggregate
  monotonic 100 ms admission budget, collision probes, rollback and transaction
  participation of enqueue/bind. Directed checks cover changed read-set,
  concurrent writers, no orphan reservation, post-reservation append recovery
  and preserved true conflicts. These positives do not cure the main-owner gap.
- `standards_checked`: inherited unaffected S1 coverage from reviews 1–4;
  affected STD-ARC-001/002/004/005, STD-STY-001/002, STD-ERR-001/002/005,
  STD-API-001/002/003, STD-SEC-001/002/003/004/005,
  STD-TST-001/002/003/004/005/006, STD-OBS-002/004,
  STD-PRJ-001/002 and STD-STK-001/002/003.
  No new schema/dependency, bootstrap rewrite, test weakening or generated
  hand edits were found. Global checks are not claimed passed.
- All reproductions used explicit owned temporary fixtures under this work's
  `validation-sandbox`; no actual project PRD/code/config was edited.
  No agents, polls, provider/native/browser/Docker/PG execution, real-HOME/
  global installation, runtime change, commit, push or reset.
- S1 rejected; no A4 approved-interface freeze, S2 start, QA transition,
  native/PG/UI/global acceptance. Baseline ignore and S2 inventory remain
  separately pending. Existing Docker-risk disposition remains unchanged;
  no extra declined guard or AC-006 PASS is imposed or claimed.
- Preserve all work-local tmp/exchanges/decision logs/telemetry, historical
  source bases, reviews/checks/patches and conflicting evidence even after
  acceptance/DONE under `closure-evidence-retention.json`. No evidence purge.
- Requested model `github-copilot/gpt-6.1-sol#high`; actual inherited
  `openai/gpt-6.1-sol`; per-role conformance unverified. Usage unavailable,
  without invented token counts.

## Persisted result

Frozen strict handoff validation passed. Frozen `delivery.py update` advanced
the durable index **17 → 18 → 19**, with expected revisions, lock and atomic
replacement: F001's remaining diagnosis is updated, then the actual rejected
attempt-5 handoff is appended. All four historical handoffs, both earlier
continuation overrides, assignment identities and resolved F002–F005 objects
are preserved unchanged. The new authority is saved as attempt-5 wrapper
`override_ref`, never an extra strict handoff field.

Actual frozen loop result: `problems=[]`, `repeated_failure=true`,
`rejection_count=5`, `action=escalate`, `reason=repeated_failure`,
path **A4 → A2 → A1 → stakeholder**. No automatic attempt 6.
Durable reference:
`.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/review-memory.json`.

Actual own span `w52-a8-obx-s1-05`:
`2026-12-16T10:13:00.053790Z` →
`2026-12-16T10:20:28.315150Z`, outcome `escalated`, usage `unavailable`.
Start event `bf64a94457004d4fb7e99d6cf1ab641a`;
receiver rejection event `1ae7945b958b43a1bb0602d361ec8113`;
end event `82276cae2b774ef1bf77cae1fb505f13`.
Frozen telemetry validation returned `valid=true`, `errors=[]` for all 59
currently recorded work events. No missing historical usage is reconstructed.
