# S1 — independent retry review, W5.2, attempt 2

**Verdict: rejected; repeated failure requires escalation through A4 → A2 → A1.**
F001 remains blocking. Original F002–F004 are resolved with actual evidence.
One distinct related regression, **OBX-S1-F005**, is new and blocking.
No automatic third correction/review is authorized by this report.

`review_kind=story`; `story_ids=[S1]`; `review_cycle=2`.
Strict receiver disposition and complete rejection feedback: `S1-handoff-2.json`.
Temporary completion/check/contract-delta context is accepted as usable;
the implemented story is rejected, not the usability of its context pack.

## Context, operating root and immutable target

- Reviewer `A8-obx`, actual persistent context
  `ses_d9b00838cffeafL90q7Q2OhKP1`; producer
  `ses_d9b010c37ffe2sGI2OQ0ihKIyN`. Nonproducing subagent separation is
  maintained; execution independence **achieved**.
- Project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Frozen operating root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Reused the verified pin; operational roles/skills/helpers remain frozen.
  Live prompts and Python changes are product inputs, not new instructions.
- Same family `obx-shared`, same original loop
  `PRD-product-coach-v4-observability-export-01/S1/W5.2`.
  Attempt-1 rejection and all evidence remain intact. Usage interruptions
  retained attempt 2 and span `w52-a8-obx-s1-02`, start event
  `15aba971dc4242bd90ed9607df85d6b7`; no replacement reviewer or loop reset.
  Actual interval: `2026-12-12T00:19:13.941847Z` →
  `2026-12-14T10:12:36.371125Z`, including the interruption, not claimed active
  work duration. Rejection event `5e2cf8c9936846868317754d4a1819cf`;
  escalated step-end event `ff6b70026b0b4fbfa97d5cc2318605c9`.
- Requested model `github-copilot/gpt-6.1-sol#high`; actual inherited model
  `openai/gpt-6.1-sol`. No verified per-role conformance or usage counters.
- S1 content ref unchanged:
  `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`.
- Fix-only patch SHA256:
  `df1a83c22c3bcf69f78946c0d71ee81d1277de89be06c94996ba327e8a4b4525`.
  Reconstructed attempt-1 targets from its patch plus HEAD, then applied the
  fix patch in memory: **15/15 resulting target bytes match current files**.
  Exactly six changed targets, all inside S1: the three observation/helper
  tools and test_contract/test_state/test_delivery. All 15 recorded source
  hashes and the three protected user PRD/standard hashes match.
- Current plan SHA256:
  `95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`.
  Read `implementation/minimal-plan-delta-persistence.json`: only the separately
  approved S2 `.gitignore` boundary/agreement changed; S1 and its contracts did
  not. Neither `.gitignore` nor inventory is implemented by this fix.

## Evidence reused and independent checks

Frozen `delivery.fingerprint` confirmed all three current records:

| Check | Matching content ref | Treatment |
|---|---|---|
| `CHK-S1-FIX1-FOCUSED-v1` | `sha256:a270fd1aaa9bee138b0682f85960bb2b26ad3ced08ea25dd9d6036d3e25f6a82` | Reused producer 52/52 PASS within declared inputs |
| `CHK-S1-FIX1-LEGACY-v1` | `sha256:57fb6fe608b31c816b198bf461060503eb5636d6eaef747852ac805b7eda2d2c` | Retained failed 39/40 baseline result; not a full-suite PASS |
| `CHK-S1-FIX1-WHITESPACE-v1` | `sha256:fc2588caeb9e691b6b3739240fd0f97b4aba07780e77bc9d7ca20f8474c24d5a` | Reused for its actual tracked-diff scope |

Declared/current relevant environment matches: Python 3.15.3, macOS 27.0 arm64,
SQLite 3.55.0; bytecode disabled. Read the red-regression and finalization
records as producer evidence; they do not supply A8's judgement.

Independent focused command (exit 0, four tests, 0.863 s):

```text
python3 -B -m unittest
  tests.observability.test_state.StateTest.test_f002_combined_binding_checks_normalized_logical_association_before_commit
  tests.observability.test_state.StateTest.test_f002_nonstep_binding_uses_parent_execution_and_registered_work
  tests.observability.test_delivery.DeliveryTest.test_f003_real_parser_requires_complete_unambiguous_response_framing
  tests.observability.test_contract.ContractTest.test_f004_schema_owned_integer_and_identity_lists
```

