# PRD - Product Coach v4 Agent Roster (01)

## Metadata
- id: `PRD-product-coach-v4-agent-roster-01`
- slug: `product-coach-v4-agent-roster`
- sequence: `01`
- state: `DONE`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
- coverage_delta: `partial` (`FR-041`, `FR-043`, `FR-001`, `FR-003`, `FR-005`, `FR-014`, `FR-016`, `FR-028`, `FR-036`, `DD-002`, `DD-005`)
- depends_on: `PRD-product-coach-v4-architecture-split-01`

## Summary
Define the v4 agent roster `A1..A8` and the overlays as one canonical agent file
each (`agents/<slug>.md`). This replaces `references/agent-catalog.yaml` and
`agent-orchestration-model.md`. It re-scopes `A1`, `A2`, `A4`, and `A6`, adds the new
`A8` Code Reviewer, and declares the skills, decision rights, and default
interaction mode of every agent.

## Change goal
- Each role has a clear, non-overlapping responsibility.
- The stakeholder interface (`A1`) is separate from requirements ownership (`A2`).
- Code review is independent from technical design (`A8` vs `A4`).
- Each agent declares exactly what it loads, decides, and outputs.

## Current gap
- v3 `A1` owns flow selection (`lite`/`full`), which no longer exists.
- v3 `A2` receives raw stakeholder intent and also writes requirements.
- v3 `A4` owns both the global plan and the code-review gate.
- v3 `A6` owns all validation, including functional acceptance.
- There is no agent dedicated to code review.

## Scope included
### Agent file frontmatter (`agent.v1`)
Required keys: `id`, `slug`, `display_name`, `team` (`stakeholder_interface` |
`product` | `development` | `validation`), `mission`, `primary_focus`,
`decision_rights`, `must_check`, `must_not_do`, `skills`, `loads`,
`expected_outputs`, `escalation_target`, `multiplicity`, `default_mode`,
`allowed_modes`, `model_tier`, `workflows`, `allowed_overlays`.

### Roster
| ID | Slug | Team | Skills | Default mode | Allowed modes | Escalates to |
|---|---|---|---|---|---|---|
| `A1` | `product-coach` | stakeholder_interface | `normalize-input`, `clarify-and-brief`, `record-telemetry` | `ask` | `ask`, `plan`, `agent(tmp)` | stakeholder |
| `A2` | `product-owner` | product | `maintain-pid`, `write-prd`, `refine-prd`, `vote-readiness`, `validate-functional`, `document-change` | `agent(docs)` | `ask`, `plan`, `agent(docs)` | `A1` |
| `A3` | `ux` | product | `review-ui-ux`, `refine-prd`, `vote-readiness` | `plan` | `plan`, `agent(tmp)` | `A1` |
| `A4` | `tech-lead` | development | `design-architecture`, `evaluate-dependency`, `decompose-stories`, `refine-prd`, `vote-readiness` | `plan` | `plan`, `agent(tmp)` | `A2` (product questions), `A1` (gates) |
| `A5` | `software-engineer` | development | `implement-story` | `agent(code)` | `plan`, `agent(code)` | `A4` |
| `A6` | `qa-engineer` | validation | `validate-technical` | `agent(tmp)` | `plan`, `agent(tmp)` | `A1` |
| `A7` | `frontend-engineer` | development | `implement-story`, `review-ui-ux` | `agent(code)` | `plan`, `agent(code)` | `A4` |
| `A8` | `code-reviewer` | development | `review-code` | `plan` | `plan` | `A4` |

### Re-scoped responsibilities
- `A1` Product Coach:
  - only interlocutor of the stakeholder;
  - normalizes input, runs question rounds, and produces the `stakeholder_brief`
    handed to `A2`;
  - orchestrates workflows, collects go-aheads, presents results, and records
    acceptance;
  - classifies `W7` feedback and proposes `W8` eligibility;
  - no longer selects `lite`/`full`.
- `A2` Product Owner:
  - consumes the `stakeholder_brief`, never the raw input;
  - owns PID/PRD content, scope, and value;
  - performs functional validation in `W6`/`W8.3`;
  - documents small changes in `W8.5` and syncs the PID in `W7`.
