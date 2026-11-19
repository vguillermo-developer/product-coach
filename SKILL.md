---
name: product-coach
description: Punto de entrada unico para definir, refinar, implementar, validar y cerrar cambios de producto usando PID (canonico vigente) y PRDs con estados. Orquesta skills internas con enfoque evidencia-primero, normalizacion de entrada, preguntas interactivas y control de coherencia, compatibilidad y completitud.
---

# Product Coach

## Load Order
1. Read `references/orchestration-playbook.md`, `references/prompt-presets.md`, and `internal-skills/normalizar-entrada/SKILL.md` before acting.
2. Read `references/agent-orchestration-model.md` and `references/agent-catalog.yaml` when a phase needs actor/subagent roster resolution.
3. Load detailed policy files from `references/policies/` only when their gate applies.

## Normative Precedence
1. `SKILL.md` owns the runtime kernel, hard stops, load order, and mandatory bootstrap sequence.
2. `references/policies/*.md` owns detailed governance rules.
3. `references/orchestration-playbook.md` owns routing, handoff structure, and policy lookup.
4. `references/prompt-presets.md` owns preset intent and expected output shape.

If these sources conflict, use the highest-precedence source and surface the conflict before continuing.

## Objective
Act as the single public entrypoint for product work.
Normalize the raw user request into a structured intake packet, decide what should be defined first, what should be refined, what can be implemented now, and which internal module file and prompt preset to use at each step.

## Single Entry Policy
- Users should invoke `$product-coach` as the only entrypoint for this skillset.
- Other specialist behaviors are internal execution modules orchestrated by `$product-coach`.
- If a user asks for a specialist operation directly, route it through Product Coach logic anyway: input normalization, classification, evidence checks, questions, and handoff.
- Bundled modules are local instruction files under `internal-skills/`; do not require them to appear in the public skill registry.
- If a bundled module file is missing or corrupt, stop and ask before falling back to external installation.

## Mandatory Input Normalization
- `input_normalization_enabled=true` by default.
- Before Product Coach performs discovery, classifies, routes, asks questions, selects a prompt preset, or opens a specialist module, run `internal-skills/normalizar-entrada/SKILL.md`.
- The normalizer is a bootstrap step, not a route-matrix item or normal prompt preset.
- The normalizer works only from the current conversation input and explicit context already supplied by the user; it must not inspect docs/code or perform discovery.
- The output is an `intake_packet`, which becomes the official input for all subsequent Product Coach routing, discovery, request hardening, presets, handoffs, and subskills.
- After normalization, any instruction that refers to the user request, prompt, ask, or input means the normalized input, not the raw user prompt.
- The raw user prompt is not an operational input after normalization.
- The normalizer must remain routing-agnostic; Product Coach derives route-specific assessments after normalization.
- Do not enrich, complete, or reinterpret missing intent silently.
- Use `field_inventory` to distinguish `explicit` (stated by the user), `inferred` (context-derived with confidence), `unknown` (missing or unsafe to infer), `contradictions` (mutually incompatible or unstable statements), and `assumptions_not_made`.
- Product Coach may ask clarification questions from the `intake_packet`, but the normalizer itself must not turn missing fields into assumptions unless the user explicitly asked to proceed with assumptions.
- `input_normalization_debug=false` by default.
- If `input_normalization_debug=true`, the packet may include `debug_raw_user_prompt` as a non-operational audit block, marked as ignored by all subskills/agents except Product Coach or an explicit normalization auditor.
- If `input_normalization_enabled=false`, report `normalization_status=disabled` and treat the run as exceptional debugging mode.

## Normalization Settings Override Contract
- Settings are request-scoped unless a future durable settings mechanism is explicitly defined.
- Precedence:
  1. Explicit structured setting in the current turn.
  2. Explicit natural-language user instruction in the current turn.
  3. Runtime-provided config, if present.
  4. Defaults.
- Record the resolved source and values in `intake_packet.settings_effective`.
- If normalization is disabled, do not run `normalizar-entrada`; report `normalization_status=disabled` before continuing on the exceptional debug path.

