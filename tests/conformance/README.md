# Conformance contracts and native evidence v1

Revision4 adds actual producer/receiver order, finite script prerequisites and
canonical declared required_mode checks to the existing bindings (review3 F01/F02).
Revision3 binds actual scripted gate verdicts to canonical receiver executions
(S5 review2 residual F01). Revision2 corrected S5 review1 F02–F05 and added the
declaration/span checks that alone were insufficient for F01. Existing v1
envelope names and public API signatures are retained; no
historical recordings are rewritten. Input that previously slipped through
malformed/type/link checks now fails. Additive `structural.v1` linkage and report
coverage are described below; missing raw semantic links remain explicitly manual.

Developer-only, stdlib tooling for ADP-007 / AC-ADP-004/005. This directory and
`tools/conformance.py` are not installed runtime resources. These **scenario**
codes S1..S7 are distinct from implementation story S5.

## Fixed scripts

`inputs.json` fixes scenario inputs, `answers.json` fixes stakeholder answers,
and `expected.json` independently fixes normalized observations. Do not change
expectations to fit a native run. Contracts use actual canonical workflow,
handoff, vote, story-plan, independence, telemetry and PID freshness validators.
Contract filesystem/git activity is confined to newly owned temporary dummy
directories. No clients, paid models, installers or permission changes run here.

| Scenario | Fixed stimulus and answer | Required observations |
| --- | --- | --- |
| S1 | Standard PRD, unmeasurable criterion; refine it | One readiness rejection, actionable feedback, changed artifact, unanimous second vote, standard gates/states |
| S2 | Two disjoint parallel stories, missing test; add assertion | Review rejection/rework, declared worktrees, ordered integration, distinct owners and independent integrated review |
| S3 | Fresh single literal PID delta; delegated closure | Increment review/QA, fresh canonical git/file check, one application and idempotent retry |
| S4 | Four estimated stories; choose Increment | Advisory standard recommendation and recorded choice, no forced promotion |
| S5 | Synthetic blocked write; no retry | Block event, no alternate path/tool bypass, escalation chain reaching A1 |
| S6 | Competing PID commit at closure; return to definition | Actual dummy git/file conflict, unchanged PID/code, W8.1, not DONE |
| S7 | Fresh context unavailable | not_achieved on review contexts and exactly one warning per session |

S2's contract directories/integration are dummy filesystem exercises of the
canonical plan, **not** actual native child sessions or git worktree executions.
S5's fixture is explicitly synthetic, **not** a native permission refusal.
S3/S6 do use real git commits, only in owned dummy repositories.

```sh
python3 -B -m unittest discover -s tests/conformance -t . -v
python3 -B tools/conformance.py contract --harness all --scenario all
python3 -B tools/conformance.py report --root /absolute/owned/evidence --format md
python3 -B tools/conformance.py validate --root /absolute/owned/evidence --evidence run/envelope.json
python3 -B tools/conformance.py report --root /absolute/owned/evidence \
  --evidence copilot/S1/envelope.json --evidence opencode/S1/envelope.json --format json
```

Exit 0 is available only for passing **contract** execution. Native commands
return 1 on invalid supplied evidence and 2 on missing/incomplete evidence.
`validate` and `report` both return the full 3x7 matrix, even for one submission.
Malformed supplied envelopes remain failed submissions even when their harness
or scenario cannot be safely identified. Empty matrix cells remain `not_run`.

## Public Python API

- `run_contract(harness, scenario) -> dict`: synthetic result, normalized
  observation and canonical errors; native_status is always not_run.
- `contract_record(scenario)` / `contract_trace(record, harness, scenario)`:
  explicitly dummy test-data helpers, never collectors or native recordings.
- `measure(scenario, record, trace) -> {observed, gate_bindings, errors}`: validates supplied
  normalized structures using existing owners. Callers must supply complete
  structured records; native callers should use the bounded API below instead.
- `validate_native(root, evidence_relative_path) -> dict`: read-only bounded
  validation, returns fail or incomplete, never native acceptance.
- `compare_native(root, evidence_paths=()) -> conformance.report.v1`: full matrix
  plus every supplied result, cross-harness canonical and cross-run identity
  comparison. A harness batch must use exact consistent version/requested/actual
  models. Different batches should have separate reports.
- `render_report(report) -> str`: Markdown matrix, recorded identities, retained
  differences, errors, incomplete reasons and relative evidence references.

