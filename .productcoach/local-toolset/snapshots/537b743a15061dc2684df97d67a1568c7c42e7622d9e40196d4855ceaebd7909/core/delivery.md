---
id: core-delivery
kind: core
title: Joint slicing, scope dispositions and review continuity
canonical_for: [joint-slicing, bounded-amendments, review-memory, verification-reuse]
status: ready
owner_prd: PRD-product-coach-v4-story-planning-review-efficiency-01
---

# Delivery contracts

Load the applicable section for the current step, not a new process packet.
These rules supplement the existing modes, handoffs, limits and gates; they do
not grant permission, replace the PRD or introduce another workflow.

## Joint slicing
- Tech Lead (`A4`) leads technical decomposition and persists the plan; Product
  Owner (`A2`) owns product-oriented acceptance criteria. Co-define the slice,
  observable product contribution, scope and criteria iteratively. Do not close
  a layer-only technical plan and make the PO fit acceptance onto it afterwards.
- Prefer vertical capability/scenario slices. Database/API/UI are usually tasks
  inside the slice, not separate stories repeating an undelivered end-to-end
  criterion. A story can depend on another and need not be separately deployed.
- Each story has its own demonstrable outcome over declared dependencies.
  Multiple criteria can cover one requirement; justified multiple requirement
  refs are allowed. Shared quality obligations are references, not copied
  product outcomes. A necessary foundation names its enabling value and its own
  verifiable result; it cannot claim a future feature is already delivered.
- Newly adopted plans use `story.v1` with `planning_version: 2`. Capture product
  value, included/excluded behavior, technical contracts, steps and escalation
  conditions. A2 owns acceptance; A4 resolves essential technical choices.
  Criteria include case, expected result, PRD requirement refs and verification.
  `planning_agreement` records PO/TL references tied to `story_content_ref`.
  This records attribution, not cryptographic proof of human approval.
- Use `tools/delivery.py plan --input plan.json`; it requires joint planning by
  default. `--legacy` reads historical plans without inventing or migrating
  agreement. The plan may provide `requirement_ids` and `standards_effective`.
  Hashes detect changed content, not whether a slice actually offers value:
  PO/TL must judge that before handoff.
- The implementer follows the resolved design, adapts local conventions and
  escalates a missing product/interface/architecture decision. Many unrelated
  criteria or artificial layer criteria are reslicing signals, not numeric caps.

## Scope and durable pending work
- A8 reports evidence, impact and the obligation. A2 assesses requirement scope;
  A4 assesses technical boundaries and blocking. A1 obtains the stakeholder's
  decision on each proposed extension or risk acceptance. Ordinary in-scope
  corrections do not require a new stakeholder question.
- A new test, high cost or severity alone is not a new requirement. An existing
  obligation crossing story boundaries needs a technical replan, not invented
  product scope. Never edit outside assigned boundaries before replan.
- A new nonblocking requirement may be deferred only by explicit disposition.
  The original story must meet its obligations, or carry a specific accepted
  exception compatible with invariants. Never label an unresolved defect fixed.
- A bounded blocking standard-PRD amendment preserves its goal, has a complete
  impact map, resolved essential design, finite solution and preserved
  invariants. Otherwise use normal refinement. PO/TL validate and the stakeholder
  authorizes the exact delta; changed content invalidates that authorization.
- Keep the original story blocked; assign a distinct unblocking story in the
  same PRD with its origin finding and original loop key. In W5 the approved
  delta can retain READY; from W6 use QA -> READY and revalidate affected work.
  Preserve unaffected approvals, invalidate affected ones and update PID changes
  without editing the READY PID. Verified dependency completion unblocks, but
  does not automatically approve, the original story.
- This exception never amends a DONE PRD, bypasses gates/limits or changes W8:
  an Increment scope change still returns to W8.1/DRAFT as required.
- Record a disposition as `scope_change.v1` in the existing PRD/decision
  records. `delivery.py scope-ref` identifies its exact content; `scope` computes
  a route, never edits documents or executes it. References represent recorded
  judgements; the tool cannot authenticate a stakeholder or replace PO/TL.
- `ReviewStore` keeps deferred proposals once under durable decision-logs.
  A deferred `scope_change.v1` entry is self-contained: origin finding ID, type,
  impact, nonblocking reason and evidence refs are mandatory inline, along with
  the proposal and exact stakeholder disposition. The origin ID alone does not
  replace this information; no separate duplicate finding record is required.
  Its `summary` derives one completion-report view, including zero pending;
  group related proposals, distinguish known defects/debt/new requirements and
  keep origin and authorization refs. Do not auto-create or implement increments.
  Update the same record for later QA findings. Persist unresolved decisions and
  proposals in the PRD or durable decision records before deleting tmp/exchanges.

