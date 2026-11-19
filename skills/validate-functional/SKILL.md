---
name: validate-functional
description: Validate as PO that the implemented change delivers the PRD or change-brief functional outcomes and acceptance criteria (stub).
kind: skill
status: stub
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
used_by: [A2]
loads: []
---

# Validate Functional (stub)

Final definition is owned by `PRD-product-coach-v4-workflows-handoffs-01`. Until then, the PID sections "Workflows" (`W6`), "Small change workflow" (`W8.3`), and `FR-016` are authoritative.

## Intent
- `A2` performs functional validation in `W6` (and `W8.3` against the `change_brief`), in `plan` mode.
- Check that the implemented behavior meets the user and business outcomes and the functional acceptance criteria of the PRD (`P-02`).
- Both technical (`A6`, `skills/validate-technical`) and functional validation must pass before the validation report goes to `W7`.
- On failure, reject to `W5` with `rejection_feedback` (failed criteria, evidence, required change), bounded by `MAX_QA_FIX_CYCLES`.
- New scope or changed intent found during validation is not a fix: propose a new PRD through `A1`.

## Expected outputs
- Functional validation result per acceptance criterion, with evidence, merged into the validation report.
