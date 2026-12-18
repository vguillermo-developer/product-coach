# S1 — independent Code Reviewer (A8), W5.2, attempt 1

**Verdict: rejected. Four blocking, reproduced code defects.** S1 is not
approved and its shared interface is not ready to freeze for S2.

`review_kind=story`; `story_ids=[S1]`; `review_cycle=1`.
`rejection_feedback` is the complete object in `S1-handoff.json`.
`standards_checked` (declared S1 refs):
`STD-ARC-001/002/004/005`, `STD-STY-001/002`,
`STD-ERR-001/002/005`, `STD-API-001/002/003`,
`STD-SEC-001/002/003/004/005`, `STD-TST-001/002/003/004`,
`STD-OBS-002/004`, `STD-PRJ-001/002`, `STD-STK-001/002/003`.
Other effective rules were assessed for applicability; unmodified frontend,
dependency packaging and VCS operations are not claimed as executed checks.

## Identity, scope and continuity

- Work: `PRD-product-coach-v4-observability-export-01`; owner `A8-obx`.
- Actual reviewer context: `ses_d9b00838cffeafL90q7Q2OhKP1`, obtained from
  `OPENCODE_SESSION_ID`; persistent, nonproducing `subagent`.
- Actual producer: `ses_d9b010c37ffe2sGI2OQ0ihKIyN`; distinct from reviewer.
  Execution independence **achieved**, not merely assignment preparation.
- Real project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Operating root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Instructions/helpers are frozen; live SKILL/recording changes were reviewed
  only as product. No refresh, pin change, code edit, commit or agent launch.
- Reused existing telemetry span `w52-a8-obx-s1-01`, start event
  `c3825444e9e64000aa6f445e394046dd`, actual start
  `2026-12-11T12:53:48.103685Z`. Usage interruption did not start a new
  review, iteration or rejection cycle. Usage counters are unavailable.
  Actual end `2026-12-11T17:06:34.223578Z`, event
  `7302a43685374e498a1dc3b1a6c58253`; receiver rejection event
  `fd4c2e4fd91f4bd787dd2ff7ae9ec582`.
- Requested model `github-copilot/gpt-6.1-sol#high`; actual inherited model
  `openai/gpt-6.1-sol`; per-role conformance is not verified.
- Family `obx-shared`; stable review loop
  `PRD-product-coach-v4-observability-export-01/S1/W5.2`.
  First submission, no prior rejection, `repeated_failure=false`.

The supplied temporary completion, contract map and check records are accepted
as usable review context. The **implemented-story submission is rejected** for
the defects below; this is not a rejection for malformed/missing handoff input.
See `S1-handoff.json` for the receiver's strict structured disposition.

## Reviewed content and evidence identity

Read all 15 delivered product/test files, including untracked files:
the observation YAML, three new tools, telemetry delta, both live prompt
deltas, both initializers, all four test modules and both shared fixtures.
Compared boundaries, C1/C2/C3/C8, PO F/V1 cases, architecture, dependency/risk
dispositions and effective standards. Reviewed prompts were not adopted.

- Exact story content:
  `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`.
- Submitted patch:
  `implementation/S1-diff.patch`,
  SHA256 `26e040eb35d16f0cf53378eb5bd9f79525a6b65f31440a142eea3b70f04c54c0`.
  Recomputed hash matches. Reconstructed every target from its unified patch
  and immutable HEAD, using `/dev/null` for new files: **15/15 target bytes
  match the working tree**, exactly the supplied `product_files` list.
  This check did not rely on tracked-only diff statistics.
- All 15 targets are inside S1 boundaries. The three pre-existing dirty user
  PRD/standard files match their entry/check-record hashes and are excluded
  from the S1 delta.
- Shared bundle:
  `sha256:702ce273077c1c8f3432bc2e53d02bbe4aed82aae95bc1a433c14605b0e5aec5`.
- Architecture and dependency source references are those in the exact plan;
  no new requirement, Docker guard or scope waiver is introduced.

### Verification reuse, not repeated campaigns

Recomputed fingerprints with the **frozen** `delivery.fingerprint`, explicit
real-project files, requirement refs, check identity and declared environment.
Current Python `3.15.3`, macOS `27.0 arm64`, SQLite `3.55.0` match the declared
relevant environment; bytecode is disabled.

| Producer evidence | Current identity | Treatment |
|---|---|---|
| `CHK-S1-FOCUSED-v1`, 41 passing | matches `sha256:21d8da5fb7d123303e86cab3923231a240c5b7385ea89b97e98272025475d608` | Reused as producer evidence, not independent approval |
| `CHK-S1-LEGACY-v1`, 39/40 | matches `sha256:8037dfff496fb0939795f753ef5ecb66dc91acbde017f901931a003ae6593661` | Retained failed result; functional tests are not a full-suite PASS |
| `CHK-S1-WHITESPACE-v1` | matches `sha256:6913de321f2406253e9ad3e5d82a8491d72ce18e6fa5d97ef0a728b7cf49d29a` | Reused for its actual tracked-diff scope |
| Layout/build diagnostic records | their declared fingerprints no longer match all current inputs | Historical failures only; not reused as current executions or passes |