## Review continuity
- Start A8 in a context separate from every producer of the reviewed code.
  Reuse that review context across stories/corrections; a new defect does not
  justify another context. Parallel independent families may have persistent
  owners; one of those reviewers consolidates integration, without another
  coordinator or a second complete story audit.
- Share one logical review index per PRD: assignments, stable finding identities,
  defect families, obligation/evidence refs, disposition decisions and loop
  history. Load the index and relevant delta, not full producer conversations.
  Related findings link to a family; a transversal finding has one owner.
- The default durable path is
  `.productcoach/decision-logs/<work-id>/review-memory.json`.
  `delivery.py memory` returns a compact view (`--since REV` for finding deltas).
  `--family NAME` restricts finding details while retaining the common index.
  `update` requires an expected revision, uses a separate lock and atomic
  replacement, and refuses stale updates or conflicting decisions. Reload and
  reconcile conflicts before approving affected work; do not overwrite them.
  `summary` also exposes unresolved review findings and durable cleanup refs;
  zero deferred proposals must not hide an open review finding.
- Reassignment needs a reason and preserves findings, producer identities and
  history. All current producers must remain excluded; if isolation cannot be
  achieved use the explicit `not_achieved` fallback and inform once per session.
  QA Engineer (`A7`) retains its existing fresh independent context requirement.
- A resolved finding needs new evidence to reopen. A retry checks the fix delta,
  pending findings and plausible regressions. A serious new defect is reportable;
  broader exploration needs a concrete reason related to the change/contract.
- Repeated failure still escalates immediately. Explain the unresolved family,
  why the prior fix failed, and a finite positive/negative strategy before asking
  for another round. Preserve the original loop through renaming/reslicing or
  context replacement; genuinely different unblocking work has a linked own loop.
  Authorized continuation after escalation retains its decision reference in
  that loop; the compact recovery view includes the last handoff and history ref.

## Verification and low-overhead records
- Local fixes: focused tests and relevant regressions; shared-contract changes:
  add affected consumers/integration; before QA: applicable global checks.
  `delivery.py checks` selects declared check IDs and removes exact duplicates;
  it does not infer suite coverage or execute commands. Unknown impact goes to TL.
- `fingerprint` hashes explicit relative files plus the requirement reference,
  check identity (`check_id`) and declared relevant environment, not HEAD or a
  project-wide scan. Check identity must change when its command/config changes.
  Evidence is reusable only if complete, passed, referenced and bound to the current
  content. Unknown validity means pending. A complete run is not repeated just
  for a status request, interruption or context replacement.
- Tools do not automatically know all relevant files/environment; TL declares
  them. A metadata match does not prove the recorded test was honestly run.
- Handoffs carry references and delta. Review outputs need reviewed content,
  verdict, new/pending IDs, changed dispositions and evidence refs, not repeated
  logs, rule catalogs or decision history. Retain valid rejection feedback,
  prior attempts, self-check and required changes; helpers assemble existing data.
- `delivery.py handoff` validates caller-supplied receiver disposition; `progress`
  derives names/time without dropping pending work. `telemetry.py record
  --context actor-context.json --event ...` reuses actor-owned metadata. Keep
  mandatory events and pending-event loss checks; never invent usage.
- No token, time, message, probe or tool-call research budget is introduced.
  This policy activates only on explicit adoption; do not rewrite historical
  records, closed PRDs or a project's pinned operating snapshot.

## Helper requests
Run helpers from the project root, or pass `--root`. JSON requests use
`--input file.json` (stdin by default); responses are JSON. No request is an
authorization to edit code or canonical documents.

```sh
python3 /path/to/product-coach/tools/delivery.py memory --work-id PRD-example-01
python3 /path/to/product-coach/tools/delivery.py update --work-id PRD-example-01 --input assignment.json
```

An initial `assignment.json` records real harness identities, not invented ones:
```json
{
  "expected_revision": 0, "operation": "assign",
  "family": "exports", "reviewer_id": "A8-export",
  "context_id": "actual-review-context",
  "producer_context_ids": ["actual-producer-context"]
}
```

Subsequent updates supply the returned revision. Supported operations are
`assign`, `finding` (with `reviewer_id` and a `finding` object), `decision`
(attributed `decision`), `defer` (`change` conforming to `scope_change.v1`) and
`handoff` (`loop_key`, canonical `handoff`, optional authorized `override_ref`).
Finding fields are `id`, `story_id`, `family`, `owner`, `defect_family`, `impact`,
`obligation_refs`, `evidence_refs` and `status`. Resolution needs `resolution_ref`;
deferral needs the matching authorized disposition. Payload examples and
positive/negative outcomes are executable in `tests/delivery/test_delivery.py`.
