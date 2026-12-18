# S1 — independent Code Reviewer (A8), attempt 4

**Verdict: rejected. F001 remains blocking; escalate.**
The exact UUID-work semantic replay now passes, but the same storage sequence
with a supported canonical PRD name persists a conflicting work alias during
the uncertain retry. Restoring common storage then fails `identity_conflict`
instead of reconciling the original receipt/body. **Not ready for A4 interface
freeze or S2.** F002–F005 remain resolved; no new finding ID or scope.

`review_kind=story`; `story_ids=[S1]`; `review_cycle=4`.
Strict receiver result and full rejection feedback: `S1-handoff-4.json`.
Temporary context accepted as usable and reviewed; implemented story rejected.

## Authority, continuity and reviewed content

- Same nonproducing reviewer `A8-obx`, actual `OPENCODE_SESSION_ID`
  `ses_d9b00838cffeafL90q7Q2OhKP1`; sole producer
  `ses_d9b010c37ffe2sGI2OQ0ihKIyN`. Independent subagent execution achieved.
- Same family `obx-shared`, original loop
  `PRD-product-coach-v4-observability-export-01/S1/W5.2`.
  All three prior rejections, finding identities and attempt-3 authority remain.
- Read the complete request-4 wrapper, actual payload/temporary references,
  prior reviews/handoffs, A4/A2 escalation-3 memos and new continuation decision.
  Authority for this one correction/review:
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/S1-semantic-replay-continuation.json`,
  decision `SD-OBX-S1-SEMANTIC-REPLAY-CONTINUATION-20261215`.
  This is not acceptance of defects or authority for automatic attempt 5.
- Project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Verified frozen operating root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Operational roles/rules/helpers came from this release. Live sources are
  product under review, not replacement instructions. No install or refresh.
- Exact fix3 patch SHA256:
  `eec814f12159809618716d98bb2cecea00fe196dacb8d6fc4e5b64f6c9a15318`.
  Verified all 15 baseline hashes against the reviewed attempt-3/current-fix2
  hashes, reconstructed the patch in memory, and compared resulting bytes.
  Exactly three changed files, all inside S1:
  `tools/observation_state.py`, `tools/observability.py`,
  `tests/observability/test_state.py`.
- All 15 current product hashes, three protected user PRD/standard hashes and
  33 preserved historical artifact hashes match `S1-fix3-checks.json`.
- S1 content ref unchanged:
  `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`.
  Plan SHA256 unchanged:
  `95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`.
  The approved S2 `.gitignore` boundary amendment does not change S1.

## Evidence reuse and directed independent checks

Frozen `delivery.fingerprint` reproduced all three current producer identities:

| Check | Matching content ref | Recorded result reused |
|---|---|---|
| `CHK-S1-FIX3-FOCUSED-v1` | `sha256:7ee85c8ab3cf24dcf99ff4858c213bf44c3d2b07e66634762fc12209adec9aa4` | Producer 70/70 PASS |
| `CHK-S1-FIX3-DELTA-REVERSE-v1` | `sha256:7c33df12c2d482fc6470f1e2aa3b60fa2932434a6a5da6f3e077c45d9b3ac486` | Reverse applicability PASS |
| `CHK-S1-FIX3-DELTA-BASE-v1` | `sha256:9738dd72ffdd459c96dc5e5b4a78fed48f3ad94c2c0305fabe7ec80f8930de00` | Exact-base applicability/whitespace PASS |

Relevant environment matches: Python 3.15.3, macOS 27.0 arm64,
SQLite 3.55.0; bytecode disabled. Matching legacy failed fingerprint remains
`sha256:57fb6fe608b31c816b198bf461060503eb5636d6eaef747852ac805b7eda2d2c`:
39/40, known literal-ignore baseline failure, **not PASS**.
Read actual red-first failures and completed producer telemetry. Neither is
reviewer approval. No full focused/global campaign repeated.

Independently executed **9 directed tests, 9 PASS, exit 0, 1.856 s**:

```text
python3 -B -m unittest -v
  tests.observability.test_state.StateTest.test_fix3_semantic_original_unknown_is_pending_before_intent_then_restores_exactly
  tests.observability.test_state.StateTest.test_fix3_fresh_fallback_reservation_and_partial_retry_stay_original
  tests.observability.test_state.StateTest.test_fix3_unproven_candidate_stays_pending_after_reopen_and_cannot_bypass_enqueue
  tests.observability.test_state.StateTest.test_fix3_accessible_upstream_proves_original_binding_and_body_before_reservation
  tests.observability.test_state.StateTest.test_fix3_legacy_partial_requires_proof_then_resumes_its_original_receipt
  tests.observability.test_state.StateTest.test_fix3_native_candidate_cannot_borrow_a_semantic_admission
  tests.observability.test_state.StateTest.test_fix2_native_owner_survives_other_project_recovery_and_outage
  tests.observability.test_state.StateTest.test_f002_combined_binding_checks_normalized_logical_association_before_commit
  tests.observability.test_delivery.DeliveryTest.test_fix2_mixed_project_delivery_updates_only_each_owner_checkpoint