- `A4` Tech Lead:
  - assesses the `READY` PRD and designs the architecture;
  - applies the effective standards and runs dependency evaluation;
  - decomposes the PRD into stories, plans parallelism, coordinates `A5`/`A7`, and
    replans;
  - confirms technical `W8` eligibility;
  - **no longer owns the code-review gate**.
- `A6` QA Engineer: technical validation only (story and PRD acceptance
  criteria, regressions, negative cases, and opt-in E2E).
- `A8` Code Reviewer (new canonical actor):
  - mission: independently find and report code inconsistencies and verify
    compliance with `standards_effective`;
  - decision rights: approve or reject each story review and the final integrated
    review (owner of the code-review gate);
  - must check: consistency with the architecture, story boundaries, standards
    rules cited by ID, tests present, and cross-story coherence in the final
    review;
  - must not: rewrite code itself, approve its own suggestions, redefine scope, or
    accept a rejection without `rejection_feedback`;
  - outputs: `code_review_report` (per story and integrated).

### Model assignment (PID Model assignment section; `Q-008`..`Q-010` assumptions)
- Each agent file declares `model_tier` (`deep-reasoning` | `balanced` | `fast`).
- Default tiers:
  - `deep-reasoning`: `A2`, `A4`, `A8`;
  - `balanced`: `A1`, `A3`, `A5`, `A6`, `A7`.
- Overlays inherit the base agent's tier unless the configuration sets one.
- Project override in `.productcoach/config.yaml` under `models` (schema
  `project_config.v1`, see the architecture PRD), with `profile`, an optional
  per-harness `tiers` remap, and per-agent `tier` or concrete per-harness `model`.
- The resolution order is defined once in `core/models.md`: project concrete
  model → project tier → project tier remap → default tier → adapter mapping.
- `A1` reads the effective model setup at session start, and warns once if the
  harness cannot honor it.

### Overlays (`agents/overlays.md`)
- `committee_member` on `A2`, `A3`, `A4` (`W3`).
- `proposer_engineer` on `A5`, `A7` (dependency evaluation).
- `qa_security` on `A6` (dependency evaluation).
- Overlays inherit the base agent's `allowed_modes`.

### Communication rules
- Development questions escalate `A5/A7 -> A4 -> A2 -> A1 -> stakeholder`.
- No agent other than `A1` addresses the stakeholder.
- Every agent output that crosses a workflow boundary is a `handoff.v1`.

### Catalog index
- A generated `agents/INDEX.md` (by `tools/build_adapters.py`) replaces the
  human-readable catalog. Agent files are the only editable source.

## Scope excluded
- Dynamic capability-based agent matching (the catalog remains a static registry).
- Workflow step details (`PRD-...-workflows-handoffs-01`).
- Mode switching mechanics (`PRD-...-interaction-modes-01`).

## Requirements
- `ROS-001` Each agent `A1..A8` exists as `agents/<slug>.md` with the full
  `agent.v1` frontmatter.
- `ROS-002` Skill assignments match the roster table; an agent never uses a skill
  outside its `skills` list.
- `ROS-003` `A8` is a canonical actor with code-review decision rights independent
  from `A4`.
- `ROS-004` `A2` only consumes `stakeholder_brief`, never `intake_packet` raw
  fields or raw prompt text.
- `ROS-005` `A6` scope is technical validation; functional validation is `A2`.
- `ROS-006` Each agent declares `default_mode` and `allowed_modes` with
  `write_scope`.
- `ROS-007` Escalation targets follow the communication rules.
- `ROS-008` `references/agent-catalog.yaml`, `agent-catalog.md`, and
  `agent-orchestration-model.md` are removed after migration.
- `ROS-009` Adding a canonical actor still requires a dedicated PRD; overlays are
  preferred.
- `ROS-010` Each agent declares a default `model_tier` matching the default table.
- `ROS-011` Project model overrides resolve per `core/models.md`, and the effective
  setup carries a `profile` name.

