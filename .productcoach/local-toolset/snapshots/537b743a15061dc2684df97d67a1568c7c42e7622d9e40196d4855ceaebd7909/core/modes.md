---
id: core-modes
kind: core
title: Interaction modes
status: ready
owner_prd: PRD-product-coach-v4-interaction-modes-01
canonical_for: [modes, write-scopes, mode-switching, harness-permissions, stakeholder-channel, operational-writes]
modes: [ask, plan, agent]
write_scopes: [none, docs, tmp, code, integration, config]
mode_switch_values: [none, switched]
permission_outcomes: [allowed, blocked_by_harness]
interaction_channels: [native_ui, ask, text]
---

# Interaction modes

Modes are abstract capability profiles, not harness features. The canonical
source declares them; each harness adapter maps them to its native mechanisms
(`PRD-product-coach-v4-harness-adapters-01`). Modes and `write_scope` express
**intent and responsibility**, not a security boundary: a step never does work
outside its declared mode and `write_scope` (`NFR-010`).

The frontmatter lists of this file (`modes`, `write_scopes`,
`mode_switch_values`, `permission_outcomes`, `interaction_channels`) are the
single source of these values. `tools/check_layout.py` validates every agent
`default_mode`/`allowed_modes`, every workflow step `required_mode`/`write_scope`,
and the telemetry enums against them (`MODE-002`).

## Profiles
| Mode | Intent | Output |
|---|---|---|
| `ask` | Converse and answer, without changing files | Conversation, answers |
| `plan` | Analyze and produce a plan or review, without changing product or code files | Plan or review artifact |
| `agent` | Change files and run commands within a `write_scope` | Changes and a report |

An agent mode is written with its scope, `agent(<write_scope>)`, for example
`agent(code)`.

## Write scopes
| `write_scope` | Covers | Used by |
|---|---|---|
| `none` | No product, code, or configuration file; operational writes only | Every `ask` and `plan` step |
| `docs` | `docs/product/**` (PID and PRDs) | Product Owner (`A2`) |
| `tmp` | `.productcoach/tmp/**` and other operational artifacts; running tests and checks without editing code | Product Coach (`A1`), UX (`A3`), Tech Lead (`A4`), QA Engineer (`A7`) |
| `code` | The `boundaries` of the current story only (in a story worktree for parallel stories) | Software Engineer (`A5`), Frontend Engineer (`A6`) |
| `integration` | Merging parallel story branches into the main working tree | Tech Lead (`A4`) only |
| `config` | `.productcoach/config.yaml` and `<standards.path>/**` (the project standard files) | Product Coach (`A1`) and Tech Lead (`A4`), in Write and validate (`W0.6`) only |

- `integration`: the same integration activity of the Tech Lead (`A4`) includes
  managing the temporary worktrees and branches of parallel stories (creating
  the base branch `pc/<work-id>/base` and the story worktrees, removing them
  after integration) and a code commit only with a recorded
  `commit_authorization` (`PRD-product-coach-v4-audit-redirection-01`,
  `workflows/W5-implementation.md`, Git policy).
- `config` (`PRD-product-coach-v4-project-kickoff-01`): the project
  configuration, written only in Project Kick-off (`W0`) after the stakeholder
  approval in Review and approval (`W0.5`), or on the `defaults` path chosen in
  Path choice (`W0.2`). `A1` writes `.productcoach/config.yaml`; `A4` writes the
  project standard files under `standards.path` (default
  `docs/engineering/standards/`). Every `agent` step of `W0` uses `config`
  (`tools/check_layout.py`). No other `write_scope` covers configuration files.

No `write_scope` allows committing code to the stakeholder's branches without a
recorded stakeholder authorization (`stakeholder_decision: commit_authorization`).
The only commit there without it is the closure commit of the Product Owner
(`A2`), which contains only the PID and the closed PRD (`core/document-model.md`,
Git policy). `code` in a parallel story includes the operational, local commit of
the finished story on its own temporary branch `pc/<work-id>/<story-id>`, inside
its worktree; that branch is never pushed and is removed after integration.

## Where modes are declared
- Every agent declares a `default_mode` and its `allowed_modes`
  (`core/schemas/agent.v1.yaml`).
- Every workflow step declares a `required_mode` and a `write_scope`: `none` for
  `ask` and `plan`, one of the other values for `agent`
  (`core/schemas/workflow.v1.yaml`). The actor's `allowed_modes` contain the
  resulting mode.

## Switching rules
- Agents switch modes autonomously, up or down, on entering a step whose
  required mode (including its `write_scope`) differs from the current one
  (`mode_transition` in `tools/workflow_rules.py`). Product Coach (`A1`) never
  issues a stakeholder prompt for a mode change (`MODE-003`).
