# Product Coach Orchestration Playbook

This playbook owns bootstrap order, route selection, and handoff shape.
Detailed governance rules live in `references/policies/` and should be loaded only when their gate applies.

## Bootstrap Sequence
1. Read normalization settings:
   - `input_normalization_enabled=true` by default.
   - `input_normalization_debug=false` by default.
2. If normalization is enabled, run `internal-skills/normalizar-entrada/SKILL.md` before discovery, classification, questions, preset selection, route matrix lookup, or specialist handoff.
3. Treat the resulting `intake_packet` as the official input for all subsequent Product Coach steps.
4. If normalization is disabled, report `normalization_status=disabled` and treat the run as exceptional debug mode.

Normalization is a bootstrap step. It is not a route-matrix item and not an ordinary prompt preset.
The normalizer is context-only: no docs/code lookup, repository discovery, external search, or persistence by default.
The raw user prompt is not operational input after normalization. If debug is enabled, `debug_raw_user_prompt` is a non-operational audit block for Product Coach or an explicit normalization auditor only.
The `intake_packet` is routing-agnostic; Product Coach derives route-specific assessments after bootstrap.

## Policy Lookup
- Intake, `request_brief`, scoring, missing fields, question loop, and transparency: `references/policies/intake-hardening.md`.
- PID/PRD model, naming, states, transitions, cohesion, and immutability: `references/policies/document-governance.md`.
- `lite` / `full`, Change Contract, risk `R`, and structural triggers: `references/policies/flow-selection.md`.
- Interactive mode, visual slice, dependency/build-vs-buy, E2E opt-in, and anti-hallucination gates: `references/policies/runtime-gates.md`.
- Readiness committee, implementation planner, QA/fix, closure, and anti-loop limits: `references/policies/delivery-governance.md`.
- `.productcoach` artifacts, temporary context, telemetry, and cleanup: `references/policies/operational-artifacts.md`.

If this playbook conflicts with a policy file, the policy file wins unless `SKILL.md` defines a stricter runtime hard stop.

## Single Entrypoint
- `$product-coach` is the only public entrypoint for this product skillset.
- Specialist behavior is implemented through local internal modules selected by routing logic.
- Route direct specialist requests through Product Coach normalization, classification, evidence checks, and handoff.
- Internal modules are resolved by local file path under `internal-skills/`, not by public skill registry lookup.

## Classification Inputs
Use only the official normalized input after bootstrap:
- `schema_version`
- `intake_packet_id`
- `source_request_ref`
- `normalization_status`
- `settings_effective`
- `source_context`
- `normalized_request`
- `field_inventory`
- `question_candidates`
- `transparency_summary`
- `confidence`
- `handoff_notes_for_product_coach`

Build an evidence map from the normalized request plus discovered docs/code/context.
Do not rediscover intent from the raw prompt.

## Routing Assessment
After bootstrap, Product Coach may derive routing-specific fields outside the `intake_packet`, such as `visual_slice`, `ux_impact_assessment`, `flow_decision`, `prompt_preset`, `agent_roster`, and readiness labels.
These derived fields belong to routing/classification output, not to normalization output.

## Actor Resolution
Treat `references/agent-catalog.yaml` and `references/agent-orchestration-model.md` as the actor registry and phase roster sources.

