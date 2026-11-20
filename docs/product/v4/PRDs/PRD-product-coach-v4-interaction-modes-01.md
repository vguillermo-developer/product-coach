# PRD - Product Coach v4 Interaction Modes (01)

## Metadata
- id: `PRD-product-coach-v4-interaction-modes-01`
- slug: `product-coach-v4-interaction-modes`
- sequence: `01`
- state: `DONE` (`READY -> QA -> DONE` on 2026-11-20; `acceptance_basis=delegated`)
- implementation pre-authorization: granted (`2026-11-20`, stakeholder go-ahead: implement every pending PRD sequentially)
- owner: `product-coach`
- date: `2026-11-19` (refined `2026-11-20`)
- pid_ref: `docs/product/v4/PID.md@0599140f978fd9775352526e2e8760a6a68dea53` (replaces `pid_baseline_from`/`pid_baseline_to`: `@2026-11-19-ready`)
- pid_ref_history: [`docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7`]
- coverage_delta: `partial` (`FR-036..FR-040`, `NFR-010`, `DD-012`, `UC-012`, `Q-007`)
- depends_on: `PRD-product-coach-v4-workflows-handoffs-01`

## Summary
Let agents use the `ask`, `plan`, and `agent` interaction modes and switch between
them autonomously as each workflow step requires. Execution permissions and
approvals are delegated entirely to the harness: Product Coach changes mode, and
the harness decides whether a write or command runs, prompts, or is blocked.
Define how `A1` talks to the stakeholder: native question UI when available, `ask`
mode for longer conversations, and plain text as the fallback. Modes are abstract
profiles; the adapters PRD maps them to each harness.

## Change goal
- Each step works in the mode that fits its purpose (plan before acting, act when
  implementing, converse when interacting).
- No permission logic is duplicated inside Product Coach; the harness
  configuration is the single source of truth for what is allowed.
- The stakeholder gets the best interaction channel each harness and model offers.

## Current gap
- v3 has no notion of modes; write access is controlled by `phase_lock` and
  confirmation checkpoints only.
- Questions to the stakeholder are always plain text, even when a native question
  UI exists.

## Scope included
### Mode profiles (`core/modes.md`)
| Mode | Intent | Output |
|---|---|---|
| `ask` | Converse and answer, without changing files | conversation, answers |
| `plan` | Analyze and produce a plan or review, without changing product or code files | plan or review artifact |
| `agent` | Change files and run commands within `write_scope` | changes + report |

- `write_scope`: `docs` (`docs/product/**`), `tmp` (`.productcoach/tmp/**`), `code`
  (story `boundaries`).
- Modes and `write_scope` express intent and responsibility, not a security
  boundary (`NFR-010`).

### Switching rules
- Agents switch modes autonomously, up or down, on entering a step whose
  `required_mode` differs from the current one. No stakeholder prompt is issued
  by Product Coach for a mode change.
- Permissions belong to the harness:
  - "allow all": the switch and the following actions are transparent;
  - restricted: the harness prompts the stakeholder or blocks the action, as
    configured.
- If the harness blocks an action:
  - the agent stops that action and records `permission_outcome=blocked_by_harness`;
  - it does not retry through another tool or path to bypass the block;
  - it escalates through the normal chain to `A1`, who informs the stakeholder
    and offers options (for example, adjust the harness configuration, or perform
    the step manually).
- Product gates stay separate: the stakeholder go-ahead before Implementation
  (`W5`) and before Increment implementation (`W8.4`) is a product decision
  collected by `A1`, regardless of harness permissions.
- If the harness offers no way to switch mode programmatically, the agent behaves
  according to the `required_mode` intent within whatever mode the harness is in.
  The actual harness mode is recorded when it can be detected.