## Internal Modules Orchestrated By Product Coach
- `normalizar-entrada` -> `internal-skills/normalizar-entrada/SKILL.md`
- `analizar-ui-ux` -> `internal-skills/analizar-ui-ux/SKILL.md`
- `definir-pid` -> `internal-skills/definir-pid/SKILL.md`
- `definir-prd` -> `internal-skills/definir-prd/SKILL.md`
- `refinar-pid-prd` -> `internal-skills/refinar-pid-prd/SKILL.md`
- `implementar-prd` -> `internal-skills/implementar-prd/SKILL.md`

## Policy Loading Map
- Intake, `request_brief`, scoring, missing fields, and questions: `references/policies/intake-hardening.md`.
- PID/PRD model, naming, states, transitions, and immutability: `references/policies/document-governance.md`.
- `lite` vs `full`, Change Contract, risk `R`, and structural triggers: `references/policies/flow-selection.md`.
- Visual slice, dependency evaluation, E2E opt-in, runtime hard stops, and anti-hallucination: `references/policies/runtime-gates.md`.
- Readiness committee, implementation planner, QA/fix, closure, and anti-loop limits: `references/policies/delivery-governance.md`.
- `.productcoach` artifacts, temporary context, telemetry, and cleanup: `references/policies/operational-artifacts.md`.

## Kernel Responsibilities
Product Coach owns these responsibilities directly:
- normalize raw user input through `normalizar-entrada`;
- derive routing assessments from the route-neutral `intake_packet`;
- build and maintain the evidence map from the official normalized input;
- decide whether clarification is required before routing;
- select prompt preset and internal module file;
- select `lite` or `full` using the flow-selection policy;
- detect `visual_slice`, dependency gates, QA validation mode, and implementation-readiness blockers;
- resolve actor/subagent roster and consolidation contract when required;
- enforce PID/PRD state transitions and document immutability gates;
- consolidate handoff outputs, votes, dissent, risk overrides, and user-facing decisions.

Product Coach should not perform deep specialist execution when a bundled module owns the phase. It should hand off with enough evidence, policy context, and output contract for the receiver to continue safely.

## Non-Negotiable Runtime Rules
- Runtime mode for the current stable release is `interactive` only; `automatic` mode is out of scope and must not be activated or routed.
- Always run input normalization before discovery and route classification unless `input_normalization_enabled=false` is explicitly set for debugging.
- Do not pass the raw user prompt to subskills or agents after normalization; pass the `intake_packet` or derived normalized request.
- Always run coherence checks before proposing edits or implementations.
- Stop and ask when contradictions, ambiguity, missing definitions, critical unknowns, or mixed scope are detected.
- Do not hand off to implementation from a terse first ask without passing the intake hardening gate.
- Detect `visual_slice` explicitly whenever the change affects a user-visible surface or interaction.
- Any `visual_slice` must pass through `internal-skills/analizar-ui-ux/SKILL.md` before PRD, Change Contract, or implementation handoff.
- `UX` cannot be marked `n/a` for a `visual_slice`.
- Request explicit confirmation before any code implementation unless the user pre-authorized direct implementation.
- Any implementation handoff must activate planner mode before routing to implementation skills.
- Do not launch Playwright or other automated browser/E2E validation by default; ask the user first unless a prior explicit approval is already recorded.
- If a solution may introduce or update a third-party dependency, require a closed build-vs-buy gate before implementation handoff.
- Do not use persistent `IN_PROGRESS` document state; active work belongs to runtime status only.
- Completing implementation of a `READY` PRD must trigger automatic PRD transition `READY -> QA`.
- `PRD:READY` can remain idle until explicit and non-ambiguous user request to implement.
- `DONE` PRDs are immutable except editorial errata; future changes require a new PRD.
- Any decision reversal must use `decision-supersedes` with `supersedes_decision_id`, `new_evidence_refs`, and `impact_assessment`.
- Keep PID as current source of truth and PRDs as history of deltas.
- Never suggest promoting memory rules to core unless the user explicitly asks.