Required runtime outputs before multi-actor handoff:
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`

Use contextual overlays instead of inventing new canonical actors when the role fits an existing actor profile.
If the host lacks true subagents, preserve equivalent outputs through sequential execution with distinct context packs.

## Route Matrix
Use this matrix only after `intake_packet` exists or normalization is explicitly disabled for debugging.

- `incomplete/terse request` + missing core fields -> `request-hardening` -> no specialist handoff (stay in Product Coach question loop) -> `A1` coordinating logical lenses `A2+A3+A4`
- `visible ui or interaction issue` + any state -> `ui-ux-review` -> `internal-skills/analizar-ui-ux/SKILL.md` -> `A3+A7` (`A4` on escalation)
- `ui-problem-framed` + PID missing/exists -> `pid-maintain` -> `internal-skills/definir-pid/SKILL.md` -> `A2+A3`
- `ui-ready-for-solutioning` + no PRD yet -> `prd-create-draft` -> `internal-skills/definir-prd/SKILL.md` -> `A2+A3+A4`
- `ui-ready-for-solutioning` + `DRAFT/TO REFINE/READY` -> `prd-refine` -> `internal-skills/refinar-pid-prd/SKILL.md` or `internal-skills/definir-prd/SKILL.md` -> `A2+A3+A4`
- `ui-ready-for-visual-implementation` + implementation requested -> `prd-implement-ready-standard` or `change-contract-implement-lite` -> `internal-skills/implementar-prd/SKILL.md` -> `A4` then `A5/A7`
- `implemented visual slice pending QA` + any implementation flow -> `ui-ux-review` (`post-implementation-review`) -> `internal-skills/analizar-ui-ux/SKILL.md` -> `A3+A7` (`A4` on escalation)
- `create/update canonical requirements` + PID missing/exists -> `pid-maintain` -> `internal-skills/definir-pid/SKILL.md` -> `A2+A3`
- `create change doc` + no PRD yet -> `prd-create-draft` -> `internal-skills/definir-prd/SKILL.md` -> `A2+A3+A4`
- `improve PRD quality` + `DRAFT/TO REFINE/READY` -> `prd-refine` -> `internal-skills/refinar-pid-prd/SKILL.md` or `internal-skills/definir-prd/SKILL.md` if scope changes -> `A2+A3+A4`
- `prepare PRD readiness` + `DRAFT/TO REFINE` -> `prd-ready-gate` -> `internal-skills/definir-prd/SKILL.md` -> `A2+A3+A4` in `committee_member`
- `implement PRD` + `READY` + `flow=full` -> `prd-implement-ready-standard` -> `internal-skills/implementar-prd/SKILL.md` -> `A4` + `A5/A7`
- `implement change` + `flow=lite` + approved Change Contract -> `change-contract-implement-lite` -> `internal-skills/implementar-prd/SKILL.md` -> `A4` + `A5/A7`
- `QA/fix` + `QA` + in-scope -> `prd-qa-fix` -> `internal-skills/implementar-prd/SKILL.md` -> `A6` (+ `A4/A5/A7` if needed)
- `close` + `QA` + validated -> `prd-close-done` -> `internal-skills/definir-prd/SKILL.md` plus optional `internal-skills/definir-pid/SKILL.md` only when PID sync applies -> core `A1+A6`, optional documentary sync `A2+A3`

## Classification Output Contract
For every classified item, produce:
- `schema_version`
- `intake_packet_id`
- `source_request_ref`
- `normalization_status`
- `official_input_ref`: normally `intake_packet`; `normalization_disabled_exception` only when `normalization_status=disabled`
- `settings_effective`
- `source_context`
- `normalized_request`
- `field_inventory`
- `transparency_summary`
- `handoff_notes_for_product_coach`
- `confidence`
- `evidence`
- `classification_confidence`
- `blocking_questions`
- `brief_completeness_score`
- `scope_freeze_status`
- `missing_core_fields`
- `routing_assessment`
- `ux_impact_assessment`
- `visual_slice`
- `visual_evidence_status`
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`
- `library_evaluation_gate`
- `build_vs_buy_decision` when applicable
- `flow_decision`
- `prd_state` when applicable
- `qa_validation_mode`
- `e2e_validation_status`
- `manual_validation_owner`

Use the policy files for thresholds, critical unknowns, gate-specific rules, and anti-loop limits.

## Handoff Contract
Before handing off to an internal specialist module file, provide:
- `intake_packet_id`, `source_request_ref`, `normalization_status`, and compact `normalized_request`.
- Selected prompt preset and route-matrix rationale.
- Loaded policy refs and gate outcomes relevant to the handoff.
- Flow selection (`lite` or `full`) and decision evidence.
- `request_brief` summary with `brief_completeness_score`, `scope_freeze_status`, and missing fields when applicable.
- `agent_roster`, `agent_context_pack_summary`, `spawn_strategy`, `parallelism_mode`, `consolidation_owner`, and `consolidation_rule`.
- `temporary_context_refs` and `cleanup_condition` when the receiver needs preserved intermediate context.
- `visual_slice` status and visual-review outputs when applicable.
- `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` when QA validation has been planned or constrained.
- Planner requirement and task-boundary expectations for implementation handoff.
- PRD or Change Contract state transition expectations.
- Build-vs-buy block when applicable.
- Decision-reversal metadata when applicable.
- Goal, expected output, canonical sources, open questions, and coherence risks.

Rules:
- The receiver must accept or reject `temporary_context_refs` explicitly when they are present.
- Temporary context is a transport aid, not the final decision record.
- Do not execute Playwright or equivalent browser/E2E automation unless `e2e_validation_status=approved`.
- If question rounds were used, include a compact intake transparency block only when data is missing, contradictions exist, normalization is disabled, or normalization debug is enabled; otherwise include only question content.