### Stakeholder interaction channel
- Selection order:
  1. `native_ui` for closed or short questions, when the harness exposes a
     question tool and the model supports it; 1–3 questions per turn, with a
     recommended option first;
  2. `ask` mode for open or long conversations (`W1` discovery, `W7` review);
  3. `text` as the fallback.
- Plan approval: the `W4` plan summary is presented with native plan-approval UI
  when available; otherwise as an explicit yes/no question.
- Only `A1` uses a stakeholder channel.

### Operational writes
- Telemetry events and tmp artifacts are written when needed, switching mode if
  required.
- If the harness blocks the write, the items travel in `handoff.v1.pending_events`
  and the next step that can write persists them. A handoff with `pending_events`
  is not complete until they are persisted.
- No storage can guarantee that nothing is ever lost (for example when a session
  is interrupted before persistence). Losses must therefore be detectable:
  `tools/telemetry.py validate` reports unclosed steps and announced
  `pending_events` that were never persisted.

### Telemetry fields (consumed by the observability PRD)
`mode`, `required_mode`, `mode_switch` (`none` | `switched`), `permission_outcome`
(`allowed` | `blocked_by_harness`), `interaction_channel`.

## Scope excluded
- Any permission, approval, or sandbox management inside Product Coach.
- Per-harness implementation of switching and question tools
  (`PRD-...-harness-adapters-01`).
- `automatic` runtime mode (still out of scope).

## Requirements
- `MODE-001` `core/modes.md` defines the three profiles and `write_scope`.
- `MODE-002` Every agent and workflow step references a mode from `core/modes.md`.
- `MODE-003` Agents switch modes autonomously; Product Coach never asks the
  stakeholder for a mode change.
- `MODE-004` Product Coach contains no permission or approval logic; it relies on
  the harness.
- `MODE-005` Harness-blocked actions are recorded, never bypassed, and escalated
  to `A1`.
- `MODE-006` `A1` selects the interaction channel by the selection order, and no
  other agent uses one.
- `MODE-007` Plan approval before `W5` uses native UI when available.
- `MODE-008` Operational writes blocked by the harness travel as
  `pending_events` until a later step persists them; losses are detectable by
  `validate`.
- `MODE-009` Mode switches, blocked actions, and channel use are recorded in
  telemetry.

## Acceptance criteria
- `AC-MODE-001` On a harness in "allow all", a scenario where `A4` plans in `plan`
  and `A5` implements in `agent(code)` after the product go-ahead runs with no
  extra stakeholder prompts.
- `AC-MODE-002` On a restricted harness, the same scenario shows the harness's own
  prompts or blocks; a block is recorded, not bypassed, and escalated to `A1`.
- `AC-MODE-003` No runtime file contains instructions to request permission for a
  mode change.
- `AC-MODE-004` Closed questions use native UI where available; open discovery
  uses `ask`.
- `AC-MODE-005` With writes blocked, telemetry events travel via
  `pending_events` and are persisted by the next step that can write; in a run
  interrupted before persistence, `validate` reports the missing events.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: Q-007 resolved by the stakeholder; channel policy matches expectations
- `UX` (weight 1): approve: native UI first, ask for long conversations, text fallback
- `Tech Lead` (weight 2): approve: no permission logic inside Product Coach; mapping is delegated to the adapters PRD
- weighted_result: `4/4`
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-MODE-001` The current harness mode cannot always be detected. Mitigation: the
  step self-declares the intended mode, and the detected mode is recorded when
  available.
- `R-MODE-002` "Allow all" setups let an agent exceed its step. Mitigation: scope
  discipline (`NFR-010`) and `A8` checks of story boundaries.

## References and traceability
- PID: Interaction modes section, `FR-036..FR-040`, `NFR-010`, `DD-012`, `R-009`,
  `R-010`, `Q-007` (resolved: autonomous switching, harness-managed permissions).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-MODE-001` Should `A6` run tests in `agent(tmp)`, or does it need a dedicated
  `execute` profile? Resolved: `agent(tmp)`, because the harness governs command
  execution anyway.

