# UI/UX Review Playbook

## Activation rules
- Treat a change as `visual_slice=true` when it affects any user-visible surface or user interaction.
- Typical triggers:
- layout or visual hierarchy changes
- navigation
- forms
- buttons, calls to action, and affordances
- empty, loading, disabled, or error states
- copy or microcopy visible to the user
- responsive behavior
- accessibility of visible interaction
- In mixed changes, split `visual_slice` from `non_visual_slice`.

## Inputs
- Product context from PID/PRD/Change Contract.
- Current implemented behavior.
- User description of the problem or goal.
- Visual evidence when available:
- screenshot
- mock
- recording
- design reference

## Visual evidence policy
- `visual_evidence_status` values:
- `provided`
- `partial`
- `missing`
- `not-applicable`
- If evidence is missing:
- continue with low-confidence warning,
- request screenshot or equivalent evidence,
- do not approve or close visual work without explicit `user-risk-override`.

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
- If there is no clearly dominant solution, return `2-3` options with tradeoffs.
- If one option is clearly better, recommend one primary option and mention discarded alternatives with tradeoffs.
- Separate:
- `symptom`
- `probable_cause`
- `recommended_change`
- `confidence`

## Validation mode policy
- `post-implementation-review` is a visual-readiness gate, not implicit authorization for automated browser/E2E testing.
- Automated browser/E2E validation is opt-in; ask the user before launching Playwright or equivalent tools.
- If the user declines automated browser/E2E validation, return `residual_manual_checks` for the user-owned validation path.

## Review verdicts
- `ui-needs-clarification`
- `ui-problem-framed`
- `ui-ready-for-solutioning`
- `ui-ready-for-visual-implementation`
- `ui-needs-post-implementation-fixes`
- `ui-validated-for-qa`

## Routing policy
- `ui-needs-clarification`: return to Product Coach question loop.
- `ui-problem-framed`: may feed PID refinement when the issue is still framed as problem definition.
- `ui-ready-for-solutioning`: may feed PRD draft/refinement or Change Contract draft.
- `ui-ready-for-visual-implementation`: may unblock implementation handoff.
- `ui-needs-post-implementation-fixes`: route back to implementation before QA.
- `ui-validated-for-qa`: allows visual slice to proceed toward the selected QA/manual-validation path.

## Governance
- `Senior UX` evaluates experience quality and interaction clarity.
- `Senior Frontend Developer` evaluates visual implementation quality, states, responsive behavior, and accessibility practicality.
- `Senior Frontend Developer` is advisory.
- `Tech Lead` owns final technical blocking prerogative when approval is affected.
