---
name: normalize-input
description: Translate the stakeholder's raw input into a route-neutral intake_packet without rewriting intent, inventing requirements, or silently filling gaps.
kind: skill
status: migrated
used_by: [A1]
loads: [core/schemas/intake_packet.v1.yaml]
migrated_from:
  - internal-skills/normalizar-entrada/SKILL.md
  - internal-skills/normalizar-entrada/references/intake-packet-schema.md
  - references/prompt-presets.md#intake-normalization
---

# Normalize Input

## Purpose
Convert the current stakeholder input (plus context explicitly supplied in the same turn) into an `intake_packet` (`core/schemas/intake_packet.v1.yaml`).
This skill is a translator and supplied-context extractor, not a creative prompt improver.
Normalization is mandatory and runs first (`core/invariants.md` "Input normalization").

## Inputs
- The current stakeholder turn and any context the stakeholder explicitly supplied with it.
- Request-scoped settings `input_normalization_enabled` and `input_normalization_debug`.

## Scope
- Runs before any discovery, classification, routing, question, clarification, or handoff, and before any repository, doc, or code lookup.
- Makes explicit what is stated, inferred, unknown, contradictory, and worth asking next.
- Is route-neutral: never emits any field listed in `forbidden_fields` of the schema (no route, workflow, roster, visual-slice, `W8` eligibility, or readiness decisions). `A1` derives those later.
- Context-only: the packet is not persisted unless `A1` explicitly records a durable artifact elsewhere.

## Procedure
1. Resolve request-scoped settings with the precedence in `core/invariants.md` and record values and source in `settings_effective`. If `input_normalization_enabled=false`, do not run; `A1` reports `normalization_status=disabled` and treats the run as an exceptional debug path.
2. Reference the raw input by `source_request_ref` only and assign an `intake_packet_id`.
3. Fill `source_context` from the current turn and explicitly supplied context.
4. Produce `normalized_request` with its stable sub-objects: `target_mentions`, `outcome`, `scope`, `state_mentions`, `authorization_mentions`.
5. Populate `field_inventory` (`explicit`, `inferred`, `unknown`, `contradictions`, `assumptions_not_made`) using field paths and the item shapes in the schema.
6. Generate `question_candidates` from the highest-risk blocking unknowns: at most the 1-3 highest-impact blocking questions.
7. Produce `transparency_summary` (`understood`, `missing_or_conflict`, `question`); `A1` decides whether to show it (`skills/clarify-and-brief`).
8. Set `normalization_status=enabled` and the `confidence` values.
9. If `input_normalization_debug=true`, append `debug_raw_user_prompt` with `ignore_for_subskills_and_agents=true` and `operational_use=prohibited`.
10. Return the packet to `A1`.

## Outputs
Exactly the top-level shape of `intake_packet.v1`: `schema_version`, `intake_packet_id`, `normalization_status`, `source_request_ref`, `settings_effective`, `source_context`, `normalized_request`, `field_inventory`, `question_candidates`, `transparency_summary`, `confidence`, `handoff_notes_for_product_coach`, and `debug_raw_user_prompt` only when debug is enabled.

## Guardrails
- Do not mutate the stakeholder's intent or convert uncertainty into product certainty (`P-11`).
- Do not inspect files, docs, code, git history, PID/PRDs, or external sources.
- Do not add requirements, acceptance criteria, constraints, actors, scope boundaries, or visual evidence that were not stated or cannot be safely inferred from context supplied in the current turn.
- Do not derive acceptance criteria from generic best practices unless the stakeholder asked for assumption-based continuation.
- Mark every non-explicit field as `inferred` (with confidence and evidence) or `unknown`. When in doubt, choose `unknown`.
- Record conflicting statements, or conflicts with supplied context or policy, under `field_inventory.contradictions`.
- Do not infer implementation, deployment, release, install, or automated-E2E authorization from adjacent language; "work on this" is not "install/release this".
- Keep missing fields visible instead of asking every possible question at once.
- Never ask the stakeholder directly; return `question_candidates` for `A1`.
- Raw prompt text may appear only inside `debug_raw_user_prompt`. That block is never official input, evidence, routing material, or handoff content; only `A1` or an explicit normalization auditor may read it, for fidelity comparison.
- Write packet text in the stakeholder's language (`source_context.user_language`); use English when the language is unclear.