- Permissions belong to the harness (`MODE-004`). Product Coach contains no
  permission, approval, or sandbox logic; the harness configuration is the single
  source of truth for what is allowed:
  - "allow all": the switch and the following actions are transparent;
  - restricted: the harness itself prompts the stakeholder or blocks the action,
    as configured.
- When the harness blocks an action (`MODE-005`, `on_permission_blocked` in
  `tools/workflow_rules.py`):
  1. the agent stops that action;
  2. it records a `permission_blocked` event with
     `permission_outcome=blocked_by_harness`;
  3. it never retries the action through another tool, path, or command to
     bypass the block;
  4. it escalates through the normal chain (`escalation_target`) to Product
     Coach (`A1`), who informs the stakeholder and offers options, for example
     adjusting the harness configuration and resuming, or performing the step
     manually.
- When the harness offers no way to switch mode programmatically, the agent
  behaves according to the intent of the step's required mode within whatever
  mode the harness is in, and records the actual harness mode when it can be
  detected (`R-MODE-001`).
- Product gates are separate from permissions: the stakeholder go-ahead before
  Implementation (`W5`), collected in Freshness and go-ahead (`W4.6`), and before
  Increment implementation (`W8.4`), collected in Simplified readiness (`W8.2`),
  is a product decision collected by Product Coach (`A1`)
  (`core/invariants.md`). "Allow all" never skips it, and a harness approval
  never replaces it.

## Stakeholder interaction channel
Only Product Coach (`A1`) uses a stakeholder channel (`P-01`, `MODE-006`); other
agents escalate. `A1` selects the channel in this order (`select_channel` in
`tools/workflow_rules.py`):

| Order | `interaction_channel` | When |
|---|---|---|
| 1 | `native_ui` | Closed or short questions, when the harness exposes a question tool and the model supports it; 1-3 questions per turn, recommended option first |
| 2 | `ask` | Open or long conversations, for example Intake & Discovery (`W1`) and Review & Acceptance (`W7`) |
| 3 | `text` | Fallback: plain-text questions when neither applies or the native tool fails |

- When a channel is not available or fails, `A1` continues without comment:
  closed or short questions fall back to `text`; open or long conversations fall back to `text` when `ask` is not available.
- Plan approval (`MODE-007`): the Technical Design & Planning (`W4`) plan summary
  is presented in Freshness and go-ahead (`W4.6`) with the native plan-approval UI
  when available; otherwise as an explicit yes/no question over the selected
  channel. The answer is recorded as `stakeholder_decision: go_ahead`.
- `A1` records the `interaction_channel` of every stakeholder interaction.

## Operational writes
- Operational writes (telemetry events, handoff records, progress files,
  temporary context) are allowed in every mode and every step, including the
  `ask` steps and the `plan`-only agents such as Code Reviewer (`A8`); the agent
  switches mode when the harness requires it. They never widen the step's
  `write_scope` for product or code files.
- When the harness blocks one, the items travel in `handoff.v1.pending_events`
  (`MODE-008`). The next step that can write persists them and lists the earlier
  handoff in `pending_events_persisted`; a step that cannot write either carries
  them in its own `pending_events` and lists the earlier handoff in
  `pending_events_carried`.
- A handoff with `pending_events` is not complete until a later step persists
  them (`HO-006`). No work item closes with outstanding `pending_events`.
- No storage can guarantee that nothing is ever lost, for example when a session
  is interrupted before persistence. Losses are detectable instead:
  `tools/telemetry.py validate` (`PRD-product-coach-v4-observability-01`)
  reports unclosed steps and announced `pending_events` that were never
  persisted; over handoff records, `pending_events_outstanding` in
  `tools/workflow_rules.py` gives the same answer.

## Telemetry fields
Recorded through `skills/record-telemetry` (`core/schemas/telemetry_event.v1.yaml`,
`MODE-009`); reports are owned by `PRD-product-coach-v4-observability-01`.

| Field | Values | Meaning |
|---|---|---|
| `mode` | `ask`, `plan`, `agent(<write_scope>)` | Mode the step ran in; without a programmatic switch, the detected harness mode, omitted when it cannot be detected |
| `required_mode` | `ask`, `plan`, `agent(<write_scope>)` | Required mode of the step |
| `mode_switch` | `none`, `switched` | Whether the agent switched mode on entering the step |
| `permission_outcome` | `allowed`, `blocked_by_harness` | Outcome of the harness for the step's actions |
| `interaction_channel` | `native_ui`, `ask`, `text` | Channel of a stakeholder interaction (`A1` only) |

Events: `mode_switch` on every switch, and `permission_blocked` on every action
blocked by the harness (`core/schemas/workflow.v1.yaml`, `telemetry_event_types`).
