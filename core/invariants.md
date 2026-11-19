---
id: core-invariants
kind: core
title: Runtime invariants (hard stops)
canonical_for: [runtime-mode, input-normalization, anti-hallucination, visual-slice, e2e-opt-in, implementation-confirmation, decision-reversal]
---

# Runtime invariants

Hard stops that no workflow, agent, skill, or project configuration can relax.

## Runtime mode
- The runtime is `interactive` only. `automatic` mode is out of scope and must not be activated or routed.
- If the stakeholder requests `automatic`, block activation and state that it requires a dedicated future PID/PRD.

## Input normalization
- `input_normalization_enabled=true` and `input_normalization_debug=false` by default.
- Before any discovery, classification, routing, question, or handoff, `A1` runs `skills/normalize-input` over the current stakeholder input and explicitly supplied context. The result is an `intake_packet` (`core/schemas/intake_packet.v1.yaml`).
- After normalization, the `intake_packet` (and artifacts derived from it) is the official input. Any reference to "the request" means the normalized input, never the raw prompt.
- The raw prompt is never passed to other skills or agents. With debug enabled, it may appear only in `debug_raw_user_prompt`, a non-operational audit block reserved for `A1` or an explicit normalization auditor.
- Settings are request-scoped. Precedence: (1) explicit structured setting in the current turn, (2) explicit natural-language instruction in the current turn, (3) runtime-provided config, (4) defaults. Record the resolved values and source in `intake_packet.settings_effective`.
- If normalization is disabled, do not run the normalizer; report `normalization_status=disabled` and treat the run as an exceptional debug path.
- Do not enrich, complete, or reinterpret missing intent silently (`P-11`).

## Anti-hallucination
- Work evidence-first. Do not classify or route without concrete evidence from docs, code, or supplied context.
- Do not infer critical unknowns silently.
- If classification or routing confidence is below `0.8`, ask clarifying questions first (through `A1`).
- If no clarification is required, state why the available evidence made the decision safe.
- Stop and ask when contradictions, ambiguity, missing definitions, critical unknowns, or mixed scope are detected.
- Always run coherence checks (`core/document-model.md`) before proposing edits or implementations.

## Visual slice
- Detect `visual_slice` whenever a change affects any user-visible surface or user interaction.
- Split mixed changes into `visual_slice` and `non_visual_slice`.
- Every `visual_slice` goes through `skills/review-ui-ux` before PRD readiness and before implementation, and again (post-implementation review) before validation is closed.
- `UX` cannot be `n/a` for a `visual_slice`.
- Post-implementation review is a visual-readiness gate, not an implicit authorization for automated browser/E2E testing.

## Automated browser/E2E validation
- Do not launch Playwright or equivalent automated browser/E2E validation by default.
- Ask the stakeholder (through `A1`) before automated browser/E2E validation unless an explicit approval is already recorded.
- If the stakeholder declines, keep validation on the agreed non-E2E path and record `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner`.

## Implementation confirmation
- Code implementation starts only after an explicit stakeholder go-ahead collected by `A1`, or a recorded per-PRD pre-authorization. This is a product decision, independent from harness permissions.
- Implementation never starts from a terse first ask that has not passed the intake gate (`skills/clarify-and-brief`).
- A `READY` PRD may stay idle until an explicit, unambiguous stakeholder request to implement.

## Dependencies
- Any solution that may introduce or update a third-party code dependency requires a closed dependency evaluation (`skills/evaluate-dependency`) before implementation.

## Decisions
- Every relevant decision records evidence, owner, and confidence (`P-03`).
- Any decision reversal uses `decision-supersedes` with `supersedes_decision_id`, `new_evidence_refs`, and `impact_assessment`.
- Parallel analysis is consolidated into one artifact; committee votes stay attributable to one actor each.
- A missing required actor invalidates a phase output unless the stakeholder explicitly accepts the risk.

## Project behavior memory
- Never write project behavior memory without explicit stakeholder approval.
- Never change core behavior from memory rules; if memory conflicts with core, stop and ask.
- Never suggest promoting memory rules to core unless the stakeholder explicitly asks.
