# PRD - Product Coach v4 Harness Adapters (01)

## Metadata
- id: `PRD-product-coach-v4-harness-adapters-01`
- slug: `product-coach-v4-harness-adapters`
- sequence: `01`
- state: `READY` (`READY -> TO REFINE -> READY` on 2026-11-20; see [Refinement record](#refinement-record-2026-11-20))
- implementation: deferred by the stakeholder on 2026-11-20 (cost); no pre-authorization
- owner: `product-coach`
- date: `2026-11-19` (refined `2026-11-20`)
- pid_ref: `docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7` (replaces `pid_baseline_from`/`pid_baseline_to`: `@2026-11-19-ready`)
- coverage_delta: `partial` (`FR-042`, `FR-044`, `FR-027`, `NFR-001`, `NFR-005`, `NFR-006`, `DD-010`, `UC-008`, `P-09`, `R-002`, Harness portability section)
- depends_on: all previous v4 PRDs (`architecture-split`, `agent-roster`, `workflows-handoffs`, `interaction-modes`, `engineering-standards`, `observability`), plus `PRD-product-coach-increment-01` and `PRD-product-coach-v4-audit-redirection-01`

## Summary
Generate thin, harness-specific projections of the canonical source for GitHub
Copilot CLI, OpenCode, and Codex. A single generator (`tools/build_adapters.py`)
and per-harness templates produce `dist/<harness>/`. A capability matrix records
what each harness supports, and a limitations register records which guarantee
each missing capability costs. A conformance suite checks that the same
scenarios keep the same invariants and gate outcomes on every harness; generated
wording may differ.

## Change goal
- Configure any supported harness with the same process, principles, and gates.
- No hand-maintained harness forks.
- Measured, not assumed, equivalence of invariants and gate outcomes, with every
  harness limitation declared instead of hidden.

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
- real subagents and parallel subagents, and whether a subagent starts with a
  fresh context (required for Code Reviewer (`A8`) and QA Engineer (`A6`)
  independence);
- per-agent tool or permission profiles;
- native modes (ask/plan/agent equivalents) and whether the agent can switch them;
- native question UI tool;
- plan-approval UI;
- file-write restrictions per mode (for operational writes);
- token usage visibility to the agent;
- available models, and whether each agent/subagent can run on its own model;
- project vs user installation scope;
- security guarantees enforced by the harness itself (not by prompts): command
  execution, file and secret access, network access, destructive operations,
  MCP servers and other connectors, and confirmation of high-impact actions.

No value is assumed; unknown cells are `unverified` and block readiness.

### Limitations register (`dist/LIMITATIONS.md`, generated)
- One entry per harness and missing or partial capability: the fallback used,
  and the guarantee it loses (for example `independence: not_achieved` for
  Code Reviewer (`A8`) reviews without fresh-context subagents, or a requested
  model that cannot be honored).
- A limitation never blocks a run. The Product Coach (`A1`) reports the relevant
  limitations to the stakeholder once per session.
- Product gates and `required_mode`/`write_scope` are process controls. A
  critical security control must be enforced by the harness; the register states
  which ones each harness enforces.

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
  - also generates `agents/INDEX.md`, `dist/CAPABILITIES.md`, and
    `dist/LIMITATIONS.md`.
- Python stdlib only.

### Step 3: conformance suite (`tests/conformance/`)
- Fixed scenarios with scripted stakeholder answers:
  - `S1`: standard PRD path with one `W3` rejection;
  - `S2`: `W5` path with an `A8` rejection and parallel stories;
  - `S3`: Increment (`W8`) with a `fresh` freshness check, closed with its PID
    changes applied;
  - `S4`: Increment (`W8`) over the advisory size, with the stakeholder choosing
    to continue;
  - `S5`: harness blocks a write (expects a recorded block, no bypass, and
    escalation to `A1`);
  - `S6`: Increment (`W8`) with a freshness conflict at closure (code kept, PID
    unchanged, back to Definition (`W8.1`));
  - `S7`: Code Reviewer (`A8`) without a fresh-context subagent (expects
    `independence: not_achieved` and one stakeholder warning).
- Expected outputs: the workflow path, handoff results, document states, and
  telemetry `validate` passing.
- Comparison: invariants, workflow path, and gate outcomes must match across
  harnesses; wording differences are allowed; any other difference must be
  explained by an entry of the limitations register.
- Results are recorded per harness and model in the conformance report.

### Carried over from `PRD-product-coach-v4-project-kickoff-01` (stakeholder, 2026-11-20)
Project Kick-off (`W0`) was implemented before this PRD. Its model step works
with tiers only until the adapter mappings exist (`SD-KO-016`). This PRD
completes it:
- `adapters/<harness>/models.yaml` for `copilot`, `opencode`, and `codex`
  (`ADP-009`) is the data that Models (`W0.3`) and `tools/project_config.py
  validate` already read; no change to the kick-off tool is expected.
- Models (`W0.3`): Product Coach (`A1`) shows the tier-to-model mapping of the
  current harness and offers its concrete models (`KO-008`).
- `validate` checks concrete models against the real mappings (`AC-KO-005`,
  "model not in the adapter mapping", is today tested with fixture mappings
  only).
- `ADP-012` Each harness adapter lists its models in
  `adapters/<harness>/models.yaml`, and Models (`W0.3`) offers exactly those
  models for that harness.
- `AC-ADP-006` With the generated mappings, a kick-off in edit mode can set a
  concrete model for one agent on each harness, `tools/project_config.py
  validate` passes, and an unlisted model is rejected with its key path.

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
- `ADP-005` Without fresh-context subagents, roles run sequentially with
  separate context packs; the run continues, and every lost guarantee (such as
  Code Reviewer (`A8`) or QA Engineer (`A6`) independence) is recorded per step
  and declared in the limitations register.
- `ADP-006` `install` defaults to dry-run and never overwrites user files without
  confirmation.
- `ADP-007` The conformance suite runs scenarios `S1..S7` on each harness and
  records equivalence of invariants and gate outcomes.
- `ADP-008` `agents/openai.yaml` content moves into the Codex template.
- `ADP-009` Each harness has a `models.yaml` that maps every tier to a model ID
  verified as available on that harness.
- `ADP-010` Generated agents apply the effective model (defaults plus project
  override, per `core/models.md`) where the harness allows per-agent models, and
  fall back without blocking where it does not.
- `ADP-011` The capability matrix records the security guarantees each harness
  enforces, and `dist/LIMITATIONS.md` records every fallback and the guarantee
  it loses.

## Acceptance criteria
- `AC-ADP-001` `dist/CAPABILITIES.md` has no `unverified` cells, and each cell has a
  source link.
- `AC-ADP-002` `build --harness all` followed by `--check` passes; a manual edit in
  `dist/` makes `--check` fail.
- `AC-ADP-003` A clean install on each harness exposes a single `product-coach`
  entrypoint and the agents.
- `AC-ADP-004` `S1..S7` produce the same invariants and gate outcomes on all
  three harnesses; every other difference is explained by the limitations
  register.
- `AC-ADP-005` `dist/LIMITATIONS.md` has an entry for every capability that a
  harness lacks or supports only partially.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: conformance scenarios S1..S5 cover the stakeholder use cases
- `UX` (weight 1): n/a: no product UI; stakeholder channel covered by the interaction-modes PRD
- `Tech Lead` (weight 2): approve: capability and model research is the first story; tier mapping and fallback defined
- weighted_result: `3/3` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- iteration 2 (2026-11-20): the stakeholder accepted the refinement and set the PRD back to `READY` directly; implementation is deferred to a later session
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

## Refinement record (2026-11-20)
- Origin: `PRD-product-coach-v4-audit-redirection-01` (audit `AUD-04`, `AUD-10`;
  `SD-RED-009`, `SD-RED-010`) and `PRD-product-coach-increment-01`.
- Changes: equivalence of invariants and gate outcomes instead of identical
  behavior; limitations register; fresh-context and security dimensions in the
  capability matrix; `ADP-005`, `ADP-007`, `ADP-011`; scenarios `S3`, `S6`, `S7`;
  `AC-ADP-004`, `AC-ADP-005`.
- State: `READY -> TO REFINE` (acceptance criteria changed). A new Readiness
  (`W3`) vote is required.

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Section "Executive summary", portability sentence | "The same process, principles, gates, and contracts must run identically on any supported harness (GitHub Copilot CLI, OpenCode, Codex) regardless of the underlying model." | "The same process, principles, gates, and contracts must hold on any supported harness (GitHub Copilot CLI, OpenCode, Codex) regardless of the underlying model; every harness limitation is declared." |
| MODIFY | `P-09` | "`P-09` **Harness and model agnosticism**: semantics are defined once and projected into each harness; gates do not depend on host capabilities." | "`P-09` **Harness and model agnosticism**: semantics are defined once and projected into each harness; gates do not depend on host capabilities, and every guarantee a harness cannot provide is declared, never hidden." |
| MODIFY | `UC-008` | "`UC-008` The same setup is configured on Copilot CLI, OpenCode, or Codex and behaves the same." | "`UC-008` The same setup is configured on Copilot CLI, OpenCode, or Codex and keeps the same invariants and gate outcomes, with its limitations declared." |
| MODIFY | Section "Harness portability", gates bullet | "Same gates, contracts, limits, and outputs on every harness and model." | "Same invariants, gates, contracts, and limits on every harness and model; generated wording may differ." |
| MODIFY | Section "Harness portability", degradation bullet | "Graceful degradation: without real subagents, roles run sequentially with separate context packs and identical outputs." | "Graceful degradation: without fresh-context subagents, roles run sequentially with separate context packs; the run continues, and lost guarantees (such as `A8`/`A6` independence) are recorded and declared in the limitations register." |
| ADD | Section "Harness portability", capability matrix | - | "The capability matrix also records fresh-context subagents and the security guarantees enforced by each harness. A generated limitations register lists every fallback and the guarantee it loses." |
| MODIFY | `NFR-001` | "`NFR-001` Portability: identical semantics across supported harnesses and models." | "`NFR-001` Portability: the same invariants, contracts, and gate outcomes across supported harnesses and models; generated wording may differ, and every capability gap is declared." |
| MODIFY | `NFR-005` | "`NFR-005` Graceful degradation without real subagents." | "`NFR-005` Graceful degradation without real subagents: the run continues, and any lost guarantee is recorded and reported once per session." |
| MODIFY | `R-002` | "`R-002` Harness capability differences (subagents, tools, file access) may cause behavioral drift. Mitigation: capability matrix and sequential fallback with identical outputs." | "`R-002` Harness capability differences (subagents, tools, file access) may cause behavioral drift. Mitigation: capability matrix, limitations register, conformance on invariants and gate outcomes, and recorded `independence`." |

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-harness-adapters-01`