## Refinement record (2026-11-20)
- Origin: `PRD-product-coach-v4-audit-redirection-01` (audit `AUD-05`,
  `SD-RED-011`) and `PRD-product-coach-increment-01` (step renumbering).
- Changes: `MODE-008` and `AC-MODE-005` promise detectable losses instead of "no
  loss"; go-ahead reference moves from `W8.2` to Increment implementation
  (`W8.4`).
- State: stays `READY`. The change narrows a guarantee to what can be achieved
  and adds no scope; approved by the stakeholder on 2026-11-20.
- `write_scope=integration` (Tech Lead (`A4`) merging parallel stories) is
  defined by `PRD-product-coach-v4-audit-redirection-01`.

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | `FR-040` | "`FR-040` Operational writes (telemetry, temporary artifacts) are never lost: if the harness blocks them, they travel in the handoff and the next step that can write persists them." | "`FR-040` Operational writes (telemetry, temporary artifacts) blocked by the harness travel in the handoff as `pending_events` until a later step persists them. Losses, such as an interruption before persistence, are detectable by `validate`." |
| MODIFY | Section "Interaction modes", Operational writes, second bullet | "If the harness blocks the write, the step returns the pending items in its handoff (`pending_events`), and the next step that can write persists them. No event may be lost." | "If the harness blocks the write, the step returns the pending items in its handoff (`pending_events`), and the next step that can write persists them. Events that are never persisted are reported by `validate`." |

## Freshness check record
- `2026-11-20` Technical Design & Planning (`W4.6`), before the go-ahead
  (`python3 tools/pid_freshness.py check`): `pid_ref` `18b83e9`; current PID
  commit `0599140f978fd9775352526e2e8760a6a68dea53`; PID changed by two closed
  PRDs (`PRD-product-coach-increment-01`, `bd59d4b`;
  `PRD-product-coach-v4-audit-redirection-01`, `0599140`); both operations
  `pass` -> `rebased`. Semantic check (Product Owner (`A2`)): those PRDs changed
  `W8`, the PID baseline, naming, roles and executions, the git policy, and the
  `write_scope` bullet of "Interaction modes"; `FR-040` and the Operational
  writes bullet are unchanged, and no `after` text of this PRD contradicts the
  current PID. `pid_ref` updated to `0599140`; the old ref moved to
  `pid_ref_history`.
- `2026-11-20` Review & Acceptance (`W7.2`) closure check: `pid_ref`
  `0599140f978fd9775352526e2e8760a6a68dea53`; current PID commit
  `0599140f978fd9775352526e2e8760a6a68dea53`; result `fresh` (PID unchanged and
  clean; 2 operations `pass`, 0 failing); semantic check not required.

## Implementation record
Implemented on `2026-11-20` (Implementation (`W5`)) by a single agent that
emulated the roster sequentially (`sequential_pack`, bootstrap): independence of
the Code Reviewer (`A8`) review and the QA Engineer (`A6`) validation was
`not_achieved` for this run and is left to the coordinator. No code was
committed.

### Summary
- `MODE-001`: `core/modes.md` replaces the stub (status `ready`): profiles
  `ask`/`plan`/`agent`, write scopes `none`/`docs`/`tmp`/`code`/`integration`
  (`config` noted as added by `PRD-product-coach-v4-project-kickoff-01`),
  switching rules, harness-blocked actions, the no-programmatic-switch fallback,
  product gates independent from permissions, the stakeholder interaction
  channel, plan approval, operational writes, and telemetry fields.
- `MODE-002`: the frontmatter lists of `core/modes.md` are the single source of
  mode values; `tools/check_layout.py` validates every agent
  `default_mode`/`allowed_modes`, every step `required_mode`/`write_scope`, the
  table rows of `core/modes.md`, and the telemetry enums against them.