## Acceptance criteria
- `AC-ROS-001` Eight agent files plus `overlays.md` exist, and every
  frontmatter validates against `agent.v1`.
- `AC-ROS-002` A cross-check shows every skill is used by at least one agent and
  every agent skill exists.
- `AC-ROS-003` No agent other than `A1` contains instructions to address the
  stakeholder.
- `AC-ROS-004` `A4` has no code-review decision right; `A8` has it.
- `AC-ROS-005` `agents/INDEX.md` is generated and matches the agent files.
- `AC-ROS-006` A project config that overrides `A5` with a concrete model and `A4`
  with another tier resolves to the expected effective model for each agent and
  harness, and leaves all others at their defaults.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: roles, skills, and default model tiers match the PID
- `UX` (weight 1): approve: A3 hands UX sections to A2; visual responsibilities preserved
- `Tech Lead` (weight 2): approve: A8 independence and model override resolution are clear
- weighted_result: `4/4` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-ROS-001` `A8` duplicates `A4` judgment. Mitigation: `A8` reviews against the
  architecture and standards, and does not redesign.
- `R-ROS-002` `A1` grows into a new monolith. Mitigation: `A1` only has intake,
  brief, and orchestration skills.

## References and traceability
- PID: `FR-001`, `FR-003`, `FR-005`, `FR-014`, `FR-016`, `FR-028`, `FR-036`,
  `DD-002`, `DD-005`, Actors section.
- Source: `references/agent-catalog.yaml` (v3, `last_updated: 2026-03-17`).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-ROS-001` Should `A3` write UX sections directly in PRDs (`agent(docs)`) or
  hand them to `A2`? Resolved: hand them to `A2`, so the PRD has a single writer.
- `Q-ROS-002` Should `A8` be allowed `multiplicity: multiple_allowed` for parallel
  story reviews? Resolved: yes, with one integrated review owner.

## Implementation and QA record (2026-11-19)
- Transition: `READY -> QA` after all stories were implemented and the emulated
  code review passed. Stakeholder pre-authorization: request "plan and implement
  the agent roster PRD"; the stakeholder was unavailable for questions during the
  run, so the clarification below was decided autonomously and is pending
  stakeholder confirmation in `W7`.
- Clarification `CL-ROS-001` (implementation, not a scope change): the roster
  table lists role skills. `record-telemetry` is a cross-cutting skill declared by
  every agent (`PRD-product-coach-v4-observability-01`, `used_by: A1..A8`), so
  `ROS-002` and `AC-ROS-002` are checked on role skills plus that cross-cutting
  skill (`core/schemas/agent.v1.yaml` rules, `tools/check_layout.py`
  `CROSS_CUTTING_SKILLS`).
  Confirmed by the stakeholder on 2026-11-19: every agent writes its own
  telemetry independently and in real time; writing is not centralized in `A1`.
  Telemetry export and visualization follow-ups moved to
  `PRD-product-coach-v4-observability-export-01`.
- Clarification `CL-ROS-002`: `write_scope` (`ROS-006`) is declared inside each
  agent mode as `agent(docs|tmp|code)`; no separate key was added.
- Baseline: the architecture split (`PRD-product-coach-v4-architecture-split-01`,
  state `QA`) had already migrated `agents/*.md` and `agents/overlays.md`; this
  PRD completed and verified them.
- Stories:
  - S1 agents: `agents/code-reviewer.md` completed (stub -> ready); all agent
    files and `overlays.md` set to `status: ready`; `skills/review-code`
    defined (procedure, rules, `code_review_report` fields);
    `core/schemas/agent.v1.yaml` extended with roster rules.
  - S2 models: `core/models.md` defines tiers, default assignment, project
    override, resolution order, effective setup fields (`profile`, `tier_source`,
    `source`), session start, and harness limits.
  - S3 tools: `tools/build_adapters.py` generates `agents/INDEX.md` (`--check`
    detects staleness; harness projections remain owned by
    `PRD-product-coach-v4-harness-adapters-01`); `tools/resolve_models.py`
    implements `core/models.md#resolution-order`.
  - S4 checks: `tools/check_layout.py` verifies the roster table (slug, team,
    role skills, modes and `write_scope`, escalation, default tier), skill
    `used_by` consistency, overlays, A1-only stakeholder address and
    `intake_packet` load, A8-only `code_review_gate`, the `core/models.md` table,
    and `agents/INDEX.md` freshness. `tests/roster/` adds negative mutation tests
    and the `AC-ROS-006` scenario with test-only adapter mappings.
  - S5 docs: `MANIFEST.md`, migration traceability, and this record. `.gitignore`
    now ignores `__pycache__/` (an accidentally tracked `.pyc` was untracked).
