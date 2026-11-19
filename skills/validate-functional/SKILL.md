---
name: validate-functional
description: Validate as PO that the implemented change delivers the functional outcomes and acceptance criteria of the PRD (W6.3) or the change brief (W8.3), and pass or reject to W5 with rejection_feedback.
kind: skill
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
used_by: [A2]
loads: [core/schemas/rejection_feedback.v1.yaml, core/limits.md]
---

# Validate Functional

## Purpose
`A2` checks, in `plan` mode, that the delivered behavior meets the user and
business outcomes and the functional acceptance criteria (`P-02`, `FR-016`).
It runs in `W6.3` against the PRD and in `W8.3` against the `change_brief`.
Technical validation (`A6`, `skills/validate-technical`) is separate; both must
pass before the validation report goes to `W7` (`WF-011`).

## Inputs
- PRD in `QA` (functional requirements and acceptance criteria), or the accepted
  `change_brief` (`core/schemas/change_brief.v1.yaml`) in `W8`.
- Evidence of the implemented behavior: `A6` technical validation results,
  demos, screenshots or recordings, command output, or a walkthrough provided by
  the development team.
- `A3` post-implementation review verdict for visual slices.
- On a retry: the previous functional verdict and the `change_rationale`.

## Procedure
1. List every functional acceptance criterion and the user/business outcome it
   protects.
2. For each criterion, record `pass` or `fail` with the evidence reference. A
   criterion without evidence is `fail` with category `evidence_missing`; ask for
   the evidence through `A1` instead of assuming it.
3. Check the outcome, not only the letter of the criteria: the change must do what
   the PRD (or `change_brief`) intends for its actors, without contradicting the
   PID.
4. Classify every failure:
   - In-scope deviation: reject to `W5` with `rejection_feedback`
     (`failed_criteria` = criterion ids, `evidence`, `required_change`,
     `prior_attempts`, `rejection_category`, `detected_in_step`,
     `suspected_origin_step`, `self_check_result`). Typical categories:
     `code_defect`, `regression`, `scope_mismatch`.
   - Missing or wrong definition: `requirement_gap` or
     `acceptance_criteria_gap` with origin `W2`, only with evidence pointing to
     the PRD text and after the self-check.
   - New scope or changed intent: not a fix. Report it to `A1`, who proposes a
     new PRD through `W1`.
5. On a retry, confirm that the `change_rationale` addresses every previous
   `failed_criteria`. The orchestrator detects `repeated_failure`; loops are
   bounded by `MAX_QA_FIX_CYCLES`.
6. Merge the verdict into the validation report consolidated by `A6` (`W6.4`).

## Outputs
- `functional_validation`: per criterion `{criterion_id, result: pass|fail, evidence_ref, notes}`.
- `functional_verdict`: `pass`, or `rejected` with `rejection_feedback` to `W5`.
- New-scope findings for `A1`, kept out of the fix loop.

## Guardrails
- `plan` mode: no code, PRD, or PID edits during validation.
- Never set `DONE`; `QA -> DONE` requires stakeholder acceptance in `W7`.
- Questions go to `A1`; never to the stakeholder directly.
- Record step telemetry with `skills/record-telemetry`.