- `MODE-003`/`AC-MODE-003`: `tools/check_layout.py` fails when a runtime file
  (`SKILL.md`, `core`, `skills`, `agents`, `workflows`) instructs requesting
  permission for, or asking the stakeholder for, a mode change.
- `MODE-004`/`MODE-005`: `on_permission_blocked` (stop, record
  `blocked_by_harness`, `retry_via_other_tool=False`, escalation path to `A1`,
  options for the stakeholder); `agents/product-coach.md` Escalation.
- `MODE-006`/`MODE-007`: `select_channel`, `native_ui_turns`,
  `plan_approval_channel`; `agents/product-coach.md` Stakeholder interaction;
  `skills/clarify-and-brief` Question channel.
- `MODE-008`: `handoff.v1` `pending_events_persisted` and
  `pending_events_carried`, rule `HO-006`; `pending_events_outstanding`;
  `walkthrough` reports outstanding `pending_events` and fails a completed run
  that still has them.
- `MODE-009`: `telemetry_event.v1` fields `mode`, `required_mode`,
  `mode_switch`, `permission_outcome`, `interaction_channel` (fields only);
  `skills/record-telemetry` records them and the `mode_switch` and
  `permission_blocked` events.
- `mode_transition` and `mode_walkthrough` replay workflow steps under a harness
  configuration (`AC-MODE-001`, `AC-MODE-002`).

### Files
- Core: `core/modes.md`, `core/schemas/handoff.v1.yaml`,
  `core/schemas/telemetry_event.v1.yaml`, `core/schemas/workflow.v1.yaml` and
  `core/schemas/agent.v1.yaml` (descriptions point to `core/modes.md`),
  `core/operational-artifacts.md` (`write_scope=config` attributed to the
  kick-off PRD).
- Agents and skills: `agents/product-coach.md` (Escalation, Stakeholder
  interaction), `skills/record-telemetry/SKILL.md`,
  `skills/clarify-and-brief/SKILL.md`.
- Workflows: `workflows/README.md` (Steps, modes, and write scope).
- Tools: `tools/check_layout.py`, `tools/workflow_rules.py`.
- Tests: `tests/modes/__init__.py`, `tests/modes/test_modes.py` (25 tests).
- `MANIFEST.md` (layout and tool descriptions), `docs/product/v4/PID.md` (PID
  changes, see Closure record).

### Decisions
- `D-1` Single source: `core/modes.md` frontmatter lists `modes`,
  `write_scopes`, `mode_switch_values`, `permission_outcomes`, and
  `interaction_channels`. The previous hard-coded `MODE_RE`/`WRITE_SCOPES` of
  `tools/check_layout.py` are derived from them, so the kick-off PRD adds
  `config` in one place.
- `D-2` `none` is listed as a `write_scope` (every `ask`/`plan` step uses it);
  `config` is not added. `core/operational-artifacts.md` attributed
  `write_scope=config` to this PRD; corrected to
  `PRD-product-coach-v4-project-kickoff-01`, which defines it (`SD-KO-009`).
- `D-3` `MODE-002` is enforced through the validated mode values. Agents are not
  required to load `core/modes.md` (their bodies already state the blocked-action
  rule), so agent context packs do not grow and `agents/INDEX.md` is unchanged.
- `D-4` Persistence of `pending_events` is recorded by a later handoff:
  `pending_events_persisted` (persisted) or `pending_events_carried` (the step
  could not write either and carries them, which moves the obligation). A
  handoff with `pending_events` is complete only after one of them (`HO-006`).
  `tools/telemetry.py validate` stays in `PRD-product-coach-v4-observability-01`;
  `pending_events_outstanding` gives the same answer over handoff records.
- `D-5` `mode` and `required_mode` use the effective form `agent(<write_scope>)`.
  A change of `write_scope` (for example `agent(tmp)` -> `agent(code)`) is a
  switch. Without a programmatic switch, `mode_switch=none` and `mode` is the
  detected harness mode, omitted when it cannot be detected (`R-MODE-001`).