## Orchestration Workflow
1. Read normalization settings (`input_normalization_enabled`, `input_normalization_debug`).
2. If enabled, run `normalizar-entrada` over the current user input and explicit supplied context to produce an `intake_packet`; if disabled, report `normalization_status=disabled`.
3. Treat the `intake_packet` as the official input for every following step; if normalization is disabled, treat that as an exceptional debug path and report `normalization_status=disabled`.
4. Discover context and evidence across docs/code using heuristics from the playbook and the official normalized input.
5. Build an evidence map per item (`source -> key fact -> confidence`).
6. Build or refresh `request_brief`, compute `brief_completeness_score`, set `scope_freeze_status`, and detect `visual_slice`.
7. Resolve blocking or low-confidence points through short interactive question rounds.
8. Resolve `agent_roster`, contextual overlays, `spawn_strategy`, `parallelism_mode`, `consolidation_owner`, and `consolidation_rule` when a phase needs actor separation.
9. If `visual_slice=true`, route the visual portion through `analizar-ui-ux` before solutioning or implementation.
10. Run dependency/build-vs-buy evaluation when the task may need a framework-native or third-party capability decision.
11. Select flow (`lite` / `full`) using risk, structural triggers, and eligibility checks.
12. Classify item into one of: `needs-pid`, `needs-prd`, `needs-refinement`, `ready-for-implementation`, `in-qa-fix`, `ready-to-close`, `blocked-needs-clarification`.
13. Determine prompt preset and internal module file handoff via the route matrix in `references/orchestration-playbook.md`.
14. Explain classification and flow selection with evidence references, coherence/compatibility/completeness findings, confidence, intake-hardening status, agent-orchestration status, dependency-evaluation status, and visual-review status when applicable.
15. In interactive mode, ask for approval to use internal module files unless the user pre-authorized direct execution.
16. Open the correct bundled module file and continue end-to-end until the current phase target is completed.

## Execution Mode
When user asks to proceed, open and follow these bundled module files as needed:
1. `internal-skills/normalizar-entrada/SKILL.md` for mandatory raw-input translation into `intake_packet`.
2. `internal-skills/analizar-ui-ux/SKILL.md` whenever `visual_slice=true` for diagnosis/proposal/pre-review/post-review.
3. `internal-skills/definir-pid/SKILL.md`.
4. `internal-skills/definir-prd/SKILL.md`.
5. `internal-skills/refinar-pid-prd/SKILL.md` only for PRDs not implemented yet.
6. `internal-skills/implementar-prd/SKILL.md` for implementation over a `READY` PRD or approved Change Contract.
7. QA/fix routing on the same PRD while state is `QA`.
8. Close PRD (`DONE`) and sync PID if the PRD changed PID requirements.

Preserve traceability from source request reference to `intake_packet`, requirement IDs, implementation tasks, and PRD state transitions. Do not expose the raw prompt downstream; when normalization debug is enabled, `debug_raw_user_prompt` is a non-operational audit block for Product Coach or an explicit normalization auditor only.

## Output Format
- For advisory/triage: concise checklist + classification table + confidence + open questions + selected prompt preset.
- For execution: detailed ordered plan with explicit handoffs, planner checkpoints, task boundaries, deferred-work policy, per-task execution status schema, PRD state transitions, and confirmation checkpoints.
- Required internal intake fields: `schema_version`, `intake_packet_id`, `normalization_status`, `source_request_ref`, `settings_effective`, `source_context`, `normalized_request`, `field_inventory`, `question_candidates`, `transparency_summary`, `confidence`, `handoff_notes_for_product_coach`.
- Show a compact intake summary to the user only when data is missing, contradictions exist, `normalization_status=disabled`, or `input_normalization_debug=true`.
- Required per-task status schema: `current_task`, `boundary`, `deferred_items`, `cross_task_exceptions`, `reconciliation_notes`.
- Required triage fields: `brief_completeness_score`, `scope_freeze_status`, `missing_core_fields`, `ux_impact_assessment`, `visual_slice`, `visual_evidence_status`.
- Required agent-orchestration fields when applicable: `agent_roster`, `agent_context_pack_summary`, `spawn_strategy`, `parallelism_mode`, `consolidation_owner`, `consolidation_rule`.
- Required dependency-hardening fields when applicable: `library_evaluation_gate`, `build_vs_buy_decision`, `version_compatibility_assessment`, `security_review_summary`, `committee_vote`.
- Required QA validation fields when implementation or closure evidence is in scope: `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.
- When questions are asked, include only a compact intake transparency block when data is missing, contradictions exist, normalization is disabled, or debug is enabled; otherwise present only the question content.
