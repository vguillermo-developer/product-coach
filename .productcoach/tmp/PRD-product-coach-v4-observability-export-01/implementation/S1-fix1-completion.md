# S1 first correction — submission attempt 2 (A5)

**Producer outcome:** four requested code corrections implemented; S1 ready for
the same independent A8 to review. **Not an A8 resolution/approval.** Original
attempt-1 rejection, review-memory findings and evidence remain intact.

## Status block

- **current_story:** S1, `in_review`; first correction, W5.1 iteration2;
  next submission/review attempt2 in the original S1/W5.2 loop.
- **boundary:** only `tools/{observation_contract,observation_state,observability}.py`
  and `tests/observability/test_{contract,state,delivery}.py` changed from the
  reviewed attempt-1 bytes. No other story, dependency, native issuer redesign,
  `.gitignore`, inventory, PRD or engineering-standard change.
- **deferred_items:** S2–S10 remain pending under the original plan; baseline
  ignore and S2 inventory disposition remain separate, not fixed/waived here.
- **cross_story_exceptions:** none.
- **reconciliation_notes:** `S1-fix1-contract-delta.md` documents corrected
  continuity, binding association, response framing and typed-list behavior.
  It supplements, never overwrites, the historical contract map.
- **qa_validation_mode:** focused stdlib developer regression/fault tests.
- **e2e_validation_status:** not_authorized / not_run.
- **manual_validation_owner:** none for this offline API delta; later planned
  A6/A3/A7 visual/native obligations remain unchanged.

## Change rationale and concrete evidence

| Stable finding | Correction / positive and negative regression |
|---|---|
| OBX-S1-F001 | Transactionally checkpoint original metadata/intents/records to the explicit project fallback. Recover known locations in bounded batches; retain original work/record/receipt/provenance across both transition directions, reopen and interrupted intent completion. Reject conflicting aliases/intents without overwriting evidence. Preserve blocked/partial/backoff/lease state and only actual verified ack/cursor information. Expose unrecovered/unknown locations, rotate fairly under a frozen clock, avoid scans/recreation of missing projects, and deduplicate physical journal copies. |
| OBX-S1-F002 | Validate normalized work/workflow and all supplied producer/logical association facts before semantic/binding commits. Same-actor cross-work/workflow/execution/context/role/runtime negatives leave no semantic intent, v1 append or activatable receipt. Exact matching, registered canonical work, non-step parent execution, replay and reopen positives pass. Native issuer verification is unchanged. |
| OBX-S1-F003 | Actual stdlib HTTPResponse parser must consume a complete uniquely framed supported response. Valid fixed-length200 `{}` passes; truncated, duplicate/mixed Content-Length, TE and missing-length cases remain retry_due with no cursor movement. Untrusted header markers do not enter diagnostics. Existing proof, body and total-time bounds remain. |
| OBX-S1-F004 | Follow schema-owned list element types. Nonempty freshness operation indexes pass original strict v1 and safe combined recording; boolean/negative/oversize/wrong-item lists reject safely. Identity lists still require UUIDs. No v1 schema relaxation. |

These are **producer-addressed, pending A8 verification**, not reviewer-resolved
IDs. Review-memory revision6 was read; no finding, vote or disposition was edited.

## Actual checks and immutable source delta

- `S1-fix1-red-checks.json`: first five targeted regressions added and executed
  **before** production fixes; reproduced all four families (failures/errors).
- `S1-fix1-checks.json`: exact commands/results, timestamps, input files,
  requirements/rejection reference, environment and frozen-helper fingerprints.
- **52/52 focused S1 tests pass** (exit0); includes original independent fixtures.
- **Legacy telemetry39/40** (exit1): only the pre-existing literal-ignore
  `LayoutTest.test_gitignore` fails. No false40/40 claim; tests not weakened.
- `git diff --check`: pass. No whole-repository campaign or layout/build rerun;
  known baseline/S2 diagnostics are not promoted to current passes.
