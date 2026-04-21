# Intake Hardening Policy

Use this policy after `normalizar-entrada` returns an `intake_packet`.

## Core Rule
Treat the first user ask as draft intent, not implementation-ready scope.
Product Coach must route from the `intake_packet`, which is the official input after normalization.
The raw prompt must not be used for request hardening. If `input_normalization_debug=true`, `debug_raw_user_prompt` is only for Product Coach or an explicit normalization auditor to compare fidelity.

## Request Brief
Build `request_brief` with:
- expected business outcome,
- expected user/system outcome,
- in-scope and out-of-scope boundaries,
- acceptance criteria or success conditions,
- constraints or non-goals,
- affected areas and dependency assumptions.

Use `normalized_request`, `field_inventory`, `question_candidates`, and `transparency_summary` from the route-neutral `intake_packet` as the source for this brief.
Derive any routing-specific fields outside the packet during Product Coach classification.

When visible UI is affected, extend the brief with:
- `visual_slice=true`,
- affected screen/flow,
- viewport/device context,
- user-visible states affected,
- available visual evidence (`screenshot`, `mock`, `recording`, or equivalent).

## Scoring And Scope Freeze
- Compute `brief_completeness_score` from `0..1`.
- Keep `scope_freeze_status=draft` while micro-requests keep expanding scope.
- Set `scope_freeze_status=frozen` only when the user confirms the current iteration scope or explicitly asks to proceed with assumptions.
- If `brief_completeness_score < 0.85` or any critical unknown remains, ask clarification questions before routing.
- For terse asks with two or more missing core fields, enforce at least one clarification round before specialist handoff.

## User Transparency
- When no critical information is missing and debug is disabled, do not show the internal `intake_packet` by default.
- When data is missing, contradictions exist, normalization is disabled, or debug is enabled, show a compact intake summary before the question:
- `entendido`: the normalized request in one or two lines,
- `falta_o_conflicto`: the blocking missing field or contradiction,
- `pregunta`: the next highest-impact question.
- Prefer `intake_packet.transparency_summary` as the source for this block.
- Do not expose raw prompt text in this summary; debug raw text is only for Product Coach or an explicit normalization auditor.

## Critical Unknowns
Ask when any of these are missing or unclear:
- expected product outcome and business intent,
- target user/actor and expected UX impact,
- whether target behavior is already implemented,
- canonical source docs for the area,
- scope boundaries,
- acceptance criteria or success conditions,
- constraints/non-goals,
- affected screen/flow, viewport/device, and visible states when `visual_slice=true`,
- visual evidence when `visual_slice=true`,
- current PRD state when a PRD already exists.

## Question Protocol
- Ask short iterative rounds, not one massive dump.
- Ask 1-3 highest-impact questions per turn.
- Wait for the user response before final routing or specialist handoff.
- After each response, recompute confidence, assumptions, and `brief_completeness_score`.
- Stop asking when blockers are resolved or the user explicitly accepts assumption-based continuation.

## Transport
- Default transport is plain-text questions.
- Native structured question UI is optional best-effort only.
- If native transport is unavailable or fails, continue silently in plain text.
- If user requests native-only interactive mode, stop and ask the user to switch host/mode.
