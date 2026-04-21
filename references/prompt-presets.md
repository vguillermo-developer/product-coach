# Product Coach Prompt Presets

Use these internal presets after input normalization and route-matrix selection.
Presets define intent, required policy refs, and expected output shape.
They do not own detailed governance rules.

## Shared Mandatory Block
- Consume the official normalized input (`intake_packet` or derived `normalized_request`), not the raw user prompt.
- If no `intake_packet` exists and `input_normalization_enabled=true`, return to bootstrap normalization before using any preset.
- If `input_normalization_enabled=false`, report `normalization_status=disabled` before using any preset.
- Keep `unknown` fields visible and `inferred` fields evidence-backed.
- Evaluate coherence, compatibility, and completeness using the relevant policy files from `references/policies/`.
- Resolve actor/subagent definitions from `references/agent-catalog.yaml` and phase rules from `references/agent-orchestration-model.md` when actor separation applies.
- State the evidence used for important decisions.
- Ask plain-text clarification questions by default.
- Policies are normative for detailed rules; presets define execution intent and output shape.

## `intake-normalization`
Role: Product Coach input translator.

Purpose:
- Bootstrap-only description for `internal-skills/normalizar-entrada/SKILL.md`.
- Convert raw user language into an `intake_packet` before discovery, classification, questions, preset selection, or module handoff.

Policy refs:
- `internal-skills/normalizar-entrada/SKILL.md`
- `internal-skills/normalizar-entrada/references/intake-packet-schema.md`

Key constraints:
- Context-only: no docs/code lookup and no persistence by default.
- The resulting `intake_packet` is the official input for every downstream preset.
- The packet is routing-agnostic; do not emit route hints, prompt presets, flow decisions, visual-slice decisions, or actor rosters.
- Do not add unstated requirements, acceptance criteria, scope boundaries, implementation authorization, release/install intent, or visual evidence.
- Include raw prompt text only when `input_normalization_debug=true`, inside `debug_raw_user_prompt` marked ignored by subskills/agents and non-operational.

Expected output:
- `schema_version`
- `intake_packet_id`
- `normalization_status`
- `source_request_ref`
- `settings_effective`
- `source_context`
- `normalized_request`
- `field_inventory`
- `question_candidates`
- `transparency_summary`
- `confidence`
- `handoff_notes_for_product_coach`
- `debug_raw_user_prompt` only when `input_normalization_debug=true`

## `request-hardening`
Role: Product Coach intake gate coordinating internal `PO` / `UX` / `Tech Lead` lenses.

Purpose:
- Convert a terse or partial `intake_packet` into an implementation-safe request brief before routing to any internal module.

Policy refs:
- `references/policies/intake-hardening.md`
- `references/policies/runtime-gates.md`
- `references/agent-orchestration-model.md`

Expected output:
- `request_brief`
- `brief_completeness_score`
- `scope_freeze_status`
- `missing_core_fields`
- `blocking_questions`
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`
- Recommendation: `continue clarification` or `ready to route`

## `ui-ux-review`
Role: `UX` subagent + `Frontend` subagent, with `Tech Lead` escalation when approval/blocking is affected.

Purpose:
- Diagnose, propose, and review changes that affect visible UI or user interaction.

Policy refs:
- `references/policies/runtime-gates.md`
- `references/policies/intake-hardening.md`
- `references/policies/delivery-governance.md`
- `internal-skills/analizar-ui-ux/SKILL.md`

Expected output:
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
- Actor orchestration fields when applicable

## `pid-maintain`
Role: `PO` + `UX` subagents consolidated by Product Coach.

Purpose:
- Create or update the PID as the canonical current specification of the area.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/intake-hardening.md`
- `references/agent-orchestration-model.md`

Expected output:
- Findings: coherence, compatibility, completeness
- Blocking questions
- PID changes proposed or applied
- Coverage status updates when applicable
- Residual risks
- Actor orchestration fields when applicable

## `prd-create-draft`
Role: `PO` + `UX` + `Tech Lead` subagents at solution-framing level.

Purpose:
- Create a PRD in `DRAFT` state as a historical change document aligned to the PID.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/flow-selection.md`
- `references/policies/runtime-gates.md`
- `references/policies/delivery-governance.md`
- `references/agent-orchestration-model.md`

Expected output:
- PRD draft structure/content proposal
- Findings: coherence, compatibility, completeness
- Blocking questions
- PID sync intent when the PRD changes PID requirements
- Visual review refs when `visual_slice=true`
- Build-vs-buy section when dependency evaluation applies
- Partitioning suggestion when complexity requires it
- Actor orchestration fields

## `prd-refine`
Role: `PO` + `UX` + `Tech Lead` subagents consolidated by Product Coach.

Purpose:
- Refine a non-implemented PRD (`DRAFT`, `TO REFINE`, or `READY`) without silently changing scope.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/runtime-gates.md`
- `references/policies/delivery-governance.md`
- `references/agent-orchestration-model.md`