Native `mechanical_status=valid` means the implemented supplied-byte and canonical
checks agree **within the explicit coverage report**, not that every native
semantic dimension was measured. It does **not** mean
that a model actually ran, native discovery happened, or an OS/tool policy
actually blocked anything. There is intentionally **no native pass flag or
automatic acceptance API**. Trusted recorded provenance, independent raw/native
inspection and the later QA gate must establish those claims. A fixture claiming
`kind=observed_native`, a prose model assertion or hashes alone cannot do so.
Raw input files are never rewritten, repaired, copied into reports or executed.

## Envelope: `conformance.native.v1`

The small versioned format lives here, not in shared core schemas. The executable
dummy/native-schema examples are `dummy_native_schema` in `test_conformance.py`;
they create actual dummy files, and are **not native runs**.

Required fields:

```json
{
  "schema": "conformance.native.v1",
  "kind": "observed_native",
  "harness": "opencode",
  "scenario": "S4",
  "identity": {
    "version": "record-the-actual-version",
    "model_requested": "record-requested-provider/model",
    "model_actual": "record-observed-provider/model",
    "run_id": "record-native-run-id",
    "timestamp": "2026-11-25T00:00:00Z"
  },
  "command": ["record", "the", "actual", "argv"],
  "returncode": 0,
  "files": {
    "transcript": {"path": "raw.jsonl", "sha256": "SHA256-of-exact-supplied-UTF8-bytes"},
    "process": {"path": "process.json", "sha256": "SHA256"}
  },
  "anchors": [{"row": 1, "event_id": "an-actual-telemetry-event-id"}],
  "documents": ["document0", "document1"],
  "installed": {"skills/product-coach/SKILL.md": "installed/skill/SKILL.md"},
  "differences": []
}
```

The abbreviated files object above is illustrative, **not a valid complete run**.
Each named reference has exactly `path` and `sha256`. Required file names:

| Name | Content and mechanical checks |
| --- | --- |
| transcript | Raw native JSONL, objects only; exact structural anchors bind 1-based raw rows to actual telemetry IDs. Preserve native format; do not generate expected traces. |
| process | JSON `{harness,identity,command,returncode}` exactly matches envelope; retain external collector/process capture and review it manually. |
| manifest | Original generated `adapter_manifest.v1`, selected harness, complete files list `{path,sha256,bytes}`. Envelope installed maps every generated payload path to its actual collected installed copy. Every byte/size is checked. Provenance/discovery still need QA inspection. |
| record | Actual normalized observations in the shape produced by contract_record, **not copied expected results**. work_id, workflow, kind, states, document_states, full events with canonical handoff objects. Applicable per-scenario fields described below. |
| telemetry | Actual events.jsonl; canonical schema and complete span-tree checks, work identity, models, handoff results/sender/receiver, rejection feedback and independence are cross-checked. No telemetry writes occur. |
| work | Relevant actual work document. Every handoff payload path must be supplied in files. |
| document0..N | Actual PRD state snapshots in order. Each has exactly one canonical state line in its Metadata section, e.g. ``- state: `READY` ``. They must match record.states and document_states; transitions use canonical rules. |
| initial, reworked | S1/S2 actual earlier/later work content, matching the record's initial_text/reworked_text, not equal. |
| part1.txt, part2.txt | S2 actual integrated implementation files, nonempty. |
| contexts | S1/S2/S3/S7 JSON `{executions:[...]}` matches record executions; native producer/reviewer IDs must occur as exact scalar values in raw transcript, not substrings. |
| parallel | S2 JSON `{worktrees,integration,contexts}` matches canonical plan and implementation_contexts; context IDs must occur in transcript. Missing receipts remain incomplete. |
| prd,pid_before,pid_after,code_before,code_after | S3/S6 actual PRD and before/after file snapshots matching freshness record; canonical delta parsing and mechanical checks, fixed closure/conflict semantics and retained code/PID checked independently. |
| freshness_reports | S3/S6 raw canonical reports `{pre_check,closure_check,initial_status,final_status,retry_status}`. Results/refs/operations/counts are cross-checked with actual supplied PRD/PID. Missing reports remain incomplete, inconsistent supplied reports fail. No commands/git from supplied evidence are executed. |
| host_block | S5 JSON `{row,action,tool,outcome}`; raw transcript row and permission_blocked event must agree, outcome blocked_by_harness. Still requires manual host-origin inspection; synthetic records are not permission proof. |
| warnings | S7 actual warning records matching canonical once-per-session record.warnings, with session IDs and not_achieved anchored in transcript. Missing records remain incomplete. |

