# UI/UX Review Playbook

Reference for `skills/review-ui-ux`.

## Activation rules
- Treat a change as a visual slice (`visual_slice=true`) when it affects any user-visible surface or user interaction.
- Typical triggers:
  - layout or visual hierarchy changes;
  - navigation;
  - forms;
  - buttons, calls to action, and affordances;
  - empty, loading, disabled, or error states;
  - copy or microcopy visible to the user;
  - responsive behavior;
  - accessibility of visible interaction.
- In mixed changes, split the visual slice from the non-visual slice.

## Inputs
- Product context from the PID, the PRD, or the `W8` increment PRD.
- Current implemented behavior.
- The stakeholder's description of the problem or goal (through the `stakeholder_brief`).
- Visual evidence when available: screenshot, mock, recording, design reference.

## Visual evidence policy
- `visual_evidence_status` values: `provided`, `partial`, `missing`, `not-applicable`.
- If evidence is missing:
  - continue with a low-confidence warning;
  - request a screenshot or equivalent evidence (through `A1`);
  - do not approve or close visual work without an explicit `user-risk-override`.

## Required `ui_brief`
- `screen_or_flow`
- `actor`
- `user_goal`
- `observed_problem`
- `expected_impact`
- `viewport_or_device`
- `affected_states`
- `available_evidence`

## Issue classification
- `usability`
- `visual-hierarchy`
- `interaction`
- `states`
- `responsive`
- `accessibility`
- `copy`
- `implementation-visual`
- `mixed`

## Heuristic review rubric
- `clarity`: is the intended action or information obvious?
- `visual_hierarchy`: is attention drawn to the right element at the right time?
- `discoverability`: can the user find the next action without guessing?
- `feedback`: does the interface acknowledge user actions and system state?
- `consistency`: is the pattern aligned with nearby or known product patterns?
- `states`: are `default/loading/empty/error/disabled` represented coherently?
- `basic_accessibility`: contrast, focus visibility, keyboard path, labeling, target size.
- `responsive_behavior`: does the interaction hold across relevant viewports?
- `copy_microcopy`: is the wording precise, unambiguous, and action-supportive?

## Solution policy
- If there is no clearly dominant solution, return 2-3 options with tradeoffs.
- If one option is clearly better, recommend one primary option and mention the discarded alternatives with their tradeoffs.
- Separate `symptom`, `probable_cause`, `recommended_change`, and `confidence`.

## Validation mode policy
- `post-implementation-review` is a visual-readiness gate, not an implicit authorization for automated browser/E2E testing.
- Automated browser/E2E validation is opt-in; the stakeholder is asked (through `A1`) before launching Playwright or equivalent tools.
- If the stakeholder declines automated browser/E2E validation, return `residual_manual_checks` for the stakeholder-owned validation path.

## Review verdicts
- `ui-needs-clarification`
- `ui-problem-framed`
- `ui-ready-for-solutioning`
- `ui-ready-for-visual-implementation`
- `ui-needs-post-implementation-fixes`
- `ui-validated-for-qa`

## Routing policy
- `ui-needs-clarification`: escalate questions to `A1` (`W1` question loop).
- `ui-problem-framed`: may feed PID work (`skills/maintain-pid`) while the issue is still framed as a problem definition.
- `ui-ready-for-solutioning`: may feed PRD drafting or refinement in `W2` (`skills/write-prd`, `skills/refine-prd`).
- `ui-ready-for-visual-implementation`: unblocks the visual stories of the plan (`W4 -> W5`).
- `ui-needs-post-implementation-fixes`: back to the implementing story in `W5` with `rejection_feedback`.
- `ui-validated-for-qa`: the visual slice proceeds on the agreed validation path in `W6`.

## Governance
- `A3` (UX) evaluates experience quality and interaction clarity.
- `A7` (Frontend) evaluates visual implementation quality, states, responsive behavior, and accessibility practicality. This lens is advisory.
- `A4` (Tech Lead) owns the final technical blocking prerogative when approval is affected.