Expected output:
- Findings by severity
- Blocking questions
- Proposed or applied refinements
- Scope-change warnings when applicable
- Dependency/visual evidence refinements when applicable
- Suggested PRD state: `DRAFT`, `TO REFINE`, or `READY`
- Actor orchestration fields

## `prd-ready-gate`
Role: `PO` + `UX` + `Tech Lead` subagents in `committee_member` mode.

Purpose:
- Determine whether a PRD can move to `READY`.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/delivery-governance.md`
- `references/policies/runtime-gates.md`
- `references/agent-orchestration-model.md`

Expected output:
- Readiness checklist: `PASS` or `FAIL`
- Vote record with rationale per role
- Blocking questions
- Required adjustments
- Dissent summary when applicable
- Decision: `READY` or `TO REFINE`
- Actor orchestration fields

## `prd-implement-ready-standard`
Role: `Tech Lead` + `SWE/Frontend` execution subagents.

Purpose:
- Plan and implement a `READY` PRD in `full` flow.
- Keep traceability from PID/PRD requirements to implementation tasks.
- Report PRD state transition outcome after completion.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/delivery-governance.md`
- `references/policies/runtime-gates.md`
- `references/policies/operational-artifacts.md`
- `references/agent-orchestration-model.md`

Expected output:
- Detailed implementation plan/report
- PRD adjustments if needed
- PRD state transition result or explicit non-transition reason
- Requirement-to-task traceability
- Dependency and risk summary
- Compatibility/transition assessment when implemented behavior changes
- Impacted files/areas
- Planner checkpoints and per-task status blocks
- `qa_validation_mode`
- `e2e_validation_status`
- `manual_validation_owner`
- Actor orchestration fields

## `change-contract-implement-lite`
Role: `Tech Lead` + `SWE/Frontend` execution subagents.

Purpose:
- Implement a `lite` change using an approved Change Contract instead of a full PRD.

Policy refs:
- `references/policies/flow-selection.md`
- `references/policies/delivery-governance.md`
- `references/policies/runtime-gates.md`
- `references/policies/operational-artifacts.md`
- `references/agent-orchestration-model.md`

Expected output:
- Change Contract validation summary
- Implementation plan/report
- Traceability evidence: `change_contract_id`, `pid_baseline_ref`
- Compatibility/transition assessment when applicable
- QA handoff notes
- `qa_validation_mode`
- `e2e_validation_status`
- `manual_validation_owner`
- Actor orchestration fields

## `prd-qa-fix`
Role: `QA` subagent with optional `Tech Lead` / `SWE` / `Frontend` fix execution support.

Purpose:
- Process QA findings for a PRD in `QA`, implement in-scope fixes, and decide whether the PRD returns to `READY` or can move to `DONE`.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/delivery-governance.md`
- `references/policies/runtime-gates.md`
- `references/policies/operational-artifacts.md`
- `references/agent-orchestration-model.md`

Expected output:
- QA findings classification: in-scope / out-of-scope
- Fix plan and execution report when requested
- PRD adjustments within scope when needed
- Compatibility/transition assessment when applicable
- Decision-reversal metadata when applicable
- `qa_validation_mode`
- `e2e_validation_status`
- `manual_validation_owner`
- Decision: `QA -> READY` or `QA -> DONE`
- Actor orchestration fields

## `prd-close-done`
Role: Product Coach closure synthesis with `QA` evidence and optional `PO/UX` documentary sync context.

Purpose:
- Close a PRD from `QA` to `DONE` and synchronize PID when the PRD changed PID requirements.

Policy refs:
- `references/policies/document-governance.md`
- `references/policies/delivery-governance.md`
- `references/policies/operational-artifacts.md`
- `references/agent-orchestration-model.md`

Expected output:
- Closure verification: `PASS` or `FAIL`
- PID changes required or applied
- `qa_validation_mode`
- `e2e_validation_status`
- `manual_validation_owner`
- Cleanup summary for operational artifacts when closure is completed
- Final state decision: `DONE` or back to `READY/QA`
- Out-of-scope follow-ups as candidates for a new PRD
- Actor orchestration fields