Separately executed targeted public-API reproductions below in temporary
directories under this work's `validation-sandbox`. They test the concrete
checkpoint/association changes, not unrelated source discovery. No complete S1
or repository suite was repeated. No Docker, PG, native/provider, browser,
home/global installation, code edits, Git mutation or agents.

## Finding dispositions

### OBX-S1-F001 — blocking, repeated — fallback-ledger-continuity

The original single-project semantic cases are addressed, but the replacement
checkpoint mechanism still fails the same original-receipt/recovery obligation
for an affected native consumer across ordinary two-project use.

**Cause:** `open_state` first coordinates its explicit project, then
`recover_known` coordinates another registered location and leaves that location
attached. Subsequent `observe`/`enqueue` copies the current project's fact into
whichever `continuity` database happens to be attached, not the correct project
checkpoint.

Locations:
`tools/observation_state.py:121-157,327-330,383-434,892-910`;
`tools/observability.py:566-574` (`observe`).

**Independent reproduction, using only valid registered native metadata:**

1. `open_state(common,A)`, invoke A, close.
2. `open_state(common,B)`, invoke B and commit a valid exclusive-PC binding for
   B; retain its source/session/invocation handles, then close.
3. Reopen `open_state(common,B)`. Known-location rotation recovers A and leaves
   `peer_path` pointing to A.
4. `observe` a valid bound B fact with a stable source key. Main has one pending
   observation; **A's checkpoint has one row, B's has zero**.
5. Temporarily replace the explicit common directory by an unusable file,
   retaining its saved bytes. Open project B fallback and replay the same
   measurement/source key with a candidate new record ID/observed timestamp,
   as supported replay input does.

Actual result:

```json
{"selected_project":"B","checkpoint_went_to":"A","scope":"project_fallback",
 "same_measurement":true,"same_source_key":true,
 "same_record_id":false,"same_observed_at":false}
```

Instead of reusing the original local receipt, the fallback admits another
record/time for the same source fact. This is not a native-provider test or a
claim that the final receiver duplicated rows: the local continuity contract
already fails before transport.

**Additional directly related availability regression:** with a demonstrably
writable common SQLite ledger, make only the project's `.productcoach` path
unusable. `open_state` returns `storage_unavailable`: mandatory peer coordination
discards the usable common ledger, and `invoke` calls coordination before its
degraded/unresolved-identity handling. Recording now requires both roots writable
instead of the specified common-ledger **or** permitted project fallback path.
Locations: `observation_state.py:128,892-910`;
`observability.py:199-205`. Preserve this as a storage-path diagnostic, not an
excuse to claim continuity when no checkpoint could be written.

**Impact/obligations:** high; S1-C1/C2/C3, C1/C3, Q-DUR/Q-COMPAT/Q-LIGHT,
native stable-source receipt and allowed fallback contracts. The first fix did
not close F001; same owner, family, finding and loop remain.

**Bounded resolution strategy for escalation:** A4 must reconcile ownership of
the explicit project's checkpoint versus a recovery-selected peer. A potential
correction must demonstrate A→B→reopen-B→native-observe→common-outage→B-replay
with unchanged receipt/record/time; independent B-only and common-only writable
cases; no copy into another project's checkpoint; no scan or loss of retained
locations. Retain the existing alias-conflict, partial-intent, cursor/ack/lease,
bounded-batch and progress-budget controls. Do not prescribe a second blind
retry or require a new dependency/transport service.

### OBX-S1-F002 — resolved — original contradictory work/workflow association

`tools/observability.py:287-302` now validates normalized work, workflow,
step/parent execution, actor and runtime before semantic intents/v1/binding
commits. The two independent focal tests exercise mismatches with no intent,
binding or v1 append, exact matching, canonical registered work, non-step parent
execution and reopen/replay. The original cross-work/workflow acceptance is
closed. Resolution does **not** approve the new logical-context comparison;
that distinct introduced regression is F005 below.

Resolution evidence: this section, the independent four-test command and
matching `CHK-S1-FIX1-FOCUSED-v1`.

### OBX-S1-F003 — resolved — full HTTP ack framing

