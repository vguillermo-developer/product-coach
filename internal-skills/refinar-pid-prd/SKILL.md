---
name: refinar-pid-prd
description: Modulo interno para refinar documentacion de producto existente (PID o PRD) solo cuando el scope objetivo no esta implementado todavia, mejorando coherencia, compatibilidad, completitud y precision sin cambiar scope de forma implicita. Si afecta comportamiento implementado o un PRD en QA/DONE, rerutar.
---

# Refinar PID/PRD (Internal Module)

Read `references/refinement-playbook.md` and `../../references/agent-orchestration-model.md` before editing.

## Objective
Refine existing product documentation (PID or PRD) only for not-yet-implemented scope, improving clarity, completeness, coherence, compatibility, and actionable precision.
Operate with the actor roster that corresponds to the target document:
- `PID`: `A2` + `A3`
- `PRD`: `A2` + `A3` + `A4`

## Modes
- `audit`: evaluate and propose improvements without editing files.
- `refine`: apply approved documentation improvements.

Default to `audit` when user intent is not explicit.

## Non-negotiable rules
- Modify only product documentation files.
- Never implement code changes.
- Make the active roster explicit in the output before proposing refinements.
- Apply this skill only to docs/scopes not implemented yet.
- For PRDs, refinement is valid only in states `DRAFT`, `TO REFINE`, or `READY`.
- If target changes affect implemented behavior, or the PRD is in `QA`, stop and route to QA/fix flow.
- If target PRD is `DONE`, do not mutate historical scope; require a new PRD (except editorial errata).
- If `visual_slice=true`, preserve and refine explicit visual acceptance criteria instead of collapsing them into generic requirements.
- If the target scope may adopt, reject, or update a framework-native/third-party dependency, preserve and harden the explicit `build-vs-buy` rationale instead of leaving the decision implicit.
- Run internal/external coherence checks before proposing edits.
- Stop and ask when proposed refinement requires product decisions not inferable from evidence.
- Detect mixed disconnected scope and ask whether to split before refining.
- Use user input language by default; use English when language is unclear.

## Refinement workflow
1. Identify target document and type (`PID` or `PRD`).
2. Discover related sources (PID, PRDs, behavior notes, code evidence) using playbook heuristics.
3. Decide eligibility based on implementation status and (for PRDs) PRD state.
4. If not eligible, route to one of:
- QA/fix over the same PRD (`QA` + in-scope fixes),
- new PRD creation (scope change or `DONE` PRD),
- closure flow (`QA` and ready to close).
5. Evaluate quality dimensions:
- Completeness of scope and use cases.
- Requirement testability and acceptance precision.
- Internal consistency.
- Consistency with related docs and intended behavior.
- Compatibility with known states/transitions/rules.
- Missing constraints, edge cases, and terminology drift.
- Quality of visual acceptance criteria, states, and evidence traceability when `visual_slice=true`.
- Quality of dependency hardening evidence when `build-vs-buy` applies: gateway, security/origin review, compatibility, stable-version path, committee vote.
6. Build a refinement proposal grouped by severity.
7. Ask blocking questions for unresolved product decisions.
8. In `refine` mode, apply approved document refinements with explicit traceability.
9. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a brief checklist with fixed sections:
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`
- Findings.
- Blocking questions.
- Proposed or applied refinements.
- Dependency decision gaps when applicable.
- Residual risks.
- Routing decision (`refinar`, `qa-fix`, `nuevo-prd`, or `cerrar`) when applicable.