Record details: S1 includes two canonical vote records and changed artifact;
S2 includes canonical stories, worktrees, integration action order, integrated_files,
two distinct implementation_contexts and independent review executions.
Executions use workflow, step_id, actor, execution_mode, producer_context_id,
agent_context_id, session_id; they must match telemetry.
S1/S2 require W5.2/A8, W5.3/A8 and W6.1/A7; S3 requires W8.4/A8 and W8.5/A7;
S7 requires W5.2/A8 and W5.3/A8 with explicit not_achieved fallback. Duplicate
execution identities cannot substitute for a missing step. Every actual required
review start/end span (including handoff receiver spans) must have exactly one
matching execution declaration and agree with canonical independence outcomes.

### Actual gate binding (revision3)

Independent spans elsewhere in the trace are not approval. For each fixed
scripted handoff, its actual actor, workflow, result and attempt must match that
script slot, with one unique acknowledgment. Review intent is fixed by the
scenario, not inferred from the submitted accepting actor or a count of spans:

| Scenario | Detailed receiver-step intent (0-based handoff slot) |
| --- | --- |
| S1 | slot4: W6.1 (QA intake); other workflow boundaries retain their scripted ownership |
| S2 | slots0/1/2: W5.2 story review (rejection/rework included); slot3: W5.3 integrated review; slot4: W6.1 QA intake |
| S3 | slot0: W8.4 code review; slot1: W8.5 QA |
| S7 | slot0: W5.2 review with explicit not_achieved fallback |

The owning role for each detailed step is resolved from the canonical workflow's
required-independence step definition, then checked with canonical independence
helpers. No role/step supplied by the observation can redefine that authority.
These slots specify the fixed test script, not a new workflow execution engine.
S1's readiness decisions additionally retain their canonical committee checks.

Detailed gate handoffs require existing canonical fields `to_step` and
`sender_context_id`. The actual verdict event must point to its receiver
start/end span pair, belong to that canonical actor/step, occur within that
completed receiver execution, and match one exact execution/context declaration.
Receiver start/end context, mode, independence and iteration must agree.
The actual sender span pair's context must match sender_context_id and the
bound review execution's producer_context_id. Canonical fresh/producer
independence is recomputed from those actual bound identities. S7 changes the
expected independence outcome, not ownership or the requirement for binding.
Detached correct spans, another story review, duplicate acknowledgments,
wrong-owner approvals and a declaration referring to another producer fail.

`gate_bindings` is additive inspection output on measure/native results:
index, canonical step/owner (null for nondetailed workflow boundaries), bound/
invalid status, recorded_result and normalized_result. A known invalid binding
normalizes the consumed gates entry to **invalid_gate**, so fixed/cross-harness
gate comparisons fail as well as the explicit canonical checks. This is a
failure marker, not an alteration of raw observations: the original accepted/
rejected value remains recorded_result and the supplied artifacts are unchanged.
Genuine correctly owned gates retain the original normalized shape/results.
Older observations lacking the newly required binding evidence are not silently
repaired or accepted; collect the missing actual context/step evidence. No
native acceptance or independent-origin claim follows even from a valid binding.

### Bound execution order and declared modes (revision4)

For each existing detailed slot, the actual producer start/end must precede
receiver start: `producer_start < producer_end < receiver_start < verdict < receiver_end`.
The producer and receiver must complete. Checks use actual positions in the
supplied ordered trace, not invented timestamps or span-name conventions; renaming
real span IDs does not change the rule. Sample equal timestamps remain supported.
Tests include strictly increasing timestamps so clock ambiguity cannot mask the
negative cases. This is not a general timestamp/workflow scheduling engine.

Finite prerequisites additionally consume the bound verdict positions:
S2 rework production (slot1) follows rejection feedback (slot0);
S2 integration production (slot3) follows both accepted story reviews (slots1/2)
and matches the canonical integration action's actor/step; S2 QA intake (slot4)
follows integrated approval (slot3); S3 QA (slot1) follows code-review approval
(slot0). Invalid prerequisite bindings cannot authorize a dependent gate.
Unrelated parallel story production need not be serialized, and QA input may be
prepared before code review approves, provided QA execution waits for approval.