```

Separately executed actual API/CLI reproductions, not patched verdicts:

- UUID-work review-3 sequence, two offline reopens: `storage_unavailable`,
  zero new semantics/observations/bindings, no cursor, legacy bytes unchanged.
  CLI exit 1 carries the same safe source event. Two restored reopens return
  the exact original receipt and complete observation body.
- Canonical-work version of that sequence: same honest offline response, but
  both restored reopens fail `identity_conflict` (details below).
- Independent canonical-work positive control: register the canonical work
  alias **before** preserving the checkpoint, then repeat identical faults.
  Both restored reopens return exact original receipt/body. This isolates the
  missing work-alias evidence, not JSONL, fixture validity or permissions.

All fixtures used explicit temporary roots under this work's
`validation-sandbox`; no actual project PRD was created or changed by a repro.
No native/provider/browser/Docker/PG execution, real HOME access, agent launch,
product edit, commit, push or Git reset.

## OBX-S1-F001 — still blocking: canonical-work recovery conflict

**Severity: high. Family: fallback-ledger-continuity.**
Obligations: S1-C1/C2/C3, C1/C3, Q-DUR/Q-COMPAT.
Rule/contract references: the existing stable work/receipt/replay contract,
original F001 report, A4 escalation-3 strategy §§50–89 and its recovery row.
Relevant standards inspected: STD-API-001/003, STD-SEC-002, STD-TST-001/005.
This is the same unresolved finding, not a new requirement or accepted risk.

### Cause and precise locations

1. `tools/observability.py:269-283` normalizes a canonical PRD name by calling
   `state.register_work` **before** the new originality check at line 308.
2. `tools/observation_state.py:1141-1160`, especially 1153–1159, creates and
   commits a random `kind="work"` alias when the selected checkpoint lacks it.
   That transaction has already committed when `semantic_original` reports
   inaccessible upstream at `tools/observability.py:307-308`.
3. Consequently, the guard prevents a replacement intent/receipt, but leaves
   another canonical-name → work-UUID mapping persisted in the old checkpoint.
   The semantic key also depends on this work UUID, so establishing originality
   only after that normalization is insufficient.
4. On restoration, `tools/observation_state.py:781-790` compares the conflicting
   shared mapping. `shared_get` at 296–307 raises `identity_conflict`; recovery
   propagates that real conflict (748–752), and `open_state` at 1373–1388 does
   not return a usable state. Silently overwriting this conflict would not be
   a valid correction.

### Reproduction and independent oracle

1. In owned scratch create only
   `docs/product/v4/PRDs/PRD-a8-review4-canonical-01.md`, a synthetic canonical
   PRD fixture. `open_state(common, project)`, then `invoke`; close. Do not
   pre-register its work alias. The preserved checkpoint contains the invocation
   and known-upstream reference, but no mapping for this canonical work.
2. Rename the checkpoint directory aside and replace only
   `.productcoach/observability` with an unusable file; leave telemetry writable.
3. Reopen common state. Use `StateTest.semantic_request(invocation)`, replacing
   event `work_id` and `trace_id` with the synthetic canonical PRD name, and
   setting `ts="2026-12-15T12:00:00Z"`. Call `semantic_record`.
   It returns committed. Retain the actual receipt R, observation O, private
   work alias W1 and exact JSONL bytes as independent original evidence.
4. Restore the older checkpoint and make common unavailable, preserving its
   original bytes. Replay the identical invocation/event/body/work/timestamp.
   It raises `storage_unavailable`; there is no replacement semantic intent,
   observation or binding, **but the checkpoint now contains work alias W2,
   W2 ≠ W1**, committed by `register_work`.
5. Restore the original common storage and reopen/replay twice. Both attempts
   raise `identity_conflict`. R/O remain in common; W1/W2 remain in their
   respective ledgers; legacy JSONL is still exactly one unchanged line.

Observed confirmation:

```json
{
  "pre_registered_work_control": false,
  "initial_outcome": "committed",
  "checkpoint_work_rows_before_replay": 0,
  "checkpoint_work_rows_after_replay": 1,
  "offline_reason": "storage_unavailable",
  "alias_differs_from_original": true,
  "no_new_intent_or_fact": {"bindings": 0, "observations": 0, "semantics": 0},
  "recovery_attempts": [
    {"error": "identity_conflict"},
    {"error": "identity_conflict"}
  ],
  "both_aliases_preserved": true,
  "original_common_observations": 1,
  "legacy_unchanged": true,
  "legacy_lines": 1
}
```

With `pre_registered_work_control=true`, the alias does not differ and both
recovery attempts instead yield `{"exact_original":true,"same_receipt":true}`.
The first independent reproduction also confirmed safe CLI pending-source
output during the outage. These were separate actual runs, not inferred outcomes.

### Why the positive suite does not close F001

Fix3 genuinely removes the circular receipt-proof bypass for a known semantic
work key. New `semantic_common_only_fixture` at `test_state.py:35-79` uses
`semantic_request`'s already opaque `PRD-<uuidhex>` work. `register_work` returns
that UUID directly (1148–1149), so these new tests never allocate a canonical
work alias. Existing canonical-work continuity tests at 595–651 record with
both ledgers available; their checkpoints already contain the original alias.
Neither covers canonical normalization in the common-only/old-checkpoint case.

The original F001 already included stable work aliases and canonical PRD-name
replay. A4's current finite strategy explicitly requires original receipt/body
reconciliation once proof returns. Composing that same sequence with an existing
supported work input is a directly affected consumer check, not a wider audit,
new acceptance criterion, new architecture or S2 obligation.

### Escalation diagnosis and finite verification strategy

Escalate through **A4 → A2 → A1 → stakeholder**. This bounded authority is
consumed; do not dispatch an automatic correction/review attempt 5.

Any further explicitly authorized correction must establish the canonical
work's original identity, or admissible absence, without committing a rival
alias while its upstream proof is unavailable. The originality check must use
the original normalized key when evidence returns, preserving R/O/W1 exactly.
Do not delete W2/evidence, overwrite genuine conflicts, rewrite JSONL, use
content hashes as identity, disable safe common-only recording or widen scope.
A4 owns the technical solution.

Finite verification: repeat the five steps above with a canonical PRD name,
checking the work mappings as well as intents/receipts; repeat/reopen during the
outage and after restoration. Require original R/O/work identity when proof
returns. Keep UUID-work and pre-registered-canonical controls, fresh fallback,
genuine admitted/legacy partials, real conflicts and existing ownership/delivery
checks. No complete campaign is needed merely to resubmit a bounded delta.

## Other dispositions, standards and gates

- F002–F005 **remain resolved**. No new evidence reopens their original defects.
  Same-domain combined-binding validation is unchanged and its directed test
  passes. Distinct logical/executor/native identities remain permitted.
  HTTP framing and schema-owned lists have unchanged production bytes and
  matching current focused evidence.
- Inspected affected consumers: semantic-record API/CLI, work/OTLP mapping,
  original invocation/projection/binding import, native enqueue, checkpoint
  ownership and recovery, mixed-owner ack/cursor. The new lookup uses parameterized
  keys, registered paths, readonly upstream transactions, at most eight paths,
  a monotonic 100 ms progress deadline and existing fixed safe errors. No new
  payload content, public trust bypass, recursive discovery or transport was
  found in this delta. This is inspection plus focal evidence, not a new
  timing/security certification.
- `standards_checked`: inherited unchanged S1 coverage from reviews 1–3;
  affected ARC-001/002/004/005, STY-001/002, ERR-001/002/005,
  API-001/002/003, SEC-001/002/003/004/005, TST-001/002/003/004/005/006,
  OBS-002/004, PRJ-001/002 and STK-001/002/003 (all `STD-` prefixed).
  Existing stdlib/unittest layout, unchanged public schemas, additive tests,
  no new dependency and no generated-output hand edits were checked.
  Applicable later global gates remain pending, not silently marked PASS.
- New findings: none. Pending/blocking: **F001 only**. No accepted defect risk,
  waiver or deferral. Baseline ignore/layout and S2 inventory remain separate.
- S1 remains rejected; no A4 approved-interface freeze, S2 start, QA transition,
  PostgreSQL durability, native-observed support, UI acceptance or global PASS.
  The separately accepted Docker guard omission remains unchanged and
  unverified; no extra guard or AC-006 PASS is imposed or claimed.
- Read and honor
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/closure-evidence-retention.json`.
  Preserve this work's tmp/exchanges/decision logs/telemetry, all historical
  reviews/checks/patches and source bases even after acceptance/DONE for the
  stakeholder's later analytical report. No normal evidence purge.