- `D-6` Channel selection: a closed or short question without native UI falls
  back to `text` (not `ask`); an open or long one uses `ask`, or `text` when the
  harness has no `ask` mode (optional argument). Plan approval without the native
  plan-approval UI is a yes/no question over the channel of a closed question.
- `D-7` Options offered by `A1` after a harness block: adjust the harness
  configuration and resume, or perform the step manually.
- `D-8` `AC-MODE-003` is a line-based scan with five patterns (request
  permission/approval/consent for a mode change, ask the stakeholder to switch
  mode, a mode change requires approval, ask after switching mode, confirm the
  mode change). Lines with a negation (`never`, `not`, `no`, `without`) and
  context phrases such as "in `ask` mode" are not violations; `MODE-` ids are not
  modes. One existing line violated `MODE-003` (`skills/clarify-and-brief`: "ask
  them to switch harness or mode"); it now says so and continues on the best
  available channel.
- `D-9` `AC-MODE-001`/`AC-MODE-002` are verified at the rules level by
  `mode_walkthrough`: every agent starts in its `default_mode`, switches
  autonomously, Product Coach prompts only for product gates, a restricted
  harness produces its own prompts or blocks, and a block stops the run and
  escalates to `A1`. Harness mapping stays in
  `PRD-product-coach-v4-harness-adapters-01`.

### Test results
- `python3 tools/check_layout.py`: OK (2620 checks).
- `python3 tools/build_adapters.py --check`: OK.
- `python3 -m unittest discover -s tests -t .`: 141 tests OK (25 new in
  `tests/modes/test_modes.py`): `AC-MODE-001` (`test_ac_mode_001_allow_all`),
  `AC-MODE-002` (`test_ac_mode_002_*`), `AC-MODE-003`
  (`ModesCheckerTest`, seeded violations in a skill, an agent, a workflow, and
  core), `AC-MODE-004` (`test_ac_mode_004_selection_order`), `AC-MODE-005`
  (`test_ac_mode_005_*`).

## Closure record
- PID commit used by the closure freshness check:
  `0599140f978fd9775352526e2e8760a6a68dea53` (`W7.2`, `fresh`).
- PID changes applied to the working tree on `2026-11-20`
  (`python3 tools/pid_freshness.py status`: 2 `applied`, 0 `pending`, 0
  `unknown`; operation 2 is section-level and was also confirmed by hand):

| # | Op | Target | Final ID | Status |
|---|---|---|---|---|
| 1 | MODIFY | `FR-040` | `FR-040` | applied |
| 2 | MODIFY | Section "Interaction modes", Operational writes, second bullet | - | applied |

- No PID item outside the table was edited.
- State `READY -> QA`. Code Reviewer (`A8`) and QA Engineer (`A6`) gates,
  stakeholder acceptance (`W7.1`), `QA -> DONE`, and the closure commit are left
  to the coordinator.

### Gates and closure (2026-11-20)
- Code Reviewer (`A8`), independent subagent: 3 findings, fixed by the
  coordinator: the AC-MODE-003 check missed wrapped lines and common phrasings
  and its negation filter was too broad (now scans joined paragraphs per clause,
  keeps "in X mode" when it is what a permission request asks for); the channel
  fallback text contradicted `select_channel` (closed or short questions fall
  back to `text`); `mode_walkthrough` always took an actor's first entry in a
  step (an ambiguous entry now needs `required_mode`/`write_scope`). Tests added.
- QA Engineer (`A6`): `check_layout.py` OK (2620 checks), `build_adapters.py
  --check` OK, 143 unit tests OK.
- Review & Acceptance (`W7.1`): delegated by the stakeholder ("continue
  implementing", 2026-11-20). `W7.2` closure check `fresh`; PID changes applied.
  `QA -> DONE`.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-interaction-modes-01`