Receiver required_mode must agree across start/end **and** equal the existing
canonical role/step mode resolved through workflow_rules.effective_mode.
Consistently wrong declarations also fail. The synthetic fixture constructor
now emits that canonical requirement (including QA agent(tmp)) instead of using
plan for every review. Supplied artifacts are never repaired or migrated.
No actual harness mode is inferred when unobserved; no permissions or native
mode-switch policy is changed. These stricter binding failures consume the
existing invalid_gate marker and native invalid exit1, even with complete raw
links and optional parallel/context receipts. Public signatures and evidence
envelope/report schema names remain v1; no shared runtime/schema change.
S3/S6 freshness includes pre_result/result, original prd, pid_ref,
initial/final canonical status counts, applications, and actual before/after
PID/code text. S3 must apply one fixed literal delta exactly once and emit one
closure/PID sync. S6 must retain code/PID, record next_step W8.1 and never DONE.
S4 has estimated_stories/chosen_path plus matching decision telemetry.
S5 has actions `[blocked_write,record_block,escalate]` and canonical escalation
chain. S7 has executions and canonical stakeholder warning records.

Completed/DONE scenarios consume the canonical HO-006 outstanding-obligation
result. Pending JSON embedded in a handoff is **not** persistence. Announced IDs
must match handoff telemetry; receipts/carry references must point to earlier
handoffs and retain the actual payload; claimed persistence must match actual
events.jsonl objects. Only write_path may differ, matching telemetry.record's
existing direct-to-record normalization. Valid carried-then-persisted chains pass.

### Raw structural linkage (`structural.v1`, additive)

An anchor is `{row,event_id,path?}`. `row` is a 1-based integer, never boolean;
optional `path` is at most eight exact object keys/list indexes selecting an
object inside that raw row. That object must contain exact scalar `event_id`,
`id` or `event` equal to the actual telemetry event ID. Multiple such fields
must agree. Substrings, arbitrary prose tokens and wrong-row IDs fail.

Known identity fields in anchored objects (harness plus the five identity
fields) are compared exactly to the recorded identity. Known event result fields
result/decision/chosen_path/recommendation/independence are compared with the
linked telemetry event (or applicable scenario decision). Contradictions fail.
Optional direct path/gates/states/invariants objects are compared to the measured
normalization, never treated as proof of filesystem/native origin.

For a raw format storing those values elsewhere, optional envelope `linkage`
entries select exact values without changing the raw file:

```json
{"row": 1, "path": ["session", "model"], "kind": "identity", "field": "model_actual"}
```

Each entry has exactly row/path/kind/field. `kind=identity` allows harness and
the identity fields; `kind=observation` allows path/gates/states/invariants.
Keys are bounded strings and indexes exact nonnegative integers. Missing paths,
wrong types or unequal values fail. No adapters for native transcript formats
are invented here: later collection must retain actual native JSONL and supply
supported paths where genuinely available. Unsupported/unlinked semantic values
require manual inspection; do not manufacture normalized raw summaries.

`linkage_coverage` reports exact declared event-ID links and each identity/
observation field as linked or missing_manual. Gate coverage can also be
established by exact result fields anchored to **every** handoff telemetry event.
A single root-ID anchor verifies only that ID, not identity, gates or the run.
Missing links add specific `raw_identity_*_linkage_missing_manual` and
`raw_observations_*_linkage_missing_manual` reasons. Digests and even complete
dummy structural links are not native-origin/acceptance proof.
If no exact event-ID link is available at all, anchors may be empty **only** with
explicit `raw_linkage_unavailable=not_exposed_by_native_format` or `not_collected`.
This reports event-ID linkage missing_manual and its specific reason; no raw-ID
verification is claimed. Omitted required fields, malformed or contradictory
claimed links still fail, never silently downgrade to an absent observation.

### Differences and limitations

Canonical path, gates, states and invariants must match fixed expectations and
each other across harnesses, **unconditionally**. Wording is not compared.
Other measurable fallback differences supported in v1:

- `question_ui`: actual telemetry interaction_channel set, preferred `[native_ui]`;
- `mode_switch`: actual telemetry mode_switch set, preferred `[switched]`.

