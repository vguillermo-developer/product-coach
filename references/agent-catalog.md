# Product Coach Agent Catalog

## Purpose
- Provide one place to consult, modify, and extend actor/subagent definitions.
- Keep actor profile changes out of scattered narrative docs.
- Make the editable source of truth explicit.
- Keep the current iteration scoped to a canonical registry, not a dynamic matching engine.

## Canonical source
- Editable source of truth: `references/agent-catalog.yaml`
- Operational model and phase rules: `references/agent-orchestration-model.md`

If there is drift:
- `references/agent-catalog.yaml` wins for actor/subagent definitions.
- `references/agent-orchestration-model.md` wins for orchestration semantics and phase collaboration rules.

## Current scope boundary
- In the current iteration, this catalog is a `static registry`.
- It is not yet a flexible pool of specialists with automatic task-to-agent matching.
- Agent selection still comes from phase rules, route matrix, and explicit roster decisions.
- A future iteration may evolve this into a specialist pool, but that is intentionally out of scope here.

## What the catalog contains
- `canonical_actors`: stable roster `A1..A7`
- `overlays`: temporary contextual modes such as `proposer_engineer`, `qa_security`, `committee_member`
- `catalog_rules`: extension and maintenance rules

## How to consult it
- Read an actor by id, for example `A4` for `Tech Lead`.
- Read overlays when the runtime needs a temporary focus without creating a new canonical actor.
- Use `typical_phases`, `multiplicity`, and `allowed_overlays` to understand expected runtime usage.

## How to modify it
- Change fields directly in `references/agent-catalog.yaml`.
- Keep the YAML map key as the canonical id for actors (`A1..A7`) and overlays (`proposer_engineer`, `qa_security`, `committee_member`).
- Keep ids stable once referenced elsewhere.
- Prefer editing summaries, mission, focus, checks, outputs, or overlays before changing the canonical roster.

## How to extend it
1. Add an overlay if the need is situational and the base actor lineage should remain visible.
2. Add a canonical actor only if the responsibility is stable, cross-phase, and needs its own ownership and gates.
3. If you add a new mandatory field, update:
   - `references/agent-orchestration-model.md`
   - `references/orchestration-playbook.md`
   - `references/prompt-presets.md`
   - any internal module that must emit or consume the field

## Practical rule
- If you are asking “is this a new actor or just a new hat?”, the default answer should be “new overlay” until evidence proves otherwise.
