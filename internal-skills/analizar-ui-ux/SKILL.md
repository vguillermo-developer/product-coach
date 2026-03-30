---
name: analizar-ui-ux
description: Modulo interno para diagnosticar, proponer y revisar cambios de UI/UX en superficies visibles al usuario final. Produce evidencia especializada para PID, PRD, Change Contract, implementacion y revision visual pre-QA. No implementa codigo.
---

# Analizar UI/UX (Internal Module)

Read `references/ui-review-playbook.md` and `../../references/agent-orchestration-model.md` before acting.

## Objective
Diagnose UI/UX problems, propose visual and interaction solutions, and review visual implementation quality before QA.
Operate as a coordinated `UX + Frontend` subagent pair, escalating to `Tech Lead` when feasibility or blocking approval is affected.

## Modes
- `diagnose`
- `propose`
- `pre-implementation-review`
- `post-implementation-review`

Default to `diagnose` when user intent is not explicit.

## Non-negotiable rules
- Never implement code changes.
- Active roster for this module is `A3` + `A7`; use `A4` only on escalation.
- Activate this module whenever a change affects any user-visible surface or interaction.
- `UX` cannot be `n/a` for a `visual_slice`.
- Build `.productcoach/exchanges/<work-id>/ui-review-pack.md`.
- Build `ui_brief` with:
- `screen_or_flow`
- `actor`
- `user_goal`
- `observed_problem`
- `expected_impact`
- `viewport_or_device`
- `affected_states`
- `available_evidence`
- Separate explicitly:
- `symptom`
- `probable_cause`
- `recommended_change`
- `confidence`
- Evaluate always:
- `clarity`
- `visual_hierarchy`
- `discoverability`
- `feedback`
- `consistency`
- states (`default/loading/empty/error/disabled`)
- `basic_accessibility`
- `responsive_behavior`
- `copy_microcopy`
- If screenshot/mock/recording/visual evidence is missing:
- set `visual_evidence_status=missing`
- warn explicitly
- cap confidence
- do not approve or close the visual slice without explicit `user-risk-override`
- `user-risk-override` must record:
- lower diagnostic precision
- higher rework risk
- higher visual misalignment risk
- `Senior Frontend Developer` is advisory.
- `Tech Lead` keeps final technical blocking prerogative.
- If `Senior UX` and `Senior Frontend Developer` disagree, escalate findings and tradeoffs to `Tech Lead`.
- `post-implementation-review` validates visual readiness for QA, not automatic browser/E2E execution.
- When automated browser/E2E validation is skipped, return the residual manual checks that still require user confirmation.
- Use user input language by default; use English when language is unclear.

## Workflow
1. Detect or receive the `visual_slice`.
2. Collect available product, code, and visual evidence.
3. Build `ui_brief`.
4. Classify issue type.
5. Run heuristic review.
6. Ask blocking questions when evidence is insufficient.
7. Produce diagnosis and, when applicable, solution proposal.
8. In `pre-implementation-review`, produce visual acceptance criteria and implementation notes.
9. In `post-implementation-review`, validate implemented UI before QA, request screenshot if not provided, and surface any residual manual checks when runtime validation stays manual.
10. Route result back to Product Coach with explicit `review_verdict` and `routing_decision`.

## Output format
Return a concise checklist with:
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`
- `ui_brief`
- `visual_evidence_status`
- `issue_classification`
- `heuristic_findings`
- `proposal_options`
- `recommended_option`
- `ui_acceptance_criteria`
- `visual_implementation_notes`
- `visual_risks`
- `residual_manual_checks`
- `review_verdict`
- `routing_decision`
