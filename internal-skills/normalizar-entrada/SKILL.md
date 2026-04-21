---
name: normalizar-entrada
description: Modulo interno para convertir el prompt bruto del usuario en un intake_packet estructurado para Product Coach sin reescribir intencion, inventar requisitos ni completar huecos silenciosamente.
---

# Normalizar Entrada (Internal Module)

Read `references/intake-packet-schema.md` before acting.

## Objective
Convert the user's raw request into a standard `intake_packet` for Product Coach.
This module is a translator and supplied-context extractor, not a creative prompt improver.

## Scope
- Runs before Product Coach classification, routing, prompt-preset selection, or specialist handoff.
- Runs before repository discovery, doc lookup, code inspection, or evidence gathering for the task.
- Produces a structured packet that makes explicit what is stated, inferred, unknown, contradictory, and worth asking next.
- Preserves the user's intent through normalized fields; the raw prompt is never official downstream input.
- Is routing-agnostic: does not emit route hints, prompt presets, agent rosters, flow decisions, visual-slice decisions, PRD-state decisions, or implementation-readiness decisions.
- Does not persist `intake_packet`; storage is context-only unless Product Coach explicitly records a durable artifact elsewhere.

## Settings
- `input_normalization_enabled=true` by default. When false, Product Coach must report `normalization_status=disabled`; this module does not run.
- `input_normalization_debug=false` by default.
- Settings source precedence: current-turn explicit structured setting, current-turn explicit user instruction, runtime config, defaults.
- Settings are request-scoped unless Product Coach later defines durable settings.
- When `input_normalization_debug=true`, include `debug_raw_user_prompt` in the packet as a non-operational audit block.
- `debug_raw_user_prompt` must be marked `ignore_for_subskills_and_agents=true` and `operational_use=prohibited`.
- Only Product Coach or an explicit normalization auditor may use `debug_raw_user_prompt` to compare raw and normalized input fidelity.

## Non-Negotiable Rules
- Do not mutate the user's intent.
- Do not inspect files, docs, code, git history, PRDs, PID, or external sources.
- Do not add product requirements, acceptance criteria, constraints, actors, or scope boundaries that the user did not state or that cannot be safely inferred from explicit context already supplied with the current turn.
- Mark every non-explicit field as either `inferred` with confidence and evidence, or `unknown`.
- When in doubt between `inferred` and `unknown`, choose `unknown`.
- If a statement conflicts with another user statement or supplied context, place it under `field_inventory.contradictions`.
- Keep only `source_request_ref` in the normal packet. Include raw prompt text only in non-operational `debug_raw_user_prompt` when debug is enabled.
- Do not include `routing_signals`, `route`, `prompt_preset`, `flow_decision`, `visual_slice`, `ux_impact_assessment`, `agent_roster`, or implementation-readiness labels.
- Do not ask the user directly from this module. Return `question_candidates` for Product Coach to ask.
- Keep `question_candidates` to the 1-3 highest-impact blocking questions.
- Use the user's language by default; use English when language is unclear.

## Workflow
1. Resolve request-scoped settings and record them under `settings_effective`.
2. Capture the raw user input by reference only and assign an `intake_packet_id`.
3. Fill `source_context` from the current turn and explicit supplied context.
4. Produce route-neutral `normalized_request` with stable subobjects: `target_mentions`, `outcome`, `scope`, `state_mentions`, and `authorization_mentions`.
5. Populate `field_inventory.explicit`, `field_inventory.inferred`, `field_inventory.unknown`, `field_inventory.contradictions`, and `field_inventory.assumptions_not_made` using field paths.
6. Generate `question_candidates` from the highest-risk blocking unknowns.
7. Produce `transparency_summary` for Product Coach to show only when policy allows.
8. Set `normalization_status=enabled` and confidence values.
9. If debug is enabled, append `debug_raw_user_prompt` with ignore markers and `operational_use=prohibited`.
10. Return the packet to Product Coach.

## Output Format
Return only:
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
