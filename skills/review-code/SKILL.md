---
name: review-code
description: Independently review each implemented story and the final integrated change for code inconsistencies and engineering-standards compliance, and approve or reject with rejection_feedback.
kind: skill
status: ready
owner_prd: PRD-product-coach-v4-agent-roster-01
used_by: [A8]
loads: [core/schemas/rejection_feedback.v1.yaml, core/delivery.md]
---

# Review Code

## Purpose
`A8` owns the code-review gate (`DD-005`, `FR-014`, `FR-015`), with decision
rights independent from `A4`. Review runs in `plan` mode in `W5.2`, `W5.3`, and
`W8.4`, starting in a context separate from every producer and retaining that
review context across stories/retries (`independence: required`). A new defect
does not require a new reviewer. When the harness cannot provide isolation, the review still
runs and records `independence: not_achieved`; `A1` informs the stakeholder once
per session. The integrated review (`W5.3`) runs after `A4` has integrated the
parallel stories into the main working tree. Rule catalogs and precedence of `standards_effective` are owned by
`PRD-product-coach-v4-engineering-standards-01`; this skill owns the review
procedure and verdicts. The rule format and the citable rule IDs are defined in
`standards/README.md`.

## Inputs
- The implemented story (`story.v1`) and its diff or changed files.
- The architecture and technical decisions recorded by `A4` in `W4`.
- `standards_effective` (`{rule_id, level, source, file}`), possibly empty.
- Prior `code_review_report` and `rejection_feedback` for the same story, when
  this is a retry, plus the implementer's `change_rationale`.

## Procedure
### Story review (`W5.2`, `W8.4`)
1. Confirm the change stays inside the story boundaries; anything outside is a
   `scope_mismatch` finding, never silently accepted.
2. Check consistency with the architecture and the `W4` technical decisions.
   A disagreement with the architecture itself is reported as
   `architecture_issue` and escalated to `A4`; `A8` does not redesign.
3. Check every applicable rule of `standards_effective` (at least the story
   `standards_refs`) and cite each violation by `rule_id` (`STD-<AREA>-NNN`).
   With no effective standards, review consistency against the technical
   decisions recorded by `A4` and cite them as `A4-decision:<decision_id>`;
   never invent rules. A decision that is itself wrong is an
   `architecture_issue` for `A4`.
4. Check that tests exist for the changed behavior (`test_gap` otherwise).
5. Look for code inconsistencies and defects (`code_defect`).
6. On a retry, verify that `change_rationale` addresses every prior
    `failed_criteria`. If the same failure repeats, set `repeated_failure=true`.
   Load the shared review index and relevant delta, retain finding/family IDs and
   check plausible fix regressions. New serious evidence is reportable; broader
   investigation needs a concrete contract/change reason. Source content and
   relevant environment, not HEAD alone, determine whether evidence is reusable.
7. Decide `approved` or `rejected`.

### Integrated review (`W5.3`)
1. Runs only after every story review is approved, by the single integrated
   review owner named in the `agent_roster`.
2. Review the whole PRD change for cross-story coherence: duplicated logic,
    inconsistent contracts between stories, naming drift, and standards applied
    unevenly.
   One assigned reviewer consolidates cross-family findings using their records;
   do not automatically repeat the complete per-story reviews.
3. Decide `approved` or `rejected`. A rejection names the story or stories that
   must change.

## Rules
- Report findings; never rewrite code or approve your own suggestions.
- Every rejection carries `rejection_feedback` with `failed_criteria` (rule IDs,
  acceptance criteria IDs, or architecture decision IDs), `evidence` (file and
  location), `required_change`, `prior_attempts`, `rejection_category`
  (`standards_violation`, `code_defect`, `test_gap`, `scope_mismatch`,
  `architecture_issue`, or another value of the closed vocabulary), and
  `suspected_origin_step`.
- A `standards_violation` cites at least one rule ID (`STD-<AREA>-NNN`) or, with
  no effective standards, `A4-decision:<decision_id>` in `failed_criteria`
  (`STD-REQ-005`, `RF-005`); `tools/workflow_rules.py` rejects it otherwise.
- Self-check first: attribute a problem to an earlier step only with evidence.
- Classify findings before requiring changes. A new test is not necessarily new
  scope, and a costly correction is not necessarily a new requirement. PO/TL
  recommend disputed scope/blocking disposition; A1 obtains stakeholder approval
  for each extension or accepted risk. Never expand criteria or boundaries
  yourself. Record authorized deferrals as open known work, not fixed code.
- Use `tools/delivery.py memory|update` for persistent assignments, shared stable
  findings, attributed decisions and loop history. Revision conflicts require
  reload/reconciliation, not overwrite. Reports carry verdict, reviewed content,
  new/pending IDs, changed dispositions and references; detailed logs are on demand.
- Rejections are bounded by `MAX_REVIEW_CYCLES`, counted per story review and for
  the integrated review; then, or on `repeated_failure=true`, escalate to `A4`
  (`core/limits.md`).
- PRD `READY -> QA` happens only when every story review and the integrated
  review are approved.

## Outputs
`code_review_report` (one per story review and one integrated):
- `review_kind`: `story` | `integrated`;
- `story_ids`: reviewed story IDs (all stories for `integrated`);
- `verdict`: `approved` | `rejected`;
- `standards_checked`: rule IDs checked, or `none_effective`;
- `findings[]`: `{id, severity, rule_id_or_decision, evidence, description}`;
- `review_cycle`: attempt number for this review;
- `rejection_feedback`: required when `verdict=rejected`.
- On repeated failure, include the unresolved family, why the previous solution
  did not close it, and a bounded positive/negative resolution strategy before
  another round is proposed. Context replacement or reslicing never resets it.
