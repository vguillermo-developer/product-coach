---
name: review-ui-ux
description: Diagnose, propose, and review changes to user-visible UI or interaction before and after implementation; never implements code.
kind: skill
status: migrated
used_by: [A3, A6]
loads: [skills/review-ui-ux/references/ui-review-playbook.md]
migrated_from:
  - internal-skills/analizar-ui-ux/SKILL.md
  - internal-skills/analizar-ui-ux/references/ui-review-playbook.md
  - references/prompt-presets.md#ui-ux-review
  - references/policies/runtime-gates.md#visual-slice
---

# Review UI/UX

## Purpose
Provide specialist UI/UX evidence for every visual slice (`core/invariants.md` "Visual slice").
`A3` owns the review; `A6` contributes an advisory frontend lens (visual implementation quality, states, responsive behavior, accessibility practicality).
UI/UX review is a skill invoked inside workflows, never a workflow of its own.

## Modes and where they run
- `diagnose` (default when intent is not explicit) and `propose`: `W2`, feeding the PID or PRD.
- `pre-implementation-review`: `W4` (and `W8.1`), before stories for the visual slice are implemented.
- `post-implementation-review`: `W6` (and `W8.5`), before validation of the visual slice is closed. In `W8.5`, the verdict is part of the `A7` validation report, and a blocking finding fails validation.

## Inputs
- Product context from the PID, the PRD, or the `W8` increment PRD; the `stakeholder_brief` visual fields.
- Current implemented behavior and the implementing story (post-review).
- Visual evidence when available: screenshot, mock, recording, design reference.

## Procedure
1. Detect or receive the visual slice; split mixed changes into visual and non-visual slices.
2. Collect product, code, and visual evidence; set `visual_evidence_status` (playbook "Visual evidence policy").
3. Build the `ui_brief` and classify the issue (playbook).
4. Run the heuristic review rubric (playbook); always evaluate every rubric item.
5. Separate `symptom`, `probable_cause`, `recommended_change`, and `confidence` for each finding.
6. When evidence is insufficient, escalate blocking questions to `A1` (request a screenshot or equivalent evidence).
7. Produce the diagnosis and, when applicable, solution options (playbook "Solution policy").
8. `pre-implementation-review`: produce `ui_acceptance_criteria` and `visual_implementation_notes`.
9. `post-implementation-review`: validate the implemented UI, request a screenshot if none was provided, and list `residual_manual_checks` when runtime validation stays manual.
10. Write `.productcoach/exchanges/<work-id>/ui-review-pack.md` and return `review_verdict` and `routing_decision` (playbook "Review verdicts" and "Routing policy"). Rejections carry `rejection_feedback` with `rejection_category=ux_gap`.

## Outputs
`ui_brief`, `visual_evidence_status`, `issue_classification`, `heuristic_findings`, `proposal_options`, `recommended_option`, `ui_acceptance_criteria`, `visual_implementation_notes`, `visual_risks`, `residual_manual_checks`, `review_verdict`, `routing_decision`, `ui_review_pack_ref`.

## Guardrails
- Never implement code changes (`plan` mode; writes only review artifacts).
- `UX` cannot be `n/a` for a visual slice.
- With missing visual evidence: warn explicitly, cap confidence, and never approve or close the visual slice without an explicit `user-risk-override` collected by `A1`. The override records lower diagnostic precision, higher rework risk, and higher visual misalignment risk.
- The `A6` lens is advisory. When `A3` and `A6` disagree on technical feasibility, escalate the findings and tradeoffs to `A4`, who keeps the final technical blocking prerogative.
- `post-implementation-review` is a visual-readiness gate, not an authorization for automated browser/E2E testing (`core/invariants.md`).
