---
id: overlays
slug: overlays
kind: overlay_registry
status: ready
owner_prd: PRD-product-coach-v4-agent-roster-01
display_name: Agent overlays
overlays: [committee_member, proposer_engineer, qa_security]
committee_member_display_name: Committee Member
committee_member_base_actors: [A2, A3, A4]
committee_member_workflows: [W3]
committee_member_skills: [vote-readiness]
committee_member_escalation_target: A1
proposer_engineer_display_name: Proposer Engineer
proposer_engineer_base_actors: [A5, A6]
proposer_engineer_workflows: [W4, W8]
proposer_engineer_skills: [evaluate-dependency]
proposer_engineer_escalation_target: A4
qa_security_display_name: QA-Security Engineer
qa_security_base_actors: [A7]
qa_security_workflows: [W4, W8]
qa_security_skills: [evaluate-dependency]
qa_security_escalation_target: A4
migrated_from:
  - references/agent-catalog.yaml#overlays
  - references/agent-catalog.yaml#catalog_rules
  - references/agent-catalog.md
  - references/agent-orchestration-model.md#Derived execution modes
---

# Agent overlays

An overlay is a temporary, situational focus over an existing canonical agent.
It changes focus, checks, and expected outputs, never ownership lineage.

## Overlay rules
- Every overlay instance records its `base_actor_id`.
- An overlay inherits the base agent's `allowed_modes` and `model_tier`, unless
  the project configuration sets a model for the overlay (`core/models.md`).
- An overlay adds only the skills it declares (`<overlay>_skills` in the
  frontmatter) to the base agent's `skills`, and only while it is active.
- An overlay inherits the base agent's `must_not_do`; its own `must_not_do` items
  are added on top.
- Do not create a new canonical agent when an overlay over an existing agent is
  enough.
- Every overlay has a display name (`<overlay>_display_name` in the frontmatter),
  presented as `Name (code)`, for example QA-Security Engineer (`qa_security`)
  (`core/naming.md`).

## `committee_member`
- Display name: Committee Member.
- Summary: temporary readiness-gate voting mode over PO, UX, or Tech Lead.
- `allowed_base_actors`: `A2`, `A3`, `A4`.
- Workflow: `W3` (`vote-readiness`).
- `activation_criteria`:
  - A readiness or committee gate requires an attributable vote.
- `context_overrides`:
  - `primary_focus`: `gate_readiness`, `unresolved_risks`,
    `role_specific_vote_rationale`.
  - `must_check`: `use_case_coverage`, `acceptance_quality`, `contradictions`.
  - `must_not_do`: `emit_unattributed_vote`.
  - `expected_outputs`: `vote_rationale`, `committee_position`.
  - `escalation_target`: `A1`.

## `proposer_engineer`
- Display name: Proposer Engineer.
- Summary: temporary proposal mode for a solution or dependency choice during
  dependency evaluation.
- `allowed_base_actors`: `A5`, `A6`.
- Workflows: `W4` and `W8.2` (`evaluate-dependency`, owned by `A4`).
- `activation_criteria`:
  - A technical solution or dependency choice must be proposed and justified.
  - The agent contributes proposal rationale, not implementation.
- `context_overrides`:
  - `primary_focus`: `dependency_evaluation_tradeoff`, `candidate_viability`,
    `implementation_cost`, `integration_risk`.
  - `must_check`: `framework_native_option_first`, `official_sources`,
    `compatibility`, `maintenance_burden`.
  - `must_not_do`: `recommend_from_popularity_alone`.
  - `expected_outputs`: `candidate_rationale`, `dependency_evaluation_input`,
    `proposer_vote_rationale`.
  - `escalation_target`: `A4`.

## `qa_security`
- Display name: QA-Security Engineer.
- Summary: temporary security and dependency-risk review mode over QA.
- `allowed_base_actors`: `A7`.
- Workflows: `W4` and `W8.2` (`evaluate-dependency`, owned by `A4`).
- `activation_criteria`:
  - A dependency origin, security, license, or trust review is required.
  - The review must block or qualify a positive adoption.
- `context_overrides`:
  - `primary_focus`: `dependency_security`, `origin_trust`,
    `vulnerability_posture`, `visible_license_risk`.
  - `must_check`: `official_source_consistency`, `known_vulnerabilities`,
    `release_channel_stability`, `visible_license_constraints`.
  - `must_not_do`: `approve_unmitigated_dependency_risk`.
  - `expected_outputs`: `security_review_summary`, `qa_security_vote_rationale`.
  - `escalation_target`: `A4`.

## Roster registry rules
### Source of truth
- The files under `agents/` are the only editable source for agent and overlay
  definitions. Collaboration semantics live in `agents/product-coach.md` and
  `workflows/*`.
- `agents/INDEX.md` is a generated, human-readable index (`tools/build_adapters.py`);
  never edit it by hand.
- The roster is a static registry; no dynamic matching (see
  `agents/product-coach.md#actor-resolution`).

### Consulting the roster
- Read an agent by its file (`agents/<slug>.md`), for example `tech-lead.md` for
  `A4`.
- Read this file when a step needs a temporary focus without a new canonical
  agent.
- Use `workflows`, `multiplicity`, and `allowed_overlays` in the frontmatter to
  understand expected runtime usage.

### Modifying the roster
- Change fields directly in the agent file frontmatter and body, keeping both
  consistent.
- Keep ids (`A1..A8`) and overlay names stable once referenced elsewhere.
- Prefer editing mission, focus, checks, outputs, or overlays before changing the
  canonical roster.
- Keep canonical agents stable unless a PRD explicitly changes the roster.

### Extension policy
- Prefer an overlay over a new canonical agent. When unsure whether a need is a
  new agent or just a new hat, the default answer is a new overlay until evidence
  proves otherwise.
- Add an overlay when:
  - the need is situational or bound to a workflow step;
  - the base agent lineage should remain visible;
  - only focus, checks, or expected outputs change temporarily.
- Add a canonical agent only when all of these hold, and only through a dedicated
  PRD:
  - the responsibility is stable across workflows and cannot be modeled as a
    temporary focus over an existing agent;
  - the role needs its own decision rights, blocking gates, and long-lived
    ownership lineage;
  - reusing an existing agent would create repeated ambiguity or ownership
    collisions.
- Required fields for a new entry:
  - canonical agent: every key in `core/schemas/agent.v1.yaml`;
  - overlay: `display_name` (frontmatter `<overlay>_display_name`), `summary`, `allowed_base_actors`,
    `activation_criteria`, `context_overrides`.
- If a new field becomes mandatory, update `core/schemas/agent.v1.yaml`,
  `agents/product-coach.md` (context pack and actor resolution), the workflows,
  and every skill that must emit or consume the field.
- Do not turn the roster into a dynamic runtime selector without a dedicated
  future PRD.
