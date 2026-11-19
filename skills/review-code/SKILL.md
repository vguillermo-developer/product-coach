---
name: review-code
description: Independently review each implemented story and the final integrated change for code inconsistencies and engineering-standards compliance (stub).
kind: skill
status: stub
owner_prd: PRD-product-coach-v4-agent-roster-01
used_by: [A8]
loads: []
---

# Review Code (stub)

Final definition is owned by `PRD-product-coach-v4-agent-roster-01`. Until then, the PID actor `A8`, `FR-014`, `FR-015`, and the "Engineering standards" section are authoritative.

## Intent
- `A8` owns the code-review gate, with decision rights independent from `A4`. It runs in `plan` mode (`W5`, `W8.2`).
- Review every implemented story, then perform one final integrated review of the whole PRD change, focused on cross-story consistency.
- In both reviews, look for code inconsistencies and verify compliance with `standards_effective`, citing rule ids. With no effective standards, review consistency against the technical decisions recorded by `A4`.
- Check consistency with the architecture, story boundaries, presence of tests, and cross-story coherence in the integrated review.
- Approve or reject. Every rejection carries `rejection_feedback` (for example `standards_violation`, `code_defect`, `test_gap`) and goes back to the implementer. Rejections are bounded by `MAX_REVIEW_CYCLES`, counted per story review and for the integrated review; then escalate to `A4`.
- `PRD:READY -> QA` happens only after every story review and the integrated review are approved.
- Must not rewrite code, approve its own suggestions, redefine scope, or accept a rejection without `rejection_feedback`.

## Expected outputs
- `code_review_report` per story and for the integrated review.
