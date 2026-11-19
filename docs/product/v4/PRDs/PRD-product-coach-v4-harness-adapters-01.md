# PRD - Product Coach v4 Harness Adapters (01)

## Metadata
- id: `PRD-product-coach-v4-harness-adapters-01`
- slug: `product-coach-v4-harness-adapters`
- sequence: `01`
- state: `READY`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
- coverage_delta: `partial` (`FR-042`, `FR-044`, `FR-027`, `NFR-001`, `NFR-005`, `NFR-006`, `DD-010`, `UC-008`, Harness portability section)
- depends_on: all previous v4 PRDs (`architecture-split`, `agent-roster`, `workflows-handoffs`, `interaction-modes`, `engineering-standards`, `observability`)

## Summary
Generate thin, harness-specific projections of the canonical source for GitHub
Copilot CLI, OpenCode, and Codex. A single generator (`tools/build_adapters.py`)
and per-harness templates produce `dist/<harness>/`. A capability matrix records
what each harness supports. A conformance suite checks that the same scenarios
produce equivalent workflow paths and artifacts on every harness.

## Change goal
- Configure any supported harness with the same process, principles, and gates.
- No hand-maintained harness forks.
- Measured, not assumed, behavioral equivalence.

## Current gap
- v3 ships only `agents/openai.yaml` (Codex metadata).
- There is no definition for Copilot or OpenCode, and no drift check.
- There is no evidence that the behavior is equivalent across harnesses.

## Scope included
### Step 1: verified capability matrix (`dist/CAPABILITIES.md`, generated from `adapters/<harness>/capabilities.yaml`)
Each cell is verified against **official documentation** (link and date recorded)
before any template is written. Dimensions:
- skill format and discovery location;
- custom agent / subagent format and discovery location;
- real subagents and parallel subagents;
- per-agent tool or permission profiles;
- native modes (ask/plan/agent equivalents) and whether the agent can switch them;
- native question UI tool;
- plan-approval UI;
- file-write restrictions per mode (for operational writes);
- token usage visibility to the agent;
- available models, and whether each agent/subagent can run on its own model;
- project vs user installation scope.

No value is assumed; unknown cells are `unverified` and block readiness.

### Step 2: templates and generator
- `adapters/<harness>/templates/` map the canonical skills, agents, workflows, and
  modes onto the native formats.
- Mode mapping per harness: how each abstract mode is entered (native mode, agent
  profile, or instruction-only intent when the harness has no programmatic
  switch). Permissions are never configured or overridden by the adapter; they
  remain the harness user's configuration.
- Channel mapping: native question tool name, or the fallback.
- Model mapping: `adapters/<harness>/models.yaml` maps each tier (`deep-reasoning`,
  `balanced`, `fast`) to a verified model ID on that harness. The generator writes
  the effective model per agent into the native agent format when the harness
  supports it. Otherwise it emits the session-model fallback with the
  `model_requested` value preserved for telemetry.
- `tools/build_adapters.py`:
  - `build [--harness copilot|opencode|codex|all]` writes `dist/<harness>/`;
  - `--check` regenerates in memory and fails if `dist/` differs (drift);
  - `install --harness X --target <project-or-user-dir>` copies or links the
    output to the harness location, with a dry-run by default;
  - also generates `agents/INDEX.md` and `dist/CAPABILITIES.md`.
- Python stdlib only.

### Step 3: conformance suite (`tests/conformance/`)
- Fixed scenarios with scripted stakeholder answers:
  - `S1`: standard PRD path with one `W3` rejection;
  - `S2`: `W5` path with an `A8` rejection and parallel stories;
  - `S3`: `W8` small change documented as an increment PRD;
  - `S4`: `W8` over the size limit, with the stakeholder choosing to continue;
  - `S5`: harness blocks a write (expects a recorded block, no bypass, and
    escalation to `A1`).
- Expected outputs: the workflow path, handoff results, document states, and
  telemetry `validate` passing.
- Comparison: workflow path and gate outcomes must match across harnesses;
  wording differences are allowed.
- Results are recorded per harness and model in the conformance report.

## Scope excluded
- Harnesses other than Copilot CLI, OpenCode, and Codex.
- Publishing to marketplaces or registries.
- Model-specific prompt tuning (semantics stay canonical).

## Requirements
- `ADP-001` The capability matrix is verified against official sources before
  templates are written.
- `ADP-002` `dist/<harness>/` is generated only by `tools/build_adapters.py`.
- `ADP-003` `--check` fails on any drift between the canonical source and `dist/`.
- `ADP-004` Each harness maps modes and interaction channels as defined in the
  interaction-modes PRD, with a documented fallback for every missing capability.
- `ADP-005` Without real subagents, roles run sequentially with separate context
  packs and identical outputs.
- `ADP-006` `install` defaults to dry-run and never overwrites user files without
  confirmation.
- `ADP-007` The conformance suite runs scenarios `S1..S5` on each harness and
  records path equivalence.
- `ADP-008` `agents/openai.yaml` content moves into the Codex template.
- `ADP-009` Each harness has a `models.yaml` that maps every tier to a model ID
  verified as available on that harness.
- `ADP-010` Generated agents apply the effective model (defaults plus project
  override, per `core/models.md`) where the harness allows per-agent models, and
  fall back without blocking where it does not.

## Acceptance criteria
- `AC-ADP-001` `dist/CAPABILITIES.md` has no `unverified` cells, and each cell has a
  source link.
- `AC-ADP-002` `build --harness all` followed by `--check` passes; a manual edit in
  `dist/` makes `--check` fail.
- `AC-ADP-003` A clean install on each harness exposes a single `product-coach`
  entrypoint and the agents.
- `AC-ADP-004` `S1..S5` produce equivalent workflow paths and gate outcomes on all
  three harnesses.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: conformance scenarios S1..S5 cover the stakeholder use cases
- `UX` (weight 1): n/a: no product UI; stakeholder channel covered by the interaction-modes PRD
- `Tech Lead` (weight 2): approve: capability and model research is the first story; tier mapping and fallback defined
- weighted_result: `3/3` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-ADP-001` Harness formats change often. Mitigation: capability entries record
  the verification date, and `--check` plus conformance runs on update.
- `R-ADP-002` A harness lacks a capability central to a gate. Mitigation: a
  sequential or manual fallback that preserves the gate; the gap is recorded.
- `R-ADP-003` Conformance runs cost tokens. Mitigation: a small fixed scenario set,
  run on release only.

## References and traceability
- PID: Harness portability section, `FR-027`, `NFR-001`, `NFR-005`, `NFR-006`,
  `DD-010`, `R-002`, `R-009`, `Q-004` (resolved).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-ADP-001` Install scope default: project-level or user-level? Resolved: project-level, with a user-level option.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-harness-adapters-01`
