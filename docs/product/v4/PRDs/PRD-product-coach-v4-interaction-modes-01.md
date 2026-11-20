# PRD - Product Coach v4 Interaction Modes (01)

## Metadata
- id: `PRD-product-coach-v4-interaction-modes-01`
- slug: `product-coach-v4-interaction-modes`
- sequence: `01`
- state: `READY` (refined on 2026-11-20, see [Refinement record](#refinement-record-2026-11-20))
- owner: `product-coach`
- date: `2026-11-19` (refined `2026-11-20`)
- pid_ref: `docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7` (replaces `pid_baseline_from`/`pid_baseline_to`: `@2026-11-19-ready`)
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

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-interaction-modes-01`
