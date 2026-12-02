---
name: clarify-and-brief
description: Harden the normalized intake through short question rounds and hand a scored, scope-frozen stakeholder_brief to the PO.
kind: skill
status: migrated
used_by: [A1]
loads: [core/limits.md, core/schemas/stakeholder_brief.v1.yaml]
migrated_from:
  - references/policies/intake-hardening.md
  - references/prompt-presets.md#request-hardening
---

# Clarify and Brief

## Purpose
Turn the `intake_packet` into an implementation-safe `stakeholder_brief` before any handoff (`W1`), and, in `W8.1`, into the increment definition input that `A2` turns into an increment PRD.
Treat the first stakeholder ask as draft intent, never as implementation-ready scope.
This skill is also the only path by which questions escalated by other agents (`A5/A7 -> A4 -> A2 -> A1`) reach the stakeholder (`P-01`).

## Inputs
- The `intake_packet` from `skills/normalize-input` (`normalized_request`, `field_inventory`, `question_candidates`, `transparency_summary`). Never the raw prompt; `debug_raw_user_prompt` is only for fidelity comparison by `A1`.
- Evidence discovered by `A1` from docs, code, and supplied context.
- Escalated questions or `rejection_feedback` with `rejection_category=brief_gap` returned from `W2`.

## Procedure
1. Build or refresh the brief from the packet. Fill each `stakeholder_brief` field:
   - `problem` and `desired_outcome`: expected business outcome and expected user/system outcome;
   - `actors`: target users or actors;
   - `scope_in` / `scope_out`: in-scope and out-of-scope boundaries, including affected areas;
   - `acceptance_hints`: acceptance criteria or success conditions stated by the stakeholder;
   - `constraints`: constraints and non-goals;
   - `open_risks`: dependency assumptions and other unresolved risks;
   - `assumptions_accepted_by_stakeholder`: only assumptions the stakeholder explicitly accepted.
2. Detect the visual slice (`core/invariants.md` "Visual slice"). When visible UI is affected, set `visual_slice` and capture the affected screen/flow, viewport/device context, affected user-visible states, and available visual evidence (screenshot, mock, recording, or equivalent).
3. Score `brief_completeness_score` (`0..1`) and list `missing_core_fields`.
4. Check critical unknowns. Ask when any of these are missing or unclear:
   - expected product outcome and business intent;
   - target user/actor and expected UX impact;
   - whether the target behavior is already implemented;
   - canonical source docs for the area;
   - scope boundaries;
   - acceptance criteria or success conditions;
   - constraints and non-goals;
   - for a visual slice: affected screen/flow, viewport/device, visible states, and visual evidence;
   - the current PRD state when a PRD already exists.
5. Run question rounds while `brief_completeness_score < 0.85` or any critical unknown remains. A terse ask with two or more missing core fields always gets at least one round before handoff.
   - Ask 1-3 highest-impact questions per round, never one massive dump. Start from `question_candidates`.
   - Wait for the answer before any handoff. After each answer, recompute confidence, assumptions, and the score.
   - Stop when blockers are resolved or the stakeholder explicitly accepts assumption-based continuation (record the accepted assumptions).
   - Rounds are bounded by `MAX_QUESTION_ROUNDS` (`core/limits.md`).
6. Manage scope freeze: keep `scope_freeze_status=draft` while micro-requests keep expanding scope; set `frozen` only when the stakeholder confirms the current iteration scope or explicitly asks to proceed with assumptions.
7. Flag an increment candidate (`increment_candidate`) when the brief describes one bounded increment that may fit `W8`; `W8.1` decides the path, not this skill.
8. Hand off: when the gate passes (`brief_completeness_score >= 0.85`, no critical unknowns, scope frozen), send the brief to `A2` (`W2`, or `W8.1` for an increment) through a `handoff`.

## `W8.1` use (Increment definition)
- Collect the increment definition input for `A2`: intent, scope included/excluded, acceptance criteria (visual ones included), and `visual_slice`, applying the same gate and question rounds as above.
- Relay the `A4` size estimate and eligibility result. A blocking overlap (a PRD in `W4`..`W6` or an increment in `W8.4`..`W8.5`) means the change waits or is added to that PRD. A recommendation trigger (size above `MAX_SMALL_CHANGE_STORIES`, parallel execution, shared-contract change) means `A1` recommends the standard path; never force it. Record `stakeholder_path_decision` (`increment` | `standard_path`).
- If an open PRD already covers the change, advise modifying that PRD (Refine/Fix) instead of opening an increment.
- If `A2` warns that the PID has uncommitted changes, ask the stakeholder to commit them before `pid_ref` is recorded.
- Later scope changes use the dispositions in `core/delivery.md`: ordinary
  redefinition returns here; a bounded authorized blocking standard amendment
  reuses W4 for the affected delta. Count applicable expansions toward
  `MAX_SCOPE_EXPANSIONS`; W8 scope changes retain their W8.1 return.

## Transparency
- When nothing critical is missing and debug is off, do not show the internal `intake_packet`.
- When data is missing, contradictions exist, normalization is disabled, or debug is on, show a compact summary before the question, sourced from `transparency_summary`: `understood` (normalized request in one or two lines), `missing_or_conflict` (the blocking gap or contradiction), `question` (next highest-impact question).
- Never expose raw prompt text in this summary.

## Question channel
- Use the channel selection order of `core/modes.md` (Stakeholder interaction channel): `native_ui` for closed or short questions (1-3 per turn, recommended option first) when harness and model support it, `ask` mode for open or long conversations, `text` as the fallback. Record the `interaction_channel`.
- If a channel is unavailable or fails, continue without comment: closed or short questions fall back to `text`; open or long conversations fall back to `text` when `ask` is not available.
- If the stakeholder demands a native-only channel the harness cannot offer, say so and continue on the best available channel.

## Outputs
- `stakeholder_brief` (`brief_id`, `intake_packet_id`, `problem`, `desired_outcome`, `actors`, `scope_in`, `scope_out`, `acceptance_hints`, `constraints`, `visual_slice`, `open_risks`, `assumptions_accepted_by_stakeholder`, `brief_completeness_score`, `scope_freeze_status`).
- `missing_core_fields` and `blocking_questions` for the current round.
- Recommendation: `continue-clarification` or `ready-to-hand-off` (with `increment_candidate` when applicable).
- In `W8.1`: the increment definition input and `stakeholder_path_decision`.

## Guardrails
- Do not route or hand off below the gate, and never hand off to implementation from a terse first ask (`core/invariants.md` "Implementation confirmation").
- Do not fill gaps with assumptions the stakeholder has not accepted (`P-11`).
- Relay escalated questions verbatim in intent; return answers down the same chain.