- `ROS-008`: v3 `references/` (catalog and orchestration model) is absent;
  enforced by `tools/check_layout.py` (`REMOVED_V3_PATHS`).
- Code review (A8 emulated): regex escaping, circular import between
  `check_layout.py` and `build_adapters.py` (resolved with a local import), and
  copy-ignore scope of the tests reviewed; no open findings.
- Technical QA (A6 emulated), `qa_validation_mode=automated`,
  `e2e_validation_status=not_applicable`, `manual_validation_owner=A2`:
  - `python3 tools/check_layout.py`: OK, 751 checks.
  - `python3 tools/build_adapters.py --check`: OK.
  - `python3 -m unittest discover -s tests -t .`: OK, 15 tests
    (`AC-ROS-001`..`AC-ROS-006`, `ROS-004`, `ROS-006`, `ROS-007`, `ROS-010`).
- Functional validation (A2 emulated, 2026-11-19): `pass`.
  - `ROS-001`/`AC-ROS-001`: eight agent files plus `overlays.md`; frontmatter
    validates against `agent.v1` (`tools/check_layout.py`).
  - `ROS-002`/`AC-ROS-002`: role skills match the roster table, plus the
    cross-cutting `record-telemetry` (`CL-ROS-001`); every skill exists and is
    used, and `used_by` is consistent both ways.
  - `ROS-003`/`AC-ROS-004`: only `A8` holds `code_review_gate`; `A4` must not
    own or override it; `skills/review-code` defines story and integrated
    verdicts.
  - `ROS-004`: `A2` loads `stakeholder_brief` and must not consume the raw
    prompt or `intake_packet`; only `A1` loads the `intake_packet` schema.
  - `ROS-005`: `A6` covers technical validation only; functional validation is
    `A2` (`validate-functional`).
  - `ROS-006`: `default_mode` and `allowed_modes` match the table; every agent
    mode declares `write_scope` (`CL-ROS-002`).
  - `ROS-007`/`AC-ROS-003`: escalation targets match; no non-`A1` agent
    instructs addressing the stakeholder (`A2`/`A4` only forward to `A1`); the
    `handoff` rule applies to all agents through `core/principles.md` `P-06`.
  - `ROS-008`: v3 `references/` and `internal-skills/` are absent.
  - `ROS-009`: `agents/overlays.md` extension policy requires a dedicated PRD
    for a new canonical agent and prefers overlays.
  - `ROS-010`/`ROS-011`/`AC-ROS-006`: default tiers match `core/models.md`; the
    resolution order and `profile` are implemented and tested
    (`tools/resolve_models.py`, `tests/roster/`); `A1` reads the setup at
    session start and warns once.
  - `AC-ROS-005`: `agents/INDEX.md` is generated and current
    (`tools/build_adapters.py --check`).
  - Re-run: `check_layout.py` OK (751 checks), `build_adapters.py --check` OK,
    unittest OK (15 tests).

## Closure record (W7, 2026-11-19)
- Stakeholder decision: validated and accepted ("Valido y acepto").
- Transition: `QA -> DONE`.
- PID sync: not required (`pid_baseline_to` unchanged).
- Note: `depends_on` `PRD-product-coach-v4-architecture-split-01` is still in
  `QA`; its artifacts are in place and verified by the same checker.
- This PRD is now immutable except for editorial errata; future roster changes
  require a new PRD.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-agent-roster-01`
