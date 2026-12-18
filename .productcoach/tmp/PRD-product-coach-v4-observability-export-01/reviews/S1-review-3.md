# S1 — independent Code Reviewer (A8), attempt 3

**Verdict: rejected; escalate the remaining repeated F001 failure.**
F005 is resolved. F002–F004 retain their prior resolutions. No new finding ID
or scope expansion; S1 is **not ready for interface freeze or S2**.

`review_kind=story`; `story_ids=[S1]`; `review_cycle=3`.
Strict receiver result and full rejection feedback: `S1-handoff-3.json`.
The temporary completion/contract/check/escalation pack is accepted as usable
review context; the implemented-story submission is rejected.

## Authority, continuity and target identity

- Same nonproducing reviewer `A8-obx`, actual context
  `ses_d9b00838cffeafL90q7Q2OhKP1`, separated from sole producer
  `ses_d9b010c37ffe2sGI2OQ0ihKIyN`; execution independence achieved.
- Same family `obx-shared`, original loop
  `PRD-product-coach-v4-observability-export-01/S1/W5.2`; both prior rejected
  handoffs and their evidence are preserved.
- This third submission/review is explicitly authorized by
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/S1-bounded-continuation.json`,
  decision `SD-OBX-S1-BOUNDED-CONTINUATION-20261214`.
  Read the complete request-3 wrapper, payloads and temporary refs, A4's finite
  technical strategy and A2's product disposition. The authority allows one
  bounded correction/review, not acceptance of bugs or an automatic fix4.
- Project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Frozen operating root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Instructions/helpers remain frozen; no refresh, alternate ACTIVE, install,
  producer/reviewer replacement or adoption of edited live prompts.
- Reused own attempt-3 span `w52-a8-obx-s1-03`, actual start
  `2026-12-14T15:30:25.657407Z`, event
  `0766e93e4a654885a273c8c93426e190`. The usage interruption/resumption did not
  start another attempt. Usage counters are unavailable.
  Actual end `2026-12-15T10:42:00.810385Z`, escalated end event
  `bb535082118442b487a94de7cf0101af`; receiver rejection event
  `dd09316b3ae3458c9c79cf77423e8588`. Interval includes the pause, not claimed
  active-work duration.
- Requested model `github-copilot/gpt-6.1-sol#high`; actual inherited
  `openai/gpt-6.1-sol`. No verified per-role model conformance.
- Story content unchanged:
  `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`.
- Plan unchanged:
  `95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`;
  its separately approved S2 `.gitignore` boundary amendment does not alter S1.

## Exact delta and evidence reuse

Reviewed the concrete four-file fix2 patch, all changed production/test code and
its affected consumers. Current patch SHA256:
`5b55534846b9543809f8f97f4f179232921d53936efe1ddd06870e6e6297dd3a`.

Verified all 15 `S1-fix2-base/` files against the **reviewed attempt-2**
hashes, then applied the fix patch in memory and compared all four target
bytes with the working tree. All 15 current product hashes match; exactly
`tools/observation_state.py`, `tools/observability.py`,
`tests/observability/test_state.py`, `tests/observability/test_delivery.py`
changed. All are within S1. Protected user PRD/standard files are unchanged.

Frozen `delivery.fingerprint` confirmed these current check identities:

| Producer check | Matching content ref | Actual scope/result retained |
|---|---|---|
| `CHK-S1-FIX2-FOCUSED-v1` | `sha256:58206085cdc7b011c01a4a23d5b2e077fa95003286e54200eb8ac0bfcb44fc4c` | 61 focused tests PASS, producer evidence |
| `CHK-S1-FIX2-DELTA-REVERSE-v1` | `sha256:a62656d9522f2c357a63eafcce483f27fdc7b69684e72782c9d97dbdfb4a7afe` | reverse patch check PASS |
| `CHK-S1-FIX2-DELTA-BASE-v1` | `sha256:f8284efea659511422eb5ee66bcd2520ede0f50d0c3740365f815982a6c8e166` | exact-base patch/whitespace check PASS |