- No actual Docker, PostgreSQL, native/provider or browser checks. Fixture
  success does not prove final-store durability, native usage or UI acceptance.

`S1-fix1-diff.patch` is a **fix-only delta against the exact attempt-1 source**,
reconstructed from reviewed `S1-diff.patch` plus immutable HEAD, including new
untracked files. Base submission SHA256:
`26e040eb35d16f0cf53378eb5bd9f79525a6b65f31440a142eea3b70f04c54c0`.
Fix delta SHA256:
`df1a83c22c3bcf69f78946c0d71ee81d1277de89be06c94996ba327e8a4b4525`.
Current hashes for all15 product files are in the check record. Original
checks/patch/completion/map and interim correction evidence are preserved.
The three existing user PRD/standard hashes still match attempt1.

## Compatibility / transition

- **compatibility_impact:** fixes existing S1 obligations, not new product scope.
  Original v1 schema, standalone recorder/default report and source JSONL stay
  unchanged. The required numeric list is now accepted instead of incorrectly
  rejected. Known-field privacy selection and native unknown-actor limits remain.
- **before → after:** storage switching no longer creates a new local semantic
  identity or hides known fallback work; contradictory combined bindings reject;
  incomplete HTTP success is uncertainty, not ack; typed safe numeric lists work.
- **transition_required:** no JSONL rewriting or data deletion. Internal
  checkpoint/known-location tables are additive to the unreleased own SQLite
  state. Common recording now coordinates its explicit project checkpoint;
  denied persistence reports pending/degraded rather than fabricated continuity.
  Divergent existing aliases/intents stop safely; no automatic winner is invented.
- **regression risks / mitigations:** cross-store partial commit and stale retry
  state (checkpoint/reopen/fault tests); copied/moved roots (existing identity
  tests plus physical-copy case); logical/physical context confusion (parent
  execution and exact-match tests); protocol truncation (real parser fixtures);
  legacy list semantics (strict-schema and combined positive/negative consumers).
- **PID-impacting notes:** none; no W4 requirement or new permission requested.

## Receiver / runtime

Same producer `ses_d9b010c37ffe2sGI2OQ0ihKIyN`; same persistent nonproducing A8
`ses_d9b00838cffeafL90q7Q2OhKP1`. Original loop:
`PRD-product-coach-v4-observability-export-01/S1/W5.2`, prior rejection attempt1.
`S1-handoff-request-2.json` carries the rationale, prior rejection and fix refs;
its receiver result remains unset for A8 to supply.

Real project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Operating ProductCoach root remains
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Live product prompt changes are not operating instructions. No refresh,
global/home install, host setting, subagent, commit/index mutation or QA transition.
Own actual iteration2 start/end and unavailable usage: `S1-fix1-telemetry.json`.

## Resumption finalization — 2026-12-12

Metadata-only finalization: no code changes or tests rerun. Frozen
`delivery.fingerprint` confirms all3 complete check records match current inputs;
all15 product hashes match the final submitted snapshot. The fix delta remains
`df1a83c22c3bcf69f78946c0d71ee81d1277de89be06c94996ba327e8a4b4525`.
Details: `S1-fix1-finalization.json`.

The original iteration2 start is 2026-12-11T17:38:49.428560Z. Its missing end was
recorded at the actual finalization time, 2026-12-12T00:17:17.632752Z, using the
same frozen helper/span/iteration. `S1-fix1-telemetry.json` now exists. This
interval includes the usage-limit pause; it is not claimed active-work time.
Usage remains unavailable without fabricated counts.

Current plan SHA256 `95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`
is the separately persisted S2-only boundary amendment; S1's approved content
is unchanged. No `.gitignore` implementation was performed. All handoff payload
refs exist; attempt2 is ready for the same A8. Review-memory remains revision6,
untouched by this producer; no reviewer disposition is implied.