No whole focused suite or global campaign was rerun by A8. New independent
checks were targeted in-memory/API/stdlib-HTTP framing reproductions of the
specific risks below. Filesystem fixtures used a temporary directory under
this work's `validation-sandbox`; no real HOME, Docker, provider, native setup
or browser was touched. No PostgreSQL/native/UI validation is claimed.

## Blocking findings

### OBX-S1-F001 — fallback-ledger-continuity — high

**Same semantic event acquires different work/record identities across common
and project fallback ledgers; recovered common state also hides fallback work.**

Evidence: `tools/observation_state.py:360-378,578-587`;
`tools/observability.py:264-306,314-337,575-589`.
`register_work` generates a ledger-local random work alias and the semantic
intent generates a ledger-local receipt/record ID. `open_state` selects one
ledger without reconciliation or recording/reporting known pending locations.

Independent reproduction:

1. In an isolated project, create the explicitly named synthetic canonical
   `PRD-a8-s1-fallback-01.md`. Invoke using common State A and `semantic_record`
   an event with stable event ID and timestamp, canonical work/trace.
2. Make the explicit common-root path unusable (file instead of directory),
   resolve `open_state` to project fallback B, invoke the same project and
   submit the exact event with the new invocation handle.
3. Read both safe queued bodies and the original local v1 file.

Observed:

```json
{"scope":"project_fallback","outcomes":["committed","committed"],
 "same_project":true,"same_measurement":true,"same_record_id":false,
 "same_work_id":false,"v1_lines":1,"queue_rows_across_ledgers":2}
```

Separately, enqueue in fallback first, then resolve an available common root:
fallback backlog is `1`, but the newly selected common status reports backlog
`0` and has no known-pending-location reference; the fallback file still exists.
No receiver code was used or assumed: the produced replay identities already
disagree with the shared `(project, work, event)` semantic dedup contract.

**Obligations:** S1-C1/C2/C3; C1/C3, Q-DUR/Q-COMPAT;
architecture §§5–7,13 PO-2; PRD lines 742–745,783–785.
Relevant standards: STD-API-003, STD-TST-001.

**Required change:** preserve/reconcile the same semantic identity and original
receipt across allowed storage-path transitions, and retain explicit visibility
and bounded recovery of known pending fallback locations. Do not repair this
by dropping fallback data, inventing final-store success, scanning unrelated
projects or deferring the S1 obligation to S2. Add fallback-first/common-first,
restoration/reopen, replay/conflict tests, including canonical work aliases.

### OBX-S1-F002 — combined-binding-scope — high

**Combined semantic recording commits a native binding for a different
work/workflow than the semantic event it purports to bind.**

Evidence: `tools/observability.py:279-285,338-347`;
`tools/observation_state.py:399-430`.
The combined check compares actor, invocation and project only. The later
State check compares project/runtime, not the semantic work/workflow.

Independent reproduction: use a valid invoked project and valid safe
`step_start` event for work A / W5 / A5; add a valid `pc_binding.v1` for the
same invocation/project/actor/runtime, but another opaque work B / W4.
Call `semantic_record`. Observed `outcome="committed"`; the queued semantic
projection belongs to work A/W5, while the returned committed bind receipt
belongs to work B and its stored binding says W4. No malformed input, missing
host permission or producer-context reuse was needed.

**Obligations:** S1-C1/C3; C2, Q-HONEST/Q-COMPAT;
architecture §13 PO-2; PRD dispatch-time binding contract.
Relevant standards: STD-SEC-002, STD-API-003, STD-TST-001.

**Required change:** validate the binding's semantic association against the
normalized event and registered work before committing the combined operation;
reject conflicting work/workflow and other supplied logical/producer identity
facts. Do not return an activatable committed receipt for a contradictory
association. Add positive exact-match and negative same-actor cross-work/
cross-workflow tests, including retry/reopen behavior. This is shared S1
recorder integrity, not permission to redesign native issuer verification.

### OBX-S1-F003 — http-full-ack-framing — high

**A truncated HTTP success body is accepted as full ack and advances cursor.**

Evidence: `tools/observability.py:418-436,511-514,529`;
`tools/observation_state.py:229-240`.
The client uses `HTTPResponse.read1` until EOF but never verifies that the
declared response body finished. The actual stdlib `read1` EOF path can return
empty bytes with a positive unconsumed Content-Length.

Independent deterministic reproduction: use the real
`http.client.HTTPResponse` parser over an in-memory wire, supplying a valid
authenticated challenge followed by:

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 100
Connection: close