- Requested model `github-copilot/gpt-6.1-sol#high`; actual inherited
  `openai/gpt-6.1-sol`. Per-role model conformance is not verified. Own interval
  is recorded with actual timestamps and unavailable usage, never invented counts.

## Persisted result

Frozen strict handoff validation passed. Frozen `delivery.py update` advanced
the durable index from revision **15 → 16 → 17**, with expected revisions,
locking and atomic replacement: F001 remains blocking, then the actual rejected
attempt-4 handoff is appended. F002–F005 records are byte-equivalent as JSON
objects to revision 15. All three previous handoffs and the attempt-3 override
are preserved; the new authority is saved as attempt-4 wrapper `override_ref`,
not an unknown field in the strict handoff.

Actual frozen loop result: `problems=[]`, `repeated_failure=true`,
`rejection_count=4`, `action=escalate`, `reason=repeated_failure`,
path **A4 → A2 → A1 → stakeholder**. No further automatic retry.
Durable reference:
`.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/review-memory.json`.

Actual own span `w52-a8-obx-s1-04`:
`2026-12-15T16:05:07.020300Z` →
`2026-12-15T16:11:50.975874Z`, outcome `escalated`, usage `unavailable`.
Start event `9b0d67e1dad54d3398cddd08f66b4919`;
receiver rejection event `3c6ca0758888414ea8585cc85ffaf29d`;
end event `79f985441f7141969a8c878db0b4a995`.
Frozen telemetry validation returned `valid=true`, `errors=[]` for all 54
currently recorded work events. This does not reconstruct missing historical
capture or certify native-observed usage.
