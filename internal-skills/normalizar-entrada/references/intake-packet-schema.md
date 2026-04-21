# Intake Packet Schema

`intake_packet` is the standard input contract produced by `normalizar-entrada`.
After creation, it is the official input for Product Coach discovery, request hardening, routing, presets, handoffs, and subskills.
The packet is routing-agnostic: it describes the request, its provenance, and its missing or contradictory fields, but it does not choose or hint a route.
The raw prompt is never official downstream input. Debug may include it only as a non-operational audit block for Product Coach or an explicit normalization auditor.

## Contract Goals
- Preserve user intent without rewriting it into product certainty.
- Make missing, contradictory, or unsafe-to-infer data visible.
- Provide stable, route-neutral fields that downstream routing can interpret later.
- Keep all inferred values traceable to supplied context.
- Avoid docs/code discovery during normalization.

## Routing-Agnostic Boundary
The normalizer must not emit routing-specific fields or decisions.
Do not include:
- `routing_signals`
- `route`
- `route_hint`
- `prompt_preset`
- `agent_roster`
- `flow_decision`
- `visual_slice`
- `ux_impact_assessment`
- `likely_flow`
- `ready_for_implementation`

Product Coach derives those later from `normalized_request`, `field_inventory`, discovered evidence, and policy gates.

## Canonical Shape

Return exactly this top-level shape, omitting only `debug_raw_user_prompt` when debug is disabled:

```yaml
schema_version: intake_packet.v1
intake_packet_id: intake-<slug-or-current-request>-<yyyymmdd>-01
normalization_status: enabled
source_request_ref: conversation-current-turn
settings_effective:
  input_normalization_enabled: true
  input_normalization_debug: false
  source: default | current_turn_explicit_setting | current_turn_user_instruction | runtime_config
  notes: []
source_context:
  user_language: es | en | unknown
  supplied_context_refs: []
  durable_source_refs: []
normalized_request:
  summary: ""
  user_goal: ""
  requested_actions: []
  target_mentions:
    artifacts: []
    product_areas: []
    docs_or_code_refs: []
    ui_or_interaction_refs: []
  outcome:
    desired_outcome: ""
    user_or_actor: ""
    success_conditions: []
  scope:
    in_scope: []
    out_of_scope: []
    constraints: []
    non_goals: []
  state_mentions:
    document_state_terms: []
    implementation_state_terms: []
  authorization_mentions:
    implementation: explicit | not-explicit | blocked | not-applicable
    release_or_install: yes | no | unknown | not-applicable
    automated_e2e: approved | declined | ask | not-applicable
field_inventory:
  explicit: []
  inferred: []
  unknown: []
  contradictions: []
  assumptions_not_made: []
question_candidates: []
transparency_summary:
  show_to_user: false
  reason: none | missing_data | contradiction | normalization_disabled | debug
  entendido: ""
  falta_o_conflicto: ""
  pregunta: ""
confidence:
  overall: 0.0
  intent: 0.0
  completeness: 0.0
handoff_notes_for_product_coach: []
debug_raw_user_prompt:
  ignore_for_subskills_and_agents: true
  operational_use: prohibited
  intended_reader: Product Coach or explicit normalization auditor only
  debug_purpose: fidelity comparison only
  raw_user_prompt: ""
```

## Field Inventory Item Shapes

### `field_inventory.explicit[]`
Use for values stated by the user or present in supplied context.

```yaml
- path: normalized_request.scope.in_scope
  value: []
  source_ref: conversation-current-turn
```

### `field_inventory.inferred[]`
Use only when the value is supported by supplied context.

```yaml
- path: normalized_request.target_mentions.artifacts
  value: ["PRD"]
  evidence_ref: conversation-current-turn
  confidence: 0.82
```

### `field_inventory.unknown[]`
Use for missing or unsafe fields.

```yaml
- path: normalized_request.outcome.success_conditions
  why_it_matters: needed to validate completion
  blocking_level: blocking | non-blocking
```

### `field_inventory.contradictions[]`
Use for incompatible statements or policy conflicts.

```yaml
- paths:
    - normalized_request.authorization_mentions.implementation
    - normalized_request.authorization_mentions.release_or_install
  statement_a: ""
  statement_b: ""
  impact: ""
```

### `field_inventory.assumptions_not_made[]`
Use for plausible assumptions intentionally left unfilled.

```yaml
- path: normalized_request.scope.in_scope
  rejected_assumption: ""
  reason: not stated by user
```

### `question_candidates[]`
Product Coach asks these; the normalizer does not ask directly.

```yaml
- id: q1
  field_path: normalized_request.outcome.success_conditions
  question: ""
  why_now: ""
  blocking_level: blocking | non-blocking
```

## Settings Semantics
- `input_normalization_enabled=true` by default.
- `input_normalization_debug=false` by default.
- Settings source precedence:
  1. Explicit structured setting in the current turn.
  2. Explicit natural-language user instruction in the current turn.
  3. Runtime-provided config, if present.
  4. Defaults.
- Settings are request-scoped unless a later durable settings mechanism is explicitly defined.
- If `input_normalization_enabled=false`, the normalizer does not run; Product Coach reports `normalization_status=disabled` and must mark the run as exceptional debug mode.
- If `input_normalization_debug=true`, include `debug_raw_user_prompt` exactly as a non-operational audit block. Subskills and agents must ignore it.

## Guardrails
- Do not include raw prompt text outside `debug_raw_user_prompt`.
- Do not treat `debug_raw_user_prompt` as official input, evidence, route material, or handoff content.
- Do not emit route, preset, flow, actor, visual-slice, readiness, or implementation-readiness decisions.
- Do not convert user uncertainty into product certainty.
- Do not make acceptance criteria from generic best practices unless the user requested assumption-based continuation.
- Do not infer implementation, deployment, release, install, or automated-E2E authorization from adjacent language.
- Do not treat "work on this" as "install/release this".
- Keep missing fields visible instead of asking every possible question at once.
- Do not persist the packet by default; normal storage is context-only.
- Do not use docs/code discovery during normalization.