{}
```

Only the two bytes `{}` exist before EOF. Patch only the connection/wire, not
the HTTP parser or drain result; enqueue a record with cursor sequence 7.
Observed:

```json
{"response_declared_bytes":100,"actual_body_bytes":2,
 "drain":{"sent":1,"state":"acked","reason":"none","backlog":0},
 "cursor":{"00000000-0000-4000-8000-000000000005":7}}
```

**Obligations:** S1-C2; C3, Q-DUR; architecture §6 full-ack/cursor sequence;
PRD lines 751–765. Relevant standards: STD-SEC-002, STD-TST-001.

**Required change:** require complete, unambiguous supported HTTP response
framing before treating parsed `{}` as a full ack. Truncated/disconnected or
ambiguous responses retain retryable uncertainty and must not advance cursors.
Cover short Content-Length and relevant transfer-framing paths with the actual
stdlib parser while retaining response/deadline limits. This proves client
handling only, not PostgreSQL durability.

### OBX-S1-F004 — semantic-list-types — medium

**A valid required integer list in existing semantic telemetry is rejected
as an opaque-identity list.**

Evidence: `tools/observation_contract.py:307-317`;
unchanged `core/schemas/telemetry_event.v1.yaml:118-125`.
`safe_semantic` applies `opaque(item)` to every list, ignoring the declared
item type. `freshness_check.failing_operations` is a list of integers.

Independent reproduction: construct a complete safe `freshness_check` event
with `result="conflict"`, UUID event/span/parent/trace/PID references, a safe
PRD UUID work reference and `failing_operations=[1]`.
The actual strict v1 `Schema().validate_event(event, work_id)` returns `[]`;
`safe_semantic(event)` raises `ContractError("invalid_identity")`.
The failure disappears for an empty list, explaining why happy-path fixtures
can miss it.

**Obligations:** S1-C1; C1, Q-COMPAT; required safe semantic dictionary fields.
Relevant standards: STD-API-003, STD-SEC-002, STD-TST-001.

**Required change:** select/validate list elements using their schema-owned
types, retaining valid bounded numeric operation indexes and UUID-only identity
lists. Keep unsafe strings rejected without reflection; do not weaken the
original v1 schema. Cover nonempty integer lists and negative wrong-item types.

## Standards, exclusions and baseline disposition

Checked S1's declared ARC/STY/ERR/API/SEC/TST/OBS/PRJ/STK rules and applicable
effective default rules against the actual delta. Architecture/module ownership,
stdlib/unittest layout, strict separate v1, no third-party dependency, no
unrelated test weakening and no generated-output hand edits were inspected.
All findings above are **code defects in existing S1 obligations**, not requests
for broader scope or new architecture. The checked-rule list does not assert
that failed/pending global gates passed.

- The optional nonblocking telemetry lock delta preserves default recorder
  behavior by inspection and matching legacy functional evidence. It does not
  make the failing freshness projection valid.
- Closed fields, UUID validation, selected-before-write metadata, fixed safe
  error codes, original runtime lookup and bounded proof-before-send transport
  are present. These positives do not cure contradictory binding scopes,
  fallback identity drift or invalid HTTP ack acceptance.
- A4's `implementation/baseline-integration-disposition.md` and
  `minimal-plan-delta-proposal.json` were read as documentary evidence only.
  `.gitignore` literal-entry failure is pre-existing; broad `.productcoach/`
  already ignores telemetry. It is not a new S1 privacy regression.
- New-resource inventory/build failure is an intermediate integration
  obligation owned by S2, not a baseline failure and not a PASS. A4's proposed
  exact `.gitignore` boundary delta requires genuine A2 confirmation/persistence.
  Neither memo changes this reviewed code or waives any finding here.
- No extra Docker old-engine/routing guard is required. The scoped risk remains
  accepted/unverified; committee 2/3, unanimity fail, QA reject/continue-search
  stay intact. No AC-OBX-006 verified/PASS claim.
- No claim about native/provider support, UI, final-store durability, full
  product security or global suite completion.

## Required next delta and durable memory

New/pending IDs: **OBX-S1-F001, OBX-S1-F002, OBX-S1-F003, OBX-S1-F004**.
No resolved or deferred findings; no disposition changes or accepted exceptions.
All four remain blocking. A5 corrects only S1 boundaries; any actual boundary
need goes to A4, never an out-of-scope reviewer code fix.

Persisted these findings and the actual rejected handoff through frozen
`delivery.py update`, from expected revision **1** to **6** (four findings
and one handoff). Frozen validation returned `OK`; loop result:
`problems=[]`, `repeated_failure=false`, `rejection_count=1`, `action=retry`.
Durable common index:
`.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/review-memory.json`.
No earlier findings/history were overwritten.

On retry, keep this context, family, finding IDs and loop. Supply a concrete
fix delta, `change_rationale` addressing all failed criteria, original loop key,
and focused regression evidence. Verify changed behavior and plausible affected
consumers rather than automatically repeating all global tests.
Apply frozen `MAX_REVIEW_CYCLES`; a repeated substantive failure escalates
immediately to A4. Interruption/resumption does not reset attempt 1.