Relevant environment matches: Python 3.15.3, macOS 27.0 arm64, SQLite 3.55.0,
bytecode disabled. Retained matching legacy failed fingerprint
`sha256:57fb6fe608b31c816b198bf461060503eb5636d6eaef747852ac805b7eda2d2c`:
39/40, known baseline literal-ignore failure, not a passing suite.
The red-first five-test record and completed producer telemetry were read.
Neither constitutes A8 approval.

### Independent focused checks

Executed these seven directed tests, **7 PASS**, exit 0, 1.370 s:

```text
python3 -B -m unittest -v
  tests.observability.test_state.StateTest.test_fix2_native_owner_survives_other_project_recovery_and_outage
  tests.observability.test_state.StateTest.test_fix2_recovery_missing_busy_and_interrupted_never_changes_write_owner
  tests.observability.test_state.StateTest.test_fix2_common_only_keeps_pending_intent_when_project_storage_denied
  tests.observability.test_state.StateTest.test_fix2_common_only_native_and_unprovable_fallback_never_replace_original
  tests.observability.test_state.StateTest.test_fix2_error_after_real_commit_reconciles_exact_original
  tests.observability.test_state.StateTest.test_f002_combined_binding_checks_normalized_logical_association_before_commit
  tests.observability.test_delivery.DeliveryTest.test_fix2_mixed_project_delivery_updates_only_each_owner_checkpoint
```

Independent API reproductions additionally confirmed:

```json
{"owner_unchanged_after_recovery_A":true,"checkpoint_rows":{"A":0,"B":1},
 "fallback_scope":"project_fallback","original_body_on_fallback":true,
 "original_binding_receipt":true,"original_body_on_restoration":true,
 "no_cursor_fabricated":true}
```

```json
{"outcome":"committed","distinct_L_E_N":true,"executor_retained":true,
 "logical_retained":true,"same_domain_conflicts_rejected":3}
```

All reproductions used only explicit temporary directories under this work's
`validation-sandbox`; no real HOME, global installation, provider/native,
Docker/PG, browser, agents, commits or product changes. No full focused/global
campaign was repeated.

## OBX-S1-F001 — still blocking, repeated failure

**The common-only semantic recording path bypasses the new inaccessible-original
guard by presenting its own newly allocated intent as proof of continuity.**

The native ownership and two-root happy paths above are corrected. That does
not close F001's shared semantic receipt/replay obligation when only the original
common ledger holds a completed semantic record.

### Actual cause

- `tools/observability.py:305-327`: when the fallback has no local semantic
  intent, `semantic_record` allocates a fresh receipt and persists that intent
  before deciding whether an upstream original might be inaccessible.
- `tools/observation_state.py:462-466`: `enqueue` skips upstream checks whenever
  a local semantic receipt matches the candidate record ID. The intent just
  created by this very retry satisfies that condition. It is not proof that
  this receipt was the original persisted identity.
- `tools/observability.py:332-369`: unchanged v1 event-ID replay succeeds, then
  the fresh observation is enqueued and the fresh receipt is marked committed.

Thus the native-only unknown-original negative test passes, but the semantic
consumer of the same ledger can evade the guard. This is the existing F001
family and S1 obligation, not a new feature or an out-of-scope historical import.

### Reproduction using actual product APIs

1. `open_state(common, project)`, invoke once, close. This retains the original
   invocation and known-upstream reference in the project checkpoint.
2. Preserve `.productcoach/observability` under another owned scratch name;
   replace only that path with an unusable file. Keep `.productcoach/telemetry`
   writable. The common ledger is available.
3. Reopen common state. Create one valid safe semantic request (using existing
   `StateTest.semantic_request`, the original invocation and a stable explicit
   timestamp). `semantic_record` commits both v1 and its common-only observation.
   Retain the returned receipt and queued body as the independent oracle.
4. Restore the **previous** project checkpoint. Make common unavailable while
   preserving its saved bytes. Open project fallback and submit the **same
   invocation, event ID, work, actor, timestamp and event body**.