`tools/observability.py:438-464` now requires one bounded decimal Content-Length,
no Transfer-Encoding, and complete byte consumption with `response.length==0`.
The actual stdlib parser focal test covers valid fixed-length `{}`, truncation,
invalid/duplicate lengths, TE+CL, incomplete/complete chunked and missing length.
Invalid/ambiguous frames remain `retry_due`, with no cursor movement; marker
headers are not reflected. Existing watchdog/proof checks remain unchanged.
This closes the original invalid-ack case, not final-store durability.

Resolution evidence: this section and the independent actual-parser focal test.

### OBX-S1-F004 — resolved — schema-owned integer lists

`tools/observation_contract.py:307-322` now follows `spec.items`, preserving
bounded integer operation lists and UUID-only identity lists. Independent
positive and boolean/negative/oversize/string/wrong-item tests pass; the
non-step combined-record test also consumes `failing_operations=[1]`.
Original strict v1 schema/standalone behavior is unchanged.

Resolution evidence: this section and the independent typed-list/combined tests.

### OBX-S1-F005 — new blocking regression — logical-physical-context-association

**Do not equate the logical PC context-pack with the execution context.**

`tools/observability.py:292-302` invents
`binding.logical_context_id == event.agent_context_id` as a required equality.
The unchanged v1 schema defines `agent_context_id` as the context that executed
the step, used to check execution independence. It is not the logical pack ID.
The PRD explicitly separates native context/session, logical PC context-pack and
actor (`docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md:639`);
architecture §13 PO-2 carries the logical context separately.

**Independent reproduction:** a valid semantic step for one invocation/project/
work/workflow/actor/step span and a binding matching all those facts, with a
known logical pack UUID distinct from the known executing-context UUID in
`event.agent_context_id`. Both are valid safe UUIDs. `semantic_record` rejects
`binding_scope_conflict` and creates zero intents. Removing the logical pack or
falsely replacing it with the executor ID avoids this new comparison; neither
is a valid way to preserve known distinct metadata. The added producer negative
test encodes this incorrect equality, so its green result is not proof of the
product contract.

**Impact/obligations:** high; related to F002 but a distinct newly introduced
identity-conflation defect. S1-C1/C3, C2, Q-HONEST/Q-COMPAT; logical/physical
identity separation. Relevant standards: STD-API-003, STD-ARC-005, STD-TST-001.

**Required change after escalation disposition:** preserve the distinct domains;
validate a logical pack only against explicitly evidenced logical-pack facts,
not the executor identity. Do not weaken work/workflow/actor/step/runtime
checks or native issuer verification. Positive coverage needs distinct logical
pack/executor/native-session IDs, with negative checks for genuinely conflicting
facts within each domain. No requirement or authorization for new native runs.

## Gate, scope and continuity

- Resolved: **F002, F003, F004**. Pending/blocking: **F001, F005**.
  New: **F005**. No deferred findings or accepted risk disposition changes.
- `repeated_failure=true` for still-open F001, category `code_defect` and
  overlapping original S1 criteria. Escalate immediately through A4 → A2 → A1 under
  frozen review continuity/limits; do not silently schedule attempt 3.
  Any authorized continuation preserves this loop and its authorization ref.
- Retry standards checked by impact: applicable ARC/API/SEC/ERR/TST/OBS and
  project stdlib/unittest rules from the original effective set; original
  unaffected review coverage/evidence is retained, not repeated or promoted
  into a whole-product approval.
- Global ignore/layout and S2 inventory remain separate pending obligations;
  no waiver or current global PASS. No S1 interface freeze, S2 start, QA state
  transition, native support, PG durability or UI acceptance.
- The Docker additional old-engine/routing guard remains declined with scoped
  accepted risk; no re-review or manufactured QA/AC-006 approval.
- Durable shared index updated from revision **6** to **12** through frozen
  `delivery.py` expected-revision/lock/atomic replacement: five finding
  dispositions plus the actual attempt-2 rejected handoff. Attempt 1 and all
  old evidence references remain. Strict handoff validation returned `OK`.
  Actual loop result: `problems=[]`, `repeated_failure=true`,
  `rejection_count=2`, `action=escalate`, `reason=repeated_failure`;
  canonical escalation path `A4 → A2 → A1 → stakeholder`.