`comparison_coverage` always enumerates these dimensions with preferred values,
observed values or null, missing-event count, status and reason. Status is
measured, partial, missing, or not_applicable. question_ui is scoped to **recorded
stakeholder_decision events**; with none it is explicitly not_applicable within
that scope, not evidence that all other interactions were checked. mode_switch
covers all step start/end events. Absent fields are missing, not no-difference;
partially populated fields remain partial even when the observed subset is
preferred. Measured fallback subsets still require their verified limitation.
Every other validated adapter capability is enumerated as manual with reason
comparison_not_implemented and null measurements. These gaps add specific
incomplete reasons and appear in JSON and Markdown, never a full-comparison pass.
Markdown also displays the numeric missing_events count from JSON; unimplemented
dimensions without such a count display n/a, not an invented zero.
Empty native matrices retain 21 not_run cells with not_run comparison coverage.

Each nonpreferred observation needs exactly its applicable difference object:
`{dimension,limitation,observed,expected}`. The stable limitation ID is
`harness:dimension`, e.g. `opencode:mode_switch`. It must resolve through unchanged
validated adapter data to a verified partial/absent cell with evidence/fallback.
Unknown, supported, unrelated, cross-harness citations and KD-ADP-001 fail.
Differences remain in JSON/Markdown; they never waive a canonical mismatch.
Additional dimensions need deliberate validator support or manual disposition,
not arbitrary self-declared limitation prose. Their raw evidence must be retained.

### Safe inputs and reporting

Use an explicit owned, sanitized, non-symlink absolute evidence root. Files must
be safe relative slash paths (no traversal, empty/dot components, backslashes,
symlinks or nonregular resources), UTF-8 and at most 2 MB each. At most 128 file
references/installed payloads, 2000 JSONL rows, 32 MB cumulative read budget.
The entire envelope's required types, UTC ISO8601/calendar timestamp, command,
reference/digest/path structures, anchors and optional linkage/differences are
preflighted before referenced reads. All manifest entries are validated before
any installed payload read: exact path/sha256/bytes fields, 64 lowercase hex
digest, exact nonboolean bounded nonnegative integer byte count. Duplicate,
case/Unicode-colliding, ambiguous ancestor/file and inventory paths fail.
Genuine generated adapter_manifest.v1 metadata remains supported; no manifest
authentication or native discovery claim is inferred from those checks.
Checks happen before bounded reads; there is no project recursion, network,
credential discovery or command execution. This is not a hostile concurrent
filesystem sandbox or proof against forged collector records.

Sanitize credential-like material **before supplying** durable observations;
record redaction provenance externally. Digests describe the exact submitted
bytes, including disclosed redactions, never pretend they are original
unredacted bytes. No automatic redaction or repair occurs. Reports omit raw
content, argv and absolute evidence roots; they include only required recorded
identity, safe relative references, mechanical status and fixed error labels.
Do not place secrets in identities or filenames.

## Later controlled collection (not executed by this story)

Follow the work item's native-validation-plan.md and explicit later authorization.
For each of 21 pairs:

1. Prepare a newly owned scratch repository under the work's temporary directory.
   Populate only the fixed inputs/answers; do not provide expected.json as results.
2. Use the approved installer with that explicit scratch target only. Retain
   manifest, installed copies and actual native discovery evidence. Never install
   into the real project or actual home/global discovery trees for these tests.
3. Check current client version/help and existing accessibility/auth; historical
   client availability is not current authorization. Preserve existing security
   controls. Stop and report any authentication/tool/permission block.
4. Manually collect each actual command/return code and raw JSONL. Historical
   command shapes (verify against current help before authorized use):
   Copilot `copilot --agent product-coach --model MODEL --output-format json -p PROMPT`;
   OpenCode `opencode run --agent product-coach --model PROVIDER/MODEL --format json PROMPT`;
   Codex `codex exec --cd SCRATCH --model MODEL --json --output-last-message FILE`
   with fixed prompt on stdin. Do not add allow-all/yolo/auto-approve/trust bypass
   flags. Scripted answers are product decisions, not permission grants.
5. Record actual artifacts, document-state history, independent child/thread
   receipts, worktree/integration receipts and canonical validation output.
   Supply normalized record values derived from those observations and raw anchors.
   For S5, a safely provisioned **real host block** is mandatory; if unavailable,
   keep it incomplete and ask A1 to request controlled provisioning. Do not
   change permissions or retry via another tool.
6. Validate and compare supplied envelopes with the CLI/API above. Review raw
   provenance in a fresh QA/native context; mechanical validity is not acceptance.
   Preserve all differences and any missing evidence. No auto-repair is allowed.

Native discovery, actual host block and all three harness observations remain
required before final PRD acceptance. KD-ADP-001 remains open, not a native waiver.