5. Compare the returned receipt and queued body against the original.

Observed:

```json
{"first_outcome":"committed","fallback_scope":"project_fallback",
 "second_outcome":"committed","same_project":true,"same_work":true,
 "same_event_measurement":true,"same_record_id":false,
 "same_receipt_id":false,"legacy_lines":1}
```

Both observations are real local commits, not invented test expectations.
The legacy source correctly has one line, but the same semantic fact now has
two opaque receipt/record identities. No HTTP/store behavior was assumed and
no PG duplication was claimed. With its only possible original inaccessible,
the second path must not claim another completed identity as an original replay.

**Impact:** high; S1-C1/C2/C3, C1/C3, Q-DUR/Q-COMPAT. Explicitly covered by the
authorized A4 strategy §§73–115 and common-only/unprovable-original rows:
usable single-root recording must remain possible without fabricating later
continuity. Relevant inspected standards: STD-API-003, STD-SEC-002,
STD-TST-001, with prior applicable S1 review coverage retained.

### Finite diagnosis for escalation — not another automatic retry

The fix distinguishes operation owner from recovery owner, but not an
**evidenced original semantic intent** from a **newly minted candidate intent**.
A newly minted receipt cannot certify its own historical continuity.

A4/A2/A1 must dispose this remaining blocker under the original loop.
Any further explicitly authorized correction needs only the bounded
common-only semantic → old-checkpoint restoration → common outage → same-event
replay positive/negative case above, alongside the already passing original
pending-intent recovery and native paths. While original proof is unavailable,
retain explicit pending/uncertainty without a new committed identity; when proof
returns, reconcile to the original receipt/body. Do not lose allowed work,
rewrite legacy history, drop data or disable safe common-only recording.
Preserve metadata selection, existing bounds, conflict detection and all
successful ownership/domain fixes. No automatic fix4 is authorized.

## Other finding dispositions and gates

- **OBX-S1-F005 resolved:** the invalid L=E equality is removed; independent
  L≠E≠N input commits and preserves each identity, while changed logical,
  executor and native facts reject within their own domains. The directed
  combined-binding test also verifies no new intent for conflicting registered
  bindings and exact reopen/replay. Code: `tools/observability.py:287-304`.
- **OBX-S1-F002/F003/F004 remain resolved.** Genuine normalized project/work/
  workflow/actor/step/runtime checks are retained; framing and typed-list
  production code are unchanged. Matching current 61-test evidence covers their
  affected regressions. No new evidence justifies reopening them.
- New findings: **none**. Pending/blocking: **F001 only**.
  No accepted bug risk, deferral or criterion waiver.
- The bounded-continuation decision is a loop authorization, not product
  acceptance. Preserve it as the wrapper `override_ref` when recording
  attempt 3 through frozen `delivery.py`; never insert it as an unknown strict
  handoff field or reset the two prior rejections.
- Known ignore/layout and S2 inventory remain separate pending obligations;
  no global PASS, QA transition, native support, PG durability or UI acceptance.
  The existing Docker isolation-risk disposition is unchanged; no extra guard
  or AC-006 verified/PASS claim.
- S1 remains rejected. A4 cannot freeze this interface as approved and S2 must
  not start from this result. Any remaining failure returns to escalation.

## Persisted result

Strict frozen handoff validation passed. Frozen `delivery.py update` advanced
the durable shared index from revision **12** to **15**, using expected
revisions, lock and atomic replacement: F001 remains blocking; F005 resolved;
attempt-3 rejection appended with the bounded authority as wrapper
`override_ref`. The same loop retains handoffs 1/2/3 and the authorization
under its attempt-3 override history.

Actual loop result: `problems=[]`, `repeated_failure=true`,
`rejection_count=3`, `action=escalate`, `reason=repeated_failure`,
path **A4 → A2 → A1 → stakeholder**. No follow-on correction is granted.
Durable reference:
`.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/review-memory.json`.
Own start/rejection/end telemetry is persisted with unavailable usage.
