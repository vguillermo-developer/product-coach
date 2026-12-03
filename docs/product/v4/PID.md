# PID - Product Coach Skillset v4

## Metadata
- Area: `product-coach` skillset (skills, agents, workflows, harness adapters, observability)
- Target version: `v4`
- State: `READY`
- baseline: `accepted` (all eight PRDs of `target_scope` are `DONE` on
  `2026-12-02`; the last, `PRD-product-coach-v4-harness-adapters-01`, closes on
  `documentary-static-synthetic-v2`, not observed native compatibility.
  Separate future GUI/export DRAFTs are outside this initial breakdown.)
- target_scope: the PRDs of the section "PRD breakdown"
- Readiness: stakeholder declared readiness to start PRD work on `2026-11-19`.
  `Q-007` resolved by the stakeholder on `2026-11-19`: mode switching is
  autonomous, and permissions are delegated to the harness.
  `Q-008`..`Q-010` (model assignment) confirmed by the stakeholder on `2026-11-19`.
  `Q-011` (project kick-off `W0`) confirmed by the stakeholder on `2026-11-19`.
- Type: `PID` (canonical area specification once `READY`)
- Date: `2026-11-19`
- Language: `en` (existing Spanish v2/v3 docs remain as-is)
- Baseline from: `docs/product/v3/PID.md` (`READY`, manifest `3.0.0`)
- Supersedes on `READY`: `docs/product/v3/PID.md`

## Executive summary
v4 transforms `product-coach` from a single monolithic skill into a portable set of
**skills, agents, and workflows** for agile digital product development. The same
process, principles, gates, and contracts must hold on any supported harness
(GitHub Copilot CLI, OpenCode, Codex) regardless of the underlying model; every
harness limitation is declared.

The user acts as the **business stakeholder** of an agile team. The stakeholder only
talks to Product Coach. A product team turns stakeholder feedback into requirements
and documentation (PID/PRD). A development team designs, implements, and reviews.
Validation is split between technical (QA) and functional (PO) validation. Finally,
the stakeholder reviews and accepts the result.

Built-in, local, harness-agnostic observability records the traceability and
iteration count of every workflow step. This shows which steps cause unwanted
rework, so the system can be improved.

## Problem
- v3 is a single skill with internal modules: one large kernel owns routing, every
  phase, and every role. This hurts role isolation, makes context loading heavy,
  and couples the process to how one model follows one long instruction set.
- Behavior depends on the harness: telemetry paths are tied to Codex
  (`~/.codex/...`), and there is no defined way to configure Copilot or OpenCode
  with equivalent semantics.
- Definition and delivery are blurred: the PO both structures raw stakeholder input
  and writes requirements; the Tech Lead both plans and approves code.
- `lite`/`full` flow modes and Change Contracts exist only to control token cost in a
  monolithic runtime; with separated agents and skills they add complexity without
  product value.
- Rejections between phases do not require actionable feedback, so loops can repeat
  the same mistake.
- Telemetry measures tokens but not process quality: it cannot show which step
  repeatedly causes iterations, or which gate lets problems escape.

## Product goal
Provide a portable agile product-development system where:
- the stakeholder has a single interlocutor (Product Coach);
- every role is a well-defined agent with explicit mission, decision rights, and
  limits;
- every phase is a declarative workflow with explicit entry, exit, and handoff
  contracts;
- every rejected handoff carries feedback that prevents the same failure;
- PID and PRD remain the only sources of truth;
- process quality is observable locally and comparable across harnesses and models.

## Guiding principles
- `P-01` **Single stakeholder interface**: the stakeholder only interacts with
  Product Coach; no other agent talks to the stakeholder directly.
- `P-02` **Outcome over output**: requirements express user and business outcomes
  with verifiable acceptance criteria.
- `P-03` **Evidence first**: every relevant decision has evidence, owner, and
  confidence.
- `P-04` **Single source of truth**: the PID is the accepted current
  specification; PRDs carry pending and historical deltas, applied to the PID when
  they close; git holds the implementation; everything else is operational and
  temporary.
- `P-05` **Separation of concerns**: product definition, technical design,
  implementation, review, and validation are owned by different roles. A role is a
  responsibility, not necessarily a separate agent execution; code review and
  validation run in an independent context.
- `P-06` **Explicit handoffs**: every boundary between workflows uses a structured
  handoff with explicit accept/reject.
- `P-07` **Feedback that changes the next attempt**: a rejection is only valid
  if it includes actionable feedback.
- `P-08` **Bounded loops**: every loop has a limit and an escalation path.
- `P-09` **Harness and model agnosticism**: semantics are defined once and projected
  into each harness; gates do not depend on host capabilities, and every guarantee
  a harness cannot provide is declared, never hidden.
- `P-10` **Measure to improve**: the process observes itself and produces signals for
  future PRDs.
- `P-11` **Input fidelity**: never turn stakeholder gaps into requirements silently.

## Scope included
- Split of the current skill into layered artifacts:
  1. **Core**: principles, document model, states, invariants, shared schemas
     (`intake_packet`, `handoff`, `rejection_feedback`, `vote`, `telemetry_event`).
  2. **Skills**: small reusable capabilities used by agents.
  3. **Agents**: role definitions (`A1..A8`) referencing the skills they may use.
  4. **Workflows**: declarative phase definitions `W0..W8` with entry/exit criteria,
     participants, gates, and handoff boundaries.
  5. **Harness adapters**: thin projections for Copilot CLI, OpenCode, and Codex,
     generated from the core.
  6. **Observability**: local, generic telemetry and process-quality metrics.
- New agent `A8` Code Reviewer.
- Re-scoped responsibilities for `A1` Product Coach, `A2` PO, `A4` Tech Lead, and
  `A7` QA.
- Default engineering standards owned by the Tech Lead and overridable by the
  target project.
- Temporary technical stories as workflow artifacts.
- Mandatory structured rejection feedback for every rejected handoff.
- Updated anti-loop limits, including `MAX_REVIEW_CYCLES=2`.
- Generic telemetry, not tied to any harness.
- Interaction modes (`ask`, `plan`, `agent`) that agents switch autonomously, with
  execution permissions delegated to the harness, plus a stakeholder interaction
  channel policy.
- Per-agent model assignment: Product Coach ships default model tiers per agent,
  projects can override them to test different setups, and telemetry records the
  model used.
- Project kick-off (`W0`): a guided, repeatable initialization of the per-project
  configuration (model assignment and engineering standards). The configuration
  must exist before any other workflow runs in the project.

## Scope excluded
- `automatic` runtime mode (remains interactive only).
- Agent DocIR / machine-first documentation
  (`docs/product/v3/PRDs/PRD-product-coach-agent-doc-ir-token-savings-01.md`
  stays `DRAFT` as a future improvement).
- Remote or exported observability (e.g. OpenTelemetry collectors, dashboards).
- Harnesses other than Copilot CLI, OpenCode, and Codex.
- Dynamic capability-based agent matching (the catalog remains a static registry).
- Rewriting historical v2/v3 documents (except editorial errata).
- Comparative evaluation against the native harness or v3; risk classes; monetary cost.

## Removed from v3
- `lite` / `full` flow modes, risk `R`, `flow-selection` policy, `E_lite`/`E_full`,
  and `flow-decision.json`.
- Change Contract and its states. Increments (`W8`) use an increment PRD instead: a
  PRD type pinned to a PID commit, with its own simplified states.
- Code-review gate ownership by the Tech Lead (moves to `A8`).
- Codex-specific global metrics path (`~/.codex/skills/product-coach/.metrics/`).

## Operating model
```
Project kick-off (W0, once per project, repeatable): Stakeholder <-> A1 (+A4 technology and standards)

Stakeholder <-> A1 Product Coach  (W1 Intake & Discovery, W7 Review & Acceptance)
                     |
                Product team: A2 PO (+A3 UX, +A4 TL feasibility)  (W2, W3)
                     |
                Development team: A4 TL -> A5 SWE* / A6 Frontend* -> A8 Code Reviewer  (W4, W5)
                     |
                Validation: A7 QA (technical) + A2 PO (functional)  (W6)
                     |
                A1 Product Coach -> Stakeholder  (W7)

Increments (W8): Stakeholder <-> A1 + A2 (increment PRD) -> A2 + A4 readiness -> A2 freshness -> A4 -> A5/A6 -> A8 -> A7 -> A2 applies PID changes -> A1 informs
```
- Questions from the development team escalate `A5/A6 -> A4 -> A2 -> A1 -> stakeholder`.
  No development agent addresses the stakeholder directly.

## Actors

| ID | Agent | Mission in v4 | Key change vs v3 |
|---|---|---|---|
| `A1` | Product Coach | Single stakeholder interlocutor. Normalizes input, runs clarification questions, delivers a structured brief to the PO, orchestrates workflows, presents results, and collects acceptance. | Takes over input structuring from the PO; no longer owns flow selection. |
| `A2` | Product Owner | Turns the structured brief into requirements; owns PID/PRD content, scope, and value; performs **functional validation**. | Narrower intake focus; gains functional validation in W6. |
| `A3` | UX | Owns user experience, flows, visible states, and visual acceptance criteria; reviews visual slices before and after implementation. | Unchanged. |
| `A4` | Tech Lead | Assesses the `READY` PRD, proposes the architecture, applies engineering standards, runs dependency evaluation when needed, splits the PRD into technical stories, plans and coordinates (parallel) execution. | Gains architecture, standards, stories; loses code-review gate. |
| `A5` | SWE | Implements non-visual stories. Multiple instances may run in parallel. | Works from stories. |
| `A7` | QA Engineer | Performs **technical validation** against story and PRD acceptance criteria, regressions, and negative cases. | Scope narrowed to technical validation. |
| `A6` | Frontend | Implements visual/interactive stories. Multiple instances may run in parallel. | Works from stories. |
| `A8` | Code Reviewer | Independent code review: finds and reports code inconsistencies and verifies compliance with the effective engineering standards (when present). Owns the code-review gate. | **New canonical actor.** Requires decision rights independent from `A4`. |

Overlays kept: `committee_member` (`A2`, `A3`, `A4`), `proposer_engineer` (`A5`, `A6`),
`qa_security` (`A7`).

## Naming
- Every agent, overlay, workflow, workflow step, and limit has a display name.
  Codes stay as stable identifiers.
- Product Coach (`A1`) and every document present them as `Name (code)`, for
  example "Code Reviewer (`A8`)" or "Freshness check (`W8.3`)". Tables may use a
  name column next to a code column.
- Requirement IDs (`FR-`, `NFR-`, `DD-`, `UC-`, `R-`, `Q-`) keep their codes. When
  Product Coach mentions one to the stakeholder, it adds a short description.

| Code | Name | Code | Name |
|---|---|---|---|
| `A1` | Product Coach | `W0` | Project Kick-off |
| `A2` | Product Owner | `W1` | Intake & Discovery |
| `A3` | UX | `W2` | Definition & Refinement |
| `A4` | Tech Lead | `W3` | Readiness |
| `A5` | Software Engineer | `W4` | Technical Design & Planning |
| `A7` | QA Engineer | `W5` | Implementation |
| `A6` | Frontend Engineer | `W6` | Validation |
| `A8` | Code Reviewer | `W7` | Review & Acceptance |
| `committee_member` | Committee Member | `W8` | Increment |
| `proposer_engineer` | Proposer Engineer | | |
| `qa_security` | QA-Security Engineer | | |

| Limit | Name |
|---|---|
| `MAX_QUESTION_ROUNDS` | Clarification rounds |
| `MAX_VOTE_ITERATIONS` | Readiness votes |
| `MAX_REPLAN_CYCLES` | Replans |
| `MAX_REVIEW_CYCLES` | Code review cycles |
| `MAX_QA_FIX_CYCLES` | Validation fix cycles |
| `MAX_ACK_REJECTIONS` | Handoff rejections |
| `MAX_SCOPE_EXPANSIONS` | Scope expansions |
| `MAX_DECISION_REVERSALS` | Decision reversals |
| `MAX_HOTSPOT_COLLISIONS` | Parallel collisions |
| `MAX_EVIDENCE_ROUNDS` | Evidence rounds |
| `MAX_SMALL_CHANGE_STORIES` | Increment size (advisory) |

- Workflow steps get a short name (two to four words, verb or noun phrase) in the
  workflow definition, for example "Brief gate (`W1.3`)"; the names are listed in
  the workflows index.
- Telemetry keeps codes; reports show `Name (code)`.
- Historical documents (v2, v3, and `DONE` PRDs) are not rewritten.

## Workflows

| ID | Workflow | Owner / participants | Entry | Exit (accepted) | On rejection |
|---|---|---|---|---|---|
| `W0` | Project Kick-off | `A1` with stakeholder; `A4` for technology and standards | No valid project configuration, or a stakeholder request to configure the project | Valid `.productcoach/config.yaml` and approved project standards written | Stays in `W0` (more questions or a revised proposal) |
| `W1` | Intake & Discovery | `A1` with stakeholder | Valid project configuration + stakeholder input or feedback | Structured brief handed to `A2` | Stays in `W1` (more questions) |
| `W2` | Definition & Refinement | `A2` (+`A3` for visual slices, +`A4` for feasibility) | Brief from `W1` or feedback from `W3`/`W4` | PRD `TO REFINE` with its PID changes handed to `W3`; a `READY` PID is never edited | Back to `W1` with feedback if the brief is insufficient |
| `W3` | Readiness | Committee `A2`, `A3`, `A4` (`committee_member`) | PRD `TO REFINE` | PRD set to `READY` and handed to `W4` | Back to `W2` with feedback; PRD stays `TO REFINE` |
| `W4` | Technical Design & Planning | `A4` (+`proposer_engineer`, `qa_security` for dependency evaluation) | PRD `READY` + effective engineering standards (optional) | Architecture + technical stories + execution plan handed to `W5` | Back to `W2` with feedback if the PRD is not implementable (PRD returns to `TO REFINE`) |
| `W5` | Implementation | `A5*`/`A6*` coordinated by `A4`; `A8` reviews | Stories + plan | All stories implemented and review-approved; PRD `READY -> QA`; handed to `W6` | Implementer -> `W4` (replan); `A8` -> implementer with feedback |
| `W6` | Validation | `A7` technical + `A2` functional (+`A3` post-review for visual slices) | Implemented PRD in `QA` | Validation report handed to `W7` | Back to `W5` with feedback |
| `W7` | Review & Acceptance | `A1` with stakeholder; `A2` for PID sync | Validation report | Stakeholder accepts: freshness check, PID changes applied and committed by `A2` and presented by `A1`, PRD `DONE`, durable decisions recorded, temporary artifacts purged | Back to `W1`; `A1` classifies the feedback: definition gap -> `W2`, implementation defect -> `W5`, new scope -> new PRD |

Rules:
- UI/UX review is a skill, not a workflow. It runs in `W2` (diagnosis/proposal),
  `W4` (pre-implementation review), and `W6` (post-implementation review) whenever
  a visual slice exists.
- Architecture goes straight from `W4` to story decomposition; no extra gate.
- `W4` starts right after `W3` sets the PRD to `READY`; it produces no code.
- The interactive invariant applies before `W5`: implementation starts only after
  an explicit stakeholder go-ahead collected by `A1`, presented together with the
  `W4` architecture and plan summary. The stakeholder may pre-authorize the
  go-ahead per PRD; the pre-authorization is recorded in the PRD.
- `W1` and `W8.1` start only with a valid project configuration (see
  [Project kick-off (W0)](#project-kick-off-w0)).
- A freshness check runs before the `W5` go-ahead and before PID changes are
  applied in `W7`; conflicts follow the conflict handling of
  `PRD-product-coach-v4-audit-redirection-01`.

## Project kick-off (W0)
Purpose: initialize, once per project, everything this PID already allows a
project to configure, guided by `A1`. The kick-off can be repeated to edit the
configuration. It adds no new configurable settings.

### What it configures
- **Model assignment** (`models`): `profile`, `tiers` remap, and per-agent or
  per-overlay tier or concrete model (see [Model assignment](#model-assignment)).
- **Engineering standards** (`standards`): `path`, `inherit_defaults`, and project
  standard files that replace or extend the defaults (see
  [Engineering standards](#engineering-standards)).
- **Project technology, decisions, and project-specific notes**: recorded as
  project standard files under `standards.path`, so `A4` applies them in `W4` and
  `A8` verifies them in `W5`. No new artifact type is introduced.

### Storage
- `.productcoach/config.yaml` (schema `project_config.v1`) holds the settings
  that agents read.
- Project standard files live under `standards.path`.

### The configuration must exist
- On entry, `W1` and `W8.1` check that `.productcoach/config.yaml` exists and is
  valid. Otherwise they do not start, and `A1` routes to `W0`.
- **Missing configuration:** `A1` proposes the kick-off. If the stakeholder
  declines, `A1` writes the minimal default configuration:
  ```yaml
  schema: project_config.v1
  models:
    profile: default
  ```
  Every omitted key inherits the Product Coach defaults, so later changes to the
  shipped defaults reach the project without edits.
- **Invalid configuration** (fails `validate`): `A1` proposes the kick-off in
  edit mode. The configuration is replaced with defaults only after explicit
  stakeholder confirmation.
- The stakeholder can ask `A1` to run the kick-off again at any time.

### Kick-off modes
- `create`: no configuration exists; every topic is asked.
- `edit`: a configuration exists. `A1` shows the effective configuration,
  marking each value as `project` or `default`, and asks only about what the
  stakeholder wants to change.

### Steps
| Step | Owner / participants | Output |
|---|---|---|
| `W0.1` Configuration check | `A1` | Configuration state (`missing` / `valid` / `invalid`) and kick-off mode (`create` / `edit`) |
| `W0.2` Path choice (only when `missing`) | `A1` with stakeholder | `kickoff` or `defaults`; `defaults` goes straight to `W0.6` with the minimal configuration |
| `W0.3` Models | `A1` with stakeholder | `profile` name and model overrides, using the models available on the current harness |
| `W0.4` Technology and standards | `A4`; `A1` relays its questions to the stakeholder | Detected stack (existing repositories), `standards.path`, `inherit_defaults`, and draft project standard files for technology, decisions, and notes |
| `W0.5` Review and approval | `A1` with stakeholder | The full proposal (configuration changes and standard drafts) and an explicit stakeholder approval |
| `W0.6` Write and validate | `A1` writes `config.yaml`; `A4` writes project standard files | Written files and a passing `validate` |

- Nothing is written before the `W0.5` approval. On the `defaults` path, the
  stakeholder's choice in `W0.2` is the approval.
- In existing repositories, `A4` detects the stack from repository evidence
  (manifests, build files, linters, and formatter configuration) and proposes it
  as draft standards. Detected facts are evidence, not decisions: nothing is
  applied without stakeholder approval (`P-11`).
- `A4` never addresses the stakeholder; its questions travel through `A1`
  (`P-01`).
- The handoff contract, rejection feedback, and `MAX_QUESTION_ROUNDS` apply as in
  `W1`.

## Increment workflow (W8)
Purpose: a fast, low-overhead path for small functional increments and
adjustments. An increment PRD is written before implementation, pinned to a PID
commit, and contains the PID changes it introduces. The PID is not edited
beforehand; the PID changes are applied when the increment closes.

### Naming
- Workflow `W8` is **Increment** (`workflows/W8-increment.md`). Steps: Definition
  (`W8.1`), Simplified readiness (`W8.2`), Freshness check (`W8.3`),
  Implementation (`W8.4`), Validation (`W8.5`), Closure (`W8.6`).

### Increment PRD
- A separate PRD type: `PRD-<area>-increment-<NN>.md`, title
  `PRD Increment - ...`, metadata `kind: increment`.
- `pid_ref`: `<PID path>@<hash of the last commit that touched the PID file>`; the
  PID is read with `git show <hash>:<path>`. A declared PID version is informative
  only; git is the version source. If the PID has uncommitted changes, `A2` warns
  and `A1` asks the stakeholder to commit before `pid_ref` is recorded. Several
  increments may pin the same PID commit.
- Optional `corrects: <work_id>` when the increment corrects the result of a
  closed PRD or increment.
- Required sections: summary, scope included/excluded, acceptance criteria,
  `PID changes`, simplified readiness record, freshness check record, closure
  record.
- `PID changes`: operations `ADD | MODIFY | REMOVE` on `UC/FR/NFR/DD/R/P/Q` IDs or
  PID sections, each with `before` and `after`. `MODIFY`/`REMOVE` of an item with
  an ID quotes the PID text at `pid_ref` literally; section-level operations may
  summarize `before`; new IDs are provisional (`FR-NEW-1`) and get final IDs at
  closure.
- An increment never amends another PRD; an open PRD that already covers the
  change is modified directly (Refine/Fix), as `A1` advises.

### States
- `DRAFT -> READY -> QA -> DONE` (no `TO REFINE`); never created directly in
  `DONE`.
- `READY -> DRAFT`: freshness conflict or scope change before implementation.
- `QA -> READY`: validation requests in-scope fixes.
- `QA -> DRAFT`: freshness conflict at closure, or a scope change after
  implementation started.

### Path selection and eligibility
- Blocking: overlap with code owned by a PRD in `W4`..`W6`, or by another
  increment in `W8.4`..`W8.5`. The change waits, or it is added to that PRD.
- Recommendation triggers: estimated stories above `MAX_SMALL_CHANGE_STORIES=3`
  (Increment size, advisory), a need for parallel execution, or a shared-contract
  change (public API, data model, permissions, external integrations). `A1`
  recommends the standard path and never forces it; the stakeholder decides, and
  the decision is recorded (`stakeholder_path_decision`). There is no mandatory
  promotion to `W2`.
- Third-party code dependencies are allowed; a new or updated dependency runs
  dependency evaluation (`A4` with `proposer_engineer` and `qa_security`) in
  `W8.2`, before the stakeholder OK.
- Choosing `W8` never disables an invariant (input normalization, visual slice
  review, E2E opt-in, implementation confirmation, dependency evaluation).

### Steps
| Step | Owner / participants | Output |
|---|---|---|
| `W8.1` Definition | `A1` with the stakeholder; `A2` writes (`agent(docs)`); `A4` estimates size and checks eligibility (`plan`); `A3` pre-implementation review for visual slices (`plan`) | Increment PRD `DRAFT` with `pid_ref`, scope, acceptance criteria, PID changes, and path decision |
| `W8.2` Simplified readiness | `A2` and `A4` approve (no weighted vote); dependency evaluation when needed; `A1` gets the stakeholder OK | PRD `READY`; the stakeholder OK is the implementation go-ahead and the closure authorization |
| `W8.3` Freshness check | `A2` (`check-pid-freshness`) | `fresh` / `rebased` / `conflict` |
| `W8.4` Implementation | `A4` writes stories; `A5`/`A6` implement; `A8` reviews | Review-approved change; PRD `QA` |
| `W8.5` Validation | `A7` validates every acceptance criterion, functional ones included; `A3` post-implementation review for visual slices | One validation report |
| `W8.6` Closure | `A2` repeats the freshness check, applies the PID changes, sets the PRD `DONE`, and commits the PID and the PRD; `A1` informs the stakeholder and purges `tmp` | PID updated and committed; PRD `DONE` |

- Approval gates: `A8` code review and `A7` validation. No functional validation
  by `A2` and no stakeholder acceptance step in `W8`.
- Visual slices: `A3` reviews before and after implementation; the
  post-implementation verdict is part of the `A7` report, and a blocking finding
  fails validation. UX review is not a separate approval gate.
- The closure commit contains only the PID and the increment PRD; code stays in
  the working tree for the stakeholder to review and commit, and `A1` says so.
- Handoff contract, rejection feedback, and anti-loop limits apply as in the
  standard workflows.

### Freshness check
- Runs before implementation (`W8.3`) and at closure (`W8.6`); the skill
  (`check-pid-freshness`) is shared with the standard path.
- Mechanical check: each quoted `before` of a `MODIFY`/`REMOVE` with an ID is
  still present literally in the current PID; each `ADD` target does not exist
  yet. Semantic check: `A2` confirms that no `after` contradicts PID changes made
  after `pid_ref`, and records the rationale.
- Results: `fresh` (no PID commit since `pid_ref`); `rebased` (PID changed and
  every operation passes: `pid_ref` updated, previous ref kept in
  `pid_ref_history`); `conflict` (any operation fails).
- Each run is written to the freshness check record (date, `pid_ref`, current PID
  commit, result, failing operations).

### Conflict handling
- Before implementation (`W8.3`): `READY -> DRAFT`, back to `W8.1`; nothing is
  implemented or applied to the PID.
- At closure (`W8.6`): the implemented code is kept; `QA -> DRAFT`, back to
  `W8.1` and then `W8.2` with a new stakeholder OK; only the delta is
  implemented, and `A8` and `A7` rerun only on the changed code and criteria; the
  PID is not touched and the PRD is not `DONE` until the conflict is resolved.

### Atomic and resumable closure
- `A2` records the PID commit used by the closure freshness check and reruns the
  check if the last PID commit changes before the closure commit.
- The closure record lists every PID operation with its status (`pending` /
  `applied`); on resume, an operation whose `after` is already in the PID is not
  applied twice.

### Closure without a final acceptance step
- The stakeholder OK in `W8.2` authorizes implementation and closure, provided
  the `A8` and `A7` gates pass.
- `DONE` stays immutable; a later rejection opens a new increment (or PRD) with
  `corrects: PRD-...`.
- Increments close with `acceptance_basis=delegated`; telemetry never mixes them
  with explicit stakeholder acceptance from `W7` without this label.

### Scope changes
- Any scope change returns to `W8.1`; the PRD is revised and `W8.2` runs again
  with a new stakeholder OK.
- `MAX_SCOPE_EXPANSIONS`: the third non-critical expansion goes to a new PRD or
  increment, chosen by the stakeholder.

## Handoff contract
- Every workflow boundary uses one structured `handoff` record with sender,
  receiver, payload refs, expected outputs, and an explicit receiver result:
  `accepted` or `rejected`.
- **A rejection is invalid without `rejection_feedback`**, which must include:
  - `failed_criteria`: which acceptance criterion, rule, or standard is not met;
  - `evidence`: where the failure is observed;
  - `required_change`: what must change for acceptance;
  - `prior_attempts`: what was already tried and must not be repeated;
  - `rejection_category`: classified reason from the closed vocabulary below;
  - `suspected_origin_step`: step believed to have caused the problem.
- On retry, the sender must declare how the new attempt differs from the rejected
  one (`change_rationale`).
- If the same failure repeats after feedback (`repeated_failure=true`), escalate
  immediately, without waiting for the loop limit.

### Rejection categories
Closed vocabulary. Each category has a default origin step, used for escape
attribution when `suspected_origin_step` is not overridden with evidence.

| Category | Default origin step |
|---|---|
| `brief_gap` | `W1` |
| `requirement_gap` | `W2` |
| `acceptance_criteria_gap` | `W2` |
| `scope_mismatch` | `W2` |
| `ux_gap` | `W2` |
| `feasibility_issue` | `W2` |
| `architecture_issue` | `W4` |
| `standards_violation` | `W5` |
| `code_defect` | `W5` |
| `test_gap` | `W5` |
| `regression` | `W5` |
| `handoff_incomplete` | Sender step of the rejected handoff |
| `evidence_missing` | Sender step of the rejected handoff |
| `other` | Requires a free-text description; none by default |

- A high `other` rate triggers a vocabulary review in a future PRD.

### Origin attribution rules
- `suspected_origin_step` is a diagnostic tool, not a way to deflect
  responsibility.
- Before attributing a problem to an earlier step, the detecting agent must first
  question its own step: rule out its own misreading, missing context, or
  incorrect execution, and record that self-check (`self_check_result`).
- Attribution to an earlier step requires evidence pointing to that step's output.
  Without that evidence, the origin is the current step.
- `A1` may reclassify an attribution during consolidation; reclassifications are
  recorded in telemetry.

## Documents and states
- PID: `DRAFT -> TO REFINE -> READY`.
- PRD: `DRAFT -> TO REFINE -> READY -> QA -> DONE`.
  - `W2` produces `DRAFT`/`TO REFINE`; `W3` sets `READY`; completing `W5` sets
    `QA`; stakeholder acceptance in `W7` sets `DONE`.
  - `READY -> TO REFINE` is allowed when `W4` rejects the PRD as not implementable.
- No persistent `IN_PROGRESS` state; active progress is runtime state.
- `DONE` PRDs are immutable except for editorial errata.
- Increment PRDs follow `DRAFT -> READY -> QA -> DONE`, with `READY -> DRAFT` and
  `QA -> DRAFT` on a freshness conflict or a scope change, and `QA -> READY` for
  in-scope fixes.
- Decision reversals use `decision-supersedes` with evidence and impact assessment.
- An open standard PRD may accept a bounded blocking amendment during W5 or W6
  through delta-only PO/TL validation and exact stakeholder authorization. It
  preserves the PRD goal, identifies all affected requirements, contracts,
  tests and approvals, resolves essential design and assigns verifiable
  unblocking work. It never lowers obligations or bypasses gates/limits.
- During W5, READY is retained only with that explicit delta validation and
  go-ahead. From QA, use QA -> READY for affected implementation and renewed
  review/validation. Keep the original story blocked until its distinct,
  linked unblocking story is implemented and verified; it is not automatically
  approved afterward. Preserve unrelated approvals and the original loop history.
- Substantial or unresolved changes return to ordinary refinement/replanning.
  This exception adds no document states, never edits a DONE PRD or a READY PID
  directly, and does not change W8's return to W8.1/DRAFT on scope changes.
- Every PRD records `pid_ref` (PID path and commit hash) and a `PID changes`
  section; `pid_baseline_from`/`pid_baseline_to` remain only in older PRDs. A PID
  declares `baseline: target | accepted`. PRD transitions add `QA -> TO REFINE`
  for a freshness conflict at closure. Corrections of closed work record
  `corrects` and `correction_class`.

## Technical stories (temporary)
- `A4` leads technical decomposition and persists stories in `W4` (or `W8.4`)
  under `.productcoach/tmp/<work-id>/stories/`; `A2` owns product-oriented
  acceptance criteria. Both iteratively co-define slices, scope, criteria and
  coverage before implementation, not closed technical stories followed by
  acceptance.
- Not a source of truth; PID/PRD remain canonical.
- Each story includes at least: id, PRD and requirement refs, description, owner
  role (`A5`/`A6`), boundaries (files/modules), dependencies, standards refs, and
  **PO-owned product-oriented acceptance criteria verifiable by `A7`**. Include
  demonstrable product value/result over declared dependencies, included and
  excluded behavior, resolved essential interfaces/contracts, implementation
  steps, concrete cases/expected outcomes, verification and escalation conditions.
- Prefer vertical capability/scenario slices, with database/API/UI work as tasks
  inside them. Split requirement facets with their own traceable acceptance,
  without duplicating an undelivered end-to-end outcome across layer-only stories.
  Reference genuinely shared quality obligations. Necessary foundations identify
  enabling product value and their own verifiable result, not future functionality.
  No separate deployment or arbitrary maximum of criteria is required.
- If criteria do not fit, PO/TL revisit the slice together before handoff.
  Implementers resolve local conventions but escalate missing product,
  essential interface or architecture decisions instead of inventing them.
  Internal tasks do not introduce their own gates or reviewer instances.
- The plan declares which stories can run in parallel (disjoint ownership) and
  which are sequential (`foundation` first).
- Stories are deleted at closure, after durable decisions are recorded in the PRD
  implementation record or in approved project standards. Telemetry keeps story
  ids, not content.
- These contracts apply to newly adopted plans. Historical records and active
  work pinned to another operating snapshot are not silently migrated or reapproved.

## Roles and executions
### Execution modes and independence
- A role (`A1`..`A8` and overlays) is a responsibility with decision rights, not a
  mandatory agent instance.

| `execution_mode` | Meaning | Independent |
|---|---|---|
| `subagent` | A separate context started through the harness; A8 may resume its assigned review context | Yes, when separate from all producers |
| `sequential_pack` | Same session, role switched with a separate context pack | No |
| `shared_context` | The role is performed by the agent that already holds the context (for example the Tech Lead (`A4`) implementing a small story) | No |

- Independence is required for Code Reviewer (`A8`) reviews and QA Engineer
  (`A7`) validation. A8 starts separate from all producers and retains that
  review context across stories/corrections by default; resumption does not
  remove independence if producer separation is preserved. A7 retains its fresh
  independent validation policy. Any other role may share a context; each role
  still produces its own attributable output.
- Assign persistent reviewers per coherent family only for real parallelism or
  a concrete context need. They share one logical review index with stable
  findings/families, evidence, attributed decisions and original loop history.
  Related work links instead of duplicating findings; transversal work has one
  owner. Resolve concurrent conflicts before approving affected work, never
  overwrite decisions silently. One reviewer owns integrated consolidation,
  without another coordinator or automatically repeating approved story audits.
- Replacement needs a reason and preserves assignment, evidence, decisions and
  counters. Load the compact index and relevant delta, not producer conversations.
  Resolved findings require new evidence to reopen.
- Product Coach (`A1`) chooses the simplest mode that meets these rules, and a
  `subagent` when real parallelism or context isolation brings a clear benefit.
- When the harness cannot provide producer isolation for a required independent role,
  the run continues, the step records `independence: not_achieved`, and `A1`
  informs the stakeholder once per session.
- No risk classes or intensity levels: the light path is Increment (`W8`).
- Telemetry fields per step: `execution_mode` and `independence` (`achieved` |
  `not_achieved` | `not_required`).

### Git policy
- Closure commit: when PID changes are applied (Review & Acceptance (`W7`) or
  Closure (`W8.6`)), the Product Owner (`A2`) commits only the PID and the closed
  PRD. Any other commit only with explicit stakeholder authorization, recorded as
  a `stakeholder_decision`.
- Implemented code stays uncommitted in the main working tree for the
  stakeholder to review; at closure, `A1` states which code changes are still
  uncommitted and offers to commit them (with authorization).
- Sequential stories work directly in the main working tree. Each parallel story
  runs in its own git worktree (`.productcoach/worktrees/<work-id>/<story-id>/`,
  gitignored) on a temporary branch; those commits are operational and local. The
  Tech Lead (`A4`) integrates each finished story into the main working tree as
  uncommitted changes (`write_scope=integration`); integration conflicts that need
  code edits return to the owning implementer with `rejection_feedback` and count
  toward `MAX_HOTSPOT_COLLISIONS`; the `A8` integrated review runs after
  integration; temporary branches and worktrees are then removed.
- Worktrees isolate files, not resources: shared non-git resources are declared in
  the plan, and stories that share them run sequentially. Worktrees are not a
  security sandbox.

### Session recovery
- One progress file per work item (`.productcoach/tmp/<work-id>/progress.md`):
  `work_id`, PRD ref and state, current workflow and step (`Name (code)`), last
  completed step, open handoffs, active artifacts (stories, worktrees, pending
  events), pending stakeholder decisions, and the next action.
- Updated at every step end and handoff by the actor that completes the step. At
  session start, `A1` lists open work items and offers to resume them. Purged with
  the other temporary artifacts at closure.

### Durable decisions before cleanup
- Before purging temporary artifacts at closure, `A1` checks that durable
  decisions are recorded: technical decisions and their rationale in the PRD
  section `Implementation record` (written by `A2` from the `A4` input); lasting
  technical constraints in the project standards, written only after stakeholder
  approval (`write_scope=config`); verified behavior as tests and the validation
  report reference.
- Cleanup does not start until the check passes. Telemetry is never purged.
- Unresolved findings, accepted risks and deferred proposals retain their origin,
  evidence and stakeholder disposition in the PRD or durable decision records.
  A completion report may be a view of that common record; a link only to
  temporary context that will be deleted is insufficient.

## Engineering standards
- A default set of engineering standards ships with the Tech Lead agent.
  Defining them is part of the v4 implementation.
- The target project may override or extend them through `.productcoach/config.yaml`
  with `standards_path` (default `docs/engineering/standards/`).
- Precedence is resolved per file:
  - a project file with the same name replaces the default file;
  - a project file with a new name extends the defaults;
  - `inherit_defaults: false` disables all default standards.
- `W4` records `standards_effective`, listing each applied standard and its source
  (`default` or `project`). `A8` reviews against that list.
- Standards are optional at runtime: if none are effective, `A4` decides and
  records the technical decisions, and `A8` reviews consistency only.
- `A4` consults the effective standards in `W4`; `A8` verifies compliance in `W5`.
- Project standards are created and edited through the project kick-off (`W0.4`).

## Dependency evaluation (Tech Lead step)
- Formerly named `build-vs-buy`. Renamed because no purchase is involved: it
  compares third-party code against in-house code and framework-native options.
- Internal step of `W4`, owned by `A4`, opened only when the solution may introduce
  or update a **third-party code dependency** (commodity capability, known
  protocol/format, security-sensitive surface, compatibility-heavy integration).
- Framework-native or first-party options are evaluated first.
- Decisions: `use-framework-native`, `adopt-third-party`, `build-in-house`,
  `continue-search`, `not-applicable`.
- Evidence must be primary (official docs, repository, registry, releases).
  Prerelease, dubious origin, unmitigated vulnerabilities, or incompatible
  licenses are rejected unless the stakeholder overrides the risk.
- `adopt-third-party` requires a unanimous vote from `proposer_engineer`, `A4`,
  and `qa_security`.
- Skipping is allowed for domain-specific or differentiating capabilities, with
  a recorded justification.

## Anti-loop limits

| Limit | Applies to |
|---|---|
| `MAX_QUESTION_ROUNDS=4` | `W1` clarification rounds |
| `MAX_VOTE_ITERATIONS=3` | `W3 -> W2` rejections |
| `MAX_REPLAN_CYCLES=3` | `W4` replans |
| `MAX_REVIEW_CYCLES=2` | `A8` -> implementer rejections in `W5`, counted separately for each story review and for the final integrated review; then escalate to `A4` |
| `MAX_QA_FIX_CYCLES=3` | `W6 -> W5` rejections (technical or functional) |
| `MAX_ACK_REJECTIONS=2` | Any handoff rejection at any boundary |
| `MAX_SCOPE_EXPANSIONS=2` | Third non-critical expansion opens a new PRD |
| `MAX_DECISION_REVERSALS=2` | Third reversal without new evidence escalates |
| `MAX_HOTSPOT_COLLISIONS=2` | Parallel `A5`/`A6` collisions in `W5`; third enforces single owner |
| `MAX_EVIDENCE_ROUNDS=2` | Third round without new evidence escalates |
| `MAX_SMALL_CHANGE_STORIES=3` | `W8` advisory size limit; when exceeded, `A1` recommends the standard path and the stakeholder decides |

- When a limit is reached, escalate along the chain up to the stakeholder via `A1`.
  The stakeholder may continue with an explicit `user-risk-override`.

## Observability
- Local only, harness- and model-agnostic. The Codex-specific path is removed.
- Storage: append-only `.productcoach/telemetry/<work-id>/events.jsonl` per work
  item, with versioned schema `telemetry_event.v1`.
  - Gitignored by default.
  - Not purged on `DONE`, so that analysis across PRDs is possible.
  - Field naming follows OpenTelemetry conventions (`trace`/`span`) to keep a
    future export possible, without committing to it in v4.
- Tooling: agents record events with `tools/telemetry.py record`, which
  validates each event and appends it under a lock; direct writes are the
  fallback when the harness cannot run the tool. The same stdlib script offers
  `validate` (schema, span tree, and detectable losses) and `report` (metrics
  below).
- Each work item (PRD) has a `trace_id`; each workflow step execution is a span
  with `span_id` and `parent_span_id`, so the full path can be reconstructed.
- Project kick-off runs use `work_id=kickoff`, with one `trace_id` per run.
- Minimum fields per step event: `trace_id`, `span_id`, `parent_span_id`, `work_id`,
  `workflow_id`, `step_id`, `actor_id`, `iteration`, `handoff_result`,
  `rejection_category`, `suspected_origin_step`, `repeated_failure`, `harness`,
  `model`, `model_profile`, `model_tier`, `model_requested`, `model_actual`,
  `model_source` (`default` | `project`), `mode`, `mode_switch` (`none` | `switched`), `permission_outcome`
  (`allowed` | `blocked_by_harness`),
  `interaction_channel` (`native_ui` | `ask` | `text` | `none`),
  `token_usage_source` (`native` | `estimated` | `unavailable`), token counts when
  available, and timestamps.
- Process-quality metrics per step and per harness/model:
  - first-pass acceptance rate;
  - mean and distribution of iterations;
  - rejection category distribution;
  - repeated-failure-after-feedback rate (does feedback work?);
  - **escape rate**: problems that passed a gate and were detected later, attributed
    to the step that let them through;
  - **token cost** aggregated by `actor_id`, `step_id`, and `workflow_id`, to locate
    where efficiency can be improved (for example, the cost of `A8` per-story
    review vs final integrated review);
  - **`W8` health**: recommendation rate and stakeholder overrides, freshness
    results (`fresh` / `rebased` / `conflict`), escapes from `W8`, and corrections
    of closed increments;
  - **mode health**: mode switches per step and harness, actions blocked by
    harness permissions, and steps that ran in a mode different from their
    `required_mode`;
  - **execution health**: `execution_mode` per actor and harness, and the rate
    of `independence=not_achieved` for `A8` and `A7`; **efficacy**: stakeholder
    corrections by `correction_class`, first-pass delivery acceptance by
    `acceptance_basis`, defects after `DONE`, tokens per accepted change, and
    rework tokens. Token savings alone are never evidence of improvement;
    monetary cost is out of scope.
  - **model comparison**: all metrics above grouped by `model_profile`, by agent
    and model, plus the rate of `model_requested != model_actual` per harness.
- Token attribution per actor and step is only as precise as the
  `token_usage_source` allows. Harness token reports are usually visible to the
  stakeholder but not to the agents, so `native` may often be unavailable.
- Escapes are recorded by the agent that detects a problem inherited from an
  earlier step, following the origin attribution rules.
- Interpretation:
  - The ideal is every handoff accepted, so every step has `iteration=1`.
  - Intermediate values are expected and healthy. Neither "always passes" nor
    "always rejects" is a target.
  - A step with consistently high iterations points to a problem in the step
    before it.
  - A gate with near-zero rejections but a high downstream escape rate is not
    filtering.

## Harness portability
- Supported harnesses: GitHub Copilot CLI, OpenCode, Codex.
- One canonical source (core, skills, agents, workflows); harness adapters are
  thin generated projections, never hand-maintained forks.
- Same invariants, gates, contracts, and limits on every harness and model;
  generated wording may differ.
- Graceful degradation: without fresh-context subagents, roles run sequentially
  with separate context packs; the run continues, and lost guarantees (such as
  `A8`/`A7` independence) are recorded and declared in the limitations register.
- Canonical source format: Markdown with YAML frontmatter under `core/`, `skills/`,
  `agents/`, and `workflows/`.
- `tools/build_adapters.py` generates `dist/<harness>/` from per-harness templates.
  `--check` fails when generated adapters drift from the canonical source.
- A capability matrix per harness covers subagents, parallelism, agent and skill
  file formats, tool permissions, native mode switching, per-agent permission
  profiles, native question UI, plan-approval UI, available models, and per-agent
  model selection. The exact per-harness formats are verified
  in the adapters PRD, not assumed here.
- The capability matrix also records fresh-context subagents and the security
  guarantees enforced by each harness. A generated limitations register lists
  every fallback and the guarantee it loses.

## Interaction modes
Agents work in one of three abstract interaction modes. A mode is a capability
profile, not a harness feature: the canonical source declares the modes, and each
harness adapter maps them to its native mechanisms.

| Mode | Capabilities | Typical use |
|---|---|---|
| `ask` | Read-only, conversational | `A1` with the stakeholder (`W0`, `W1`, `W7`, `W8.1`, `W8.2`); longer clarifications |
| `plan` | Read-only analysis that produces a plan or review artifact | `A4` architecture, stories, and plan (`W4`, `W8.4` story writing); `A4` stack detection and standards proposal (`W0.4`); `A8` reviews; `A3` UI reviews; `W3` committee |
| `agent` | Write and execute within a declared `write_scope` | `A2` documentation (`W2`, `W8.1`, `W8.6`, `scope=docs`); `A5`/`A6` stories (`W5`, `W8.4`, `scope=code`); `A7` test execution (`scope=tmp`, no code edits); `A1`/`A4` project configuration (`W0.6`, `scope=config`) |

- `write_scope` values: `docs` (PID/PRD), `tmp` (`.productcoach/tmp/`), `code`
  (story boundaries only), `integration` (merging parallel story branches into the
  main working tree, `A4` only), and `config` (`.productcoach/config.yaml` and the
  project standard files under `standards.path`).
- Every agent declares a `default_mode`. Every workflow step declares
  `required_mode` and, for `agent`, its `write_scope`.

### Switching rules
- Agents switch modes autonomously (up or down) as each step's `required_mode`
  demands. Product Coach does not manage execution permissions or approvals.
- **Permissions are owned by the harness.** Whether a file write or command runs,
  is blocked, or asks for approval depends on the harness configuration. In
  "allow all" setups the switch is transparent; in restricted setups the harness
  prompts or blocks. Product Coach trusts that behavior and never works around it.
- If the harness blocks an action, the agent stops that action, records it, and
  escalates through the normal chain to `A1`, who informs the stakeholder. The
  agent never retries the same action through a different tool to bypass the
  block.
- Modes and `write_scope` express **intent and responsibility** (what a step is
  supposed to do), not a security boundary. A step must not do work outside its
  declared `required_mode` and `write_scope`.
- Product gates are independent of permissions: the stakeholder go-ahead before
  `W5`/`W8.4` (`FR-030`) remains a product decision collected by `A1`.

### Stakeholder interaction channel
- Only `A1` interacts with the stakeholder (`P-01`).
- Channel preference:
  1. native question UI, when both the harness and the model support it, for
     closed or short questions (1–3 per turn);
  2. `ask` mode for longer, open conversations;
  3. plain-text questions as the fallback.
- Plan approval (for example the `W4` plan before the `W5` go-ahead) uses native
  plan-approval UI when available, or an explicit question otherwise.

### Operational writes
- Telemetry events and temporary artifacts are written whenever a step needs to,
  switching mode if required.
- If the harness blocks the write, the step returns the pending items in its
  handoff (`pending_events`), and the next step that can write persists them.
  Events that are never persisted are reported by `validate`.

## Model assignment
Each agent can run on a different model, so the stakeholder can tune quality and
cost per role and compare setups.

### Model tiers
- Agents declare an abstract `model_tier`, not a vendor model ID, because model
  identifiers differ per harness.
- Tiers: `deep-reasoning`, `balanced`, `fast`.
- Each harness adapter maps every tier to a concrete model ID
  (`adapters/<harness>/models.yaml`). The concrete IDs are verified in the
  adapters PRD against the models each harness actually offers; they are not
  assumed here.

### Default assignment (shipped by Product Coach)
| Agent | Default tier | Rationale |
|---|---|---|
| `A1` Product Coach | `balanced` | Conversation, normalization, orchestration |
| `A2` Product Owner | `deep-reasoning` | Requirements quality and functional validation |
| `A3` UX | `balanced` | Flow and state review |
| `A4` Tech Lead | `deep-reasoning` | Architecture, dependency evaluation, story decomposition |
| `A5` SWE | `balanced` | Story implementation |
| `A7` QA | `balanced` | Technical validation |
| `A6` Frontend | `balanced` | Visual story implementation |
| `A8` Code Reviewer | `deep-reasoning` | Independent review and cross-story consistency |

- Overlays inherit the base agent's model unless the configuration sets one.
- `fast` is not assigned by default; it is available for overrides and
  experiments.
- The default assignment is an experimental hypothesis, to be confirmed or changed
  with model profile comparisons in telemetry.

### Project override (`.productcoach/config.yaml`)
```yaml
models:
  profile: default            # name of this setup, recorded in telemetry
  tiers:                      # optional: remap a tier per harness
    balanced: { copilot: <model-id>, opencode: <provider/model>, codex: <model-id> }
  agents:                     # optional: per agent (or overlay)
    A4: { tier: deep-reasoning }
    A5: { model: { copilot: <model-id> } }   # concrete model, per harness
```
- Resolution order, per agent and harness: project concrete `model` → project
  `tier` → project `tiers` remap → default tier → adapter tier mapping.
- `profile` names the setup so that experiments can be compared in telemetry.
- The override is created and edited through the project kick-off (`W0.3`).

### Harness limits
- If the harness cannot run an agent on its own model (for example sequential
  emulation in one session, or no per-agent model setting), the agent runs on the
  session model.
- The run is not blocked. Telemetry records both `model_requested` and
  `model_actual`, and `A1` warns the stakeholder once per session.

## Migration from v3
- Implementation bootstrap (accepted by stakeholder on 2026-11-19): v4 is built
  with the v3 process, using only the `full` PRD path, under
  `.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md` `phase_lock` rules.
- Projects already using v3 need no extra migration beyond the warn-and-ignore rule
  below.
- v3 Change Contracts (`.productcoach/change-contracts/`) and `flow-decision.json`
  files are deprecated and not migrated.
- The v4 runtime warns when it finds them and ignores them for routing.

## Carried-over invariants from v3
- Mandatory input normalization into `intake_packet`; the raw prompt is not an
  operational input afterwards (debug audit block only).
- Interactive runtime only.
- Visual slices go through UI/UX review; UX cannot be `n/a` for a visual slice.
- No automated browser/E2E validation without explicit stakeholder approval.
- Every relevant decision has evidence, owner, and confidence.
- Parallel analysis is consolidated into one artifact; votes stay attributable.

## Use cases
- `UC-001` Stakeholder gives feedback; Product Coach normalizes it, asks questions,
  and delivers a structured brief to the PO.
- `UC-002` PO turns the brief into PID updates and a PRD.
- `UC-003` Committee evaluates PRD readiness and either sets `READY` or returns
  feedback to `W2`.
- `UC-004` Tech Lead designs the architecture, applies standards, runs dependency
  evaluation when needed, and decomposes the PRD into technical stories with a parallel plan.
- `UC-005` Multiple SWE/Frontend agents implement stories in parallel; Code Reviewer
  reviews each one.
- `UC-006` QA validates technically and PO validates functionally.
- `UC-007` Stakeholder reviews and accepts or rejects with feedback.
- `UC-008` The same setup is configured on Copilot CLI, OpenCode, or Codex and keeps
  the same invariants and gate outcomes, with its limitations declared.
- `UC-009` Process owner analyzes telemetry to find steps with unwanted iterations
  or escapes and opens improvement PRDs.
- `UC-010` A target project overrides the default engineering standards.
- `UC-011` Stakeholder requests an increment; `A2` writes an increment PRD pinned to
  the PID commit; it is implemented, and its PID changes are applied at closure.
- `UC-012` Agents switch between `ask`, `plan`, and `agent` as each workflow step
  requires, and `A1` uses the best available channel to talk to the stakeholder.
- `UC-013` The stakeholder runs the same work with different per-agent model
  setups (project override profiles) and compares quality, iterations, and cost
  in telemetry.
- `UC-014` The stakeholder starts using Product Coach on a project. `A1` finds no
  configuration and runs the kick-off. In an existing repository, `A4` proposes
  standards from the detected stack. The stakeholder approves, and the
  configuration is written.
- `UC-015` The stakeholder declines the kick-off. `A1` writes the minimal default
  configuration, and work continues.
- `UC-016` The stakeholder runs the kick-off again. `A1` shows the current
  configuration and changes only what the stakeholder asks for.

## Functional requirements
- `FR-001` The stakeholder interacts only with `A1`.
- `FR-002` `A1` normalizes input into `intake_packet` before any routing or handoff.
- `FR-003` `A1` hands a structured brief to `A2`; `A2` does not process raw
  stakeholder input.
- `FR-004` The system is organized in layers: core, skills, agents, workflows,
  harness adapters, observability.
- `FR-005` Each agent declares mission, decision rights, must-check, must-not-do,
  allowed skills, expected outputs, and escalation target.
- `FR-006` Each workflow declares owner, participants, entry criteria, exit
  criteria, gates, and rejection target.
- `FR-007` Workflows `W0..W8` are defined as specified in this PID.
- `FR-008` `W3` sets the PRD to `READY` only on approval; otherwise it returns to
  `W2` with feedback.
- `FR-009` `W4` produces architecture and an execution plan with declared
  parallelism. `A4` leads technical decomposition and plan persistence; `A2` owns
  concrete product-oriented acceptance criteria traceable to the PRD. Both
  iteratively co-define story slices and criteria so each story has a demonstrable
  product contribution over its declared dependencies, rather than appending
  acceptance to closed technical slices. They confirm scope and coverage before
  implementation, without a rigid one-requirement-per-criterion rule.
- `FR-010` `A4` consults effective engineering standards when present and decides
  autonomously when absent.
- `FR-011` Default engineering standards ship with the Tech Lead and are
  overridable by the target project.
- `FR-012` Dependency evaluation runs inside `W4` only for third-party code
  dependencies.
- `FR-013` `W5` supports multiple `A5`/`A6` instances in parallel with disjoint
  ownership; each parallel story runs in its own git worktree and temporary
  branch, and `A4` integrates them before the integrated review.
- `FR-014` `A8` owns story and integrated code-review gates, checking code
  consistency and effective standards. Review contexts remain separate from
  producers and persist across retries and stories by default; real parallel
  review uses persistent owners per coherent family and shared review memory.
  One reviewer consolidates integration without automatically repeating approved
  story reviews.
- `FR-015` `PRD:READY -> QA` happens only when all stories are implemented, every
  story review is approved, and the final integrated review is approved by `A8`.
- `FR-016` `W6` combines technical validation by `A7` and functional validation by
  `A2`; both are required.
- `FR-017` `PRD:QA -> DONE` requires a validated report and explicit stakeholder
  acceptance in `W7`.
- `FR-018` Every handoff has an explicit `accepted`/`rejected` result.
- `FR-019` Every rejection includes `rejection_feedback`; a rejection without it is
  invalid.
- `FR-020` Every retry declares `change_rationale`; repeated failures escalate
  immediately with the unresolved obligation or defect family, why the previous
  fix failed, and a bounded resolution strategy. Context replacement, finding
  renaming or story repartitioning never resets the loop history or authorizes
  another attempt.
- `FR-021` Anti-loop limits apply as specified, with `MAX_REVIEW_CYCLES=2`.
- `FR-022` Technical stories and other temporary artifacts are purged at closure,
  after durable decisions are recorded.
- `FR-023` Every change is documented in a PRD before implementation: a standard PRD
  from `W2`, or an increment PRD from `W8.1`. There is no `lite`/Change Contract
  path.
- `FR-024` Telemetry records trace, step, iteration, handoff result, rejection
  data, harness, and model for every step execution.
- `FR-025` Telemetry provides first-pass acceptance, iterations, rejection
  distribution, repeated-failure rate, and escape rate per step.
- `FR-026` Telemetry is local and harness-agnostic.
- `FR-027` Harness adapters for Copilot CLI, OpenCode, and Codex are generated from
  the canonical source.
- `FR-028` Development-team questions escalate through `A4 -> A2 -> A1`.
- `FR-029` Telemetry attributes token usage to `actor_id`, `step_id`, and
  `workflow_id`, and marks each value with its `token_usage_source`.
- `FR-030` Implementation (`W5`) starts only after the stakeholder go-ahead or a
  recorded per-PRD pre-authorization.
- `FR-031` Origin attribution requires a recorded self-check and evidence that
  points to the earlier step.
- `FR-032` `W8` lets the stakeholder request an increment in conversation with `A1`.
  The increment is defined in an increment PRD, without prior PID edits.
- `FR-033` `W8` approval gates are `A8` code review and `A7` validation of every
  acceptance criterion. For visual slices, `A3` reviews before and after
  implementation; its post-implementation verdict is part of the `A7` report, and a
  blocking finding fails validation.
- `FR-034` An overlap with code owned by a PRD in `W4`..`W6` or an increment in
  `W8.4`..`W8.5` blocks `W8`. Size above `MAX_SMALL_CHANGE_STORIES`, parallel
  execution, or a shared-contract change makes `A1` recommend the standard path;
  `A1` never forces it, and the stakeholder's decision is recorded.
- `FR-035` An increment closes when a second freshness check passes, `A2` applies
  and commits its PID changes, and the PRD is `DONE`.
- `FR-036` Every agent declares a `default_mode`; every workflow step declares a
  `required_mode` (`ask` | `plan` | `agent`) and, for `agent`, a `write_scope`.
- `FR-037` Agents switch modes autonomously as each step requires; Product Coach
  does not manage execution permissions or approvals.
- `FR-038` Execution permissions and approvals are delegated to the harness. When
  the harness blocks an action, the agent records it, does not bypass it, and
  escalates to `A1`.
- `FR-039` `A1` uses native question UI when harness and model support it, `ask`
  mode for longer conversations, and plain text as the fallback.
- `FR-040` Operational writes (telemetry, temporary artifacts) blocked by the
  harness travel in the handoff as `pending_events` until a later step persists
  them. Losses, such as an interruption before persistence, are detectable by
  `validate`.
- `FR-041` Each agent (and optionally each overlay) declares a default
  `model_tier`. Product Coach ships the default assignment table.
- `FR-042` Each harness adapter maps every tier to a concrete model ID available
  on that harness.
- `FR-043` A project overrides models per agent through `.productcoach/config.yaml`
  (tier or concrete model per harness), with a named `profile`.
- `FR-044` When a harness cannot honor the requested model, the agent runs on the
  session model without blocking. `model_requested` and `model_actual` are
  recorded, and the stakeholder is warned once per session.
- `FR-045` Telemetry records `model_profile`, `model_tier`, `model_requested`,
  `model_actual`, and `model_source` for every step, and the report compares
  metrics by profile, agent, and model.
- `FR-046` Every project has a valid `.productcoach/config.yaml`. `W1` and `W8.1`
  do not start without one.
- `FR-047` When no configuration exists, `A1` proposes the kick-off (`W0`). If
  the stakeholder declines, `A1` writes the minimal default configuration, which
  inherits every omitted value from the Product Coach defaults.
- `FR-048` The kick-off covers only the settings this PID makes configurable per
  project: model assignment and engineering standards, including project
  technology, decisions, and notes recorded as project standard files.
- `FR-049` When a configuration exists, the kick-off runs in edit mode: it shows
  the effective configuration with the source of each value and changes only what
  the stakeholder asks for.
- `FR-050` `A1` owns the kick-off conversation and delegates technology and
  standards to `A4`. In existing repositories, `A4` proposes draft standards from
  the detected stack. Nothing is written before stakeholder approval.
- `FR-051` The configuration is validated against `project_config.v1`. An
  invalid configuration makes `A1` propose the kick-off in edit mode.
- `FR-052` Kick-off writes use `write_scope=config`, which covers
  `.productcoach/config.yaml` and the project standard files only.
- `FR-053` An increment PRD records `pid_ref` = PID path plus the hash of the last
  commit that touched it; there is no canonical PID versioning.
- `FR-054` A freshness check runs before implementation and at closure. A conflict
  returns the PRD to `W8.1`; at closure the implemented code is kept, and the PID is
  not changed until the conflict is resolved.
- `FR-055` An increment never amends another PRD; open PRDs are modified directly.
- `FR-056` The stakeholder OK in `W8.2` authorizes implementation and closure when
  the `A8` and `A7` gates pass. A later rejection opens a new increment or PRD with
  `corrects`.
- `FR-057` Choosing `W8` never disables an invariant; a new or updated third-party
  dependency is evaluated in `W8.2`.
- `FR-058` Closure applies the PID changes atomically and idempotently, and commits
  only the PID and the increment PRD.
- `FR-059` Every agent, overlay, workflow, workflow step, and limit has a display
  name; `A1` and documents present them as `Name (code)`.
- `FR-060` `W2` never edits a `READY` PID; PRD PID changes are applied at closure
  (`W7` or `W8.6`).
- `FR-061` Every PRD records `pid_ref`; freshness checks run before the `W5`
  go-ahead and before PID changes are applied in `W7`.
- `FR-062` Every step records `execution_mode` and `independence`. `A8` initially
  runs in a context separate from all producers of the reviewed code and may
  resume that review context across stories and retries while preserving
  separation. `A7` validation retains its independent fresh-context requirement.
  If independence is unavailable, record `not_achieved`, continue under the
  existing fallback and inform the stakeholder once per session.
- `FR-063` Product Coach commits only the PID and the closed PRD at closure, or
  with recorded stakeholder authorization.
- `FR-064` Each open work item keeps a progress file that allows resuming it in a
  new session.
- `FR-065` Cleanup starts only after durable decisions are recorded.
- `FR-066` Corrections of closed work record `corrects` and `correction_class`
  (`avoidable` | `new_information`).
- `FR-067` Telemetry reports efficacy metrics (stakeholder corrections, first-pass
  delivery acceptance, defects after `DONE`, tokens per accepted change, rework
  tokens), split by `acceptance_basis` and `correction_class`.
- `FR-068` Before a fix, distinguish an existing obligation, a technical replan
  and a new requirement. `A2` and `A4` recommend scope and blocking disposition;
  `A1` obtains the stakeholder decision for each proposed scope extension or
  accepted risk. A new test or high implementation effort alone does not imply
  a new requirement.
- `FR-069` A bounded new requirement blocking an open standard PRD story may use
  delta-only `A2`/`A4` validation and explicit stakeholder authorization in that
  PRD. Keep the original story blocked and assign a new unblocking story until
  the approved dependency is implemented and verified; update affected criteria,
  plan and PID changes, preserve unrelated approvals and original loop history,
  respect existing limits and return substantial changes to normal refinement.
  W8 scope changes retain their existing redefinition path.
- `FR-073` Public repository visitors can understand Product Coach through a standalone Spanish guide with a written and visual workflow, role and PID/PRD explanations, an example and canonical source links. The guide is discoverable from the repository and prepared for static hosting without requiring Product Coach installation or claiming unverified native harness compatibility.
- `FR-072` The current role identity contract is `role-id-alignment-v2`: Frontend Engineer is `A6` and QA Engineer is `A7`, with unchanged responsibilities and gate semantics. Prior `role-id-alignment-v1` records retain Frontend `A7` and QA `A6`; artifacts and tools from different contracts are not silently mixed or migrated. Consumers explicitly review their code-based references before adoption.
- `FR-070` Stakeholder-approved nonblocking out-of-scope findings are recorded
  once with type, impact, evidence and decision. At implementation completion,
  `A2` and `A4` consolidate a report and grouped increment proposals presented
  by `A1`; no automatic increment creation or implementation is authorized.
  Unresolved records and decisions survive cleanup.
- `FR-071` Review retries verify the fix delta, pending findings and plausible
  regressions, reusing evidence only while relevant source content, requirements
  and environment remain valid. Verification is selected by impact, global
  verification remains before QA, and a serious new evidenced defect is not
  suppressed to save work.

## Non-functional requirements
- `NFR-001` Portability: the same invariants, contracts, and gate outcomes across
  supported harnesses and models; generated wording may differ, and every
  capability gap is declared.
- `NFR-002` Determinism of contracts: transitions, gates, limits, and schemas are
  checkable rules; the same recorded inputs and evidence yield the same rule
  outcomes. Model reasoning itself is not deterministic.
- `NFR-003` Auditability: every decision and handoff is traceable.
- `NFR-004` Context efficiency: each agent loads applicable role rules, skills and
  the current step only. Stable contracts and existing evidence are referenced
  and loaded on demand; retry handoffs carry deltas. Reviewers preserve review
  memory without inheriting full producer conversations.
- `NFR-005` Graceful degradation without real subagents: the run continues, and any
  lost guarantee is recorded and reported once per session.
- `NFR-006` No drift: one canonical source; adapters are generated.
- `NFR-007` Process overhead must not dominate the work. Telemetry remains
  append-only, lightweight and attributable to its actor; tools populate
  repetitive metadata. Progress, handoffs and review reports reuse facts and
  evidence by reference, preserving mandatory events, valid rejection feedback
  and detectable pending-event losses without duplicate narratives.
- `NFR-008` Input fidelity: no silent enrichment of stakeholder intent.
- `NFR-009` Runtime artifacts (skills, agents, workflows, schemas) are written in
  English.
- `NFR-010` Scope discipline: a step does not do work outside its declared
  `required_mode` and `write_scope`. Security enforcement belongs to the harness.

## Design decisions
- `DD-001` Split into core, skills, agents, workflows, adapters, observability.
- `DD-002` Product Coach is the single stakeholder interface; the PO focuses on
  requirements and functional validation.
- `DD-003` Workflows follow the agile lifecycle (`W1..W7`) plus the Increment
  workflow (`W8`) and a project kick-off (`W0`), not cost modes.
- `DD-004` `lite`/`full` and Change Contract are removed.
- `DD-005` `A8` Code Reviewer is a new canonical actor (independent decision rights
  from `A4`), not an overlay.
- `DD-006` Dependency evaluation (formerly `build-vs-buy`) is a Tech Lead step for
  code dependencies only.
- `DD-007` Technical stories are temporary; PID/PRD remain the only truth.
- `DD-008` Rejections always carry structured feedback.
- `DD-009` Observability is local, trace-based, and measures both iterations and
  escapes.
- `DD-010` Harness adapters are generated projections of the canonical source.
- `DD-011` Increments are self-contained PRDs pinned by git commit; the PID is
  updated at closure. The standard definition path is optional for them; the `A8`
  and `A7` gates and the invariants are not.
- `DD-012` Interaction modes are abstract profiles mapped per harness. Agents
  switch them autonomously; the harness owns permissions and execution
  approvals. Product gates (such as the go-ahead before `W5`) remain separate.
- `DD-013` Agents reference abstract model tiers. Concrete model IDs live in
  per-harness adapter mappings and project overrides, so the canonical source
  stays harness-neutral and setups can be compared. The default assignment is an
  experimental hypothesis.
- `DD-014` Project configuration is initialized and edited through a guided
  kick-off workflow (`W0`), not by hand-editing files. The configuration always
  exists, possibly minimal, so every run starts from an explicit, validated
  project setup.
- `DD-015` Roles are responsibilities; executions adapt to the harness and the
  task. Independence is required only for code review and validation. There are no
  risk classes.
- `DD-016` The PID is the accepted baseline; PRDs carry deltas applied at closure,
  pinned by `pid_ref`.
- `DD-017` Minimal git policy: closure commits for PID and PRD only; code stays
  uncommitted; parallel stories use temporary worktrees and branches.

## PRD breakdown (confirmed by stakeholder on 2026-11-19; interaction modes, model assignment, and project kick-off added)
Listed in dependency order. PRDs are created under `docs/product/v4/PRDs/`.
1. `PRD-product-coach-v4-architecture-split-01`: architecture split and repository
   layout (core / skills / agents / workflows) and migration of `internal-skills/`
   and `references/`.
2. `PRD-product-coach-v4-agent-roster-01`: agent roster v4 (`A1`, `A2`, `A4`, `A7`
   re-scope; new `A8`; `default_mode` and default `model_tier` per agent) in the
   agent catalog, and the project model override.
3. `PRD-product-coach-v4-workflows-handoffs-01`: workflows `W1..W8` (including the
   small-change workflow and `required_mode` per step), handoff contract,
   rejection feedback, rejection categories, origin attribution, and anti-loop
   limits.
4. `PRD-product-coach-v4-interaction-modes-01`: mode profiles, switching rules,
   stakeholder interaction channel, plan approval, and operational writes in
   read-only modes.
5. `PRD-product-coach-v4-engineering-standards-01`: default engineering standards
   and project override mechanism.
6. `PRD-product-coach-v4-observability-01`: telemetry event schema, storage,
   metrics, and the `validate`/`report` script.
7. `PRD-product-coach-v4-harness-adapters-01`: adapter generator, templates, and
   capability matrix (including mode mapping, available models, and tier-to-model
   mapping) for Copilot CLI, OpenCode, and Codex.
8. `PRD-product-coach-v4-project-kickoff-01`: workflow `W0`, the mandatory
   project configuration, `write_scope=config`, stack detection, and
   configuration validation.

## Risks
- `R-001` Splitting into many artifacts can increase total context if agents load
  too much. Mitigation: per-agent load contracts and telemetry on tokens per step.
- `R-002` Harness capability differences (subagents, tools, file access) may cause
  behavioral drift. Mitigation: capability matrix, limitations register,
  conformance on invariants and gate outcomes, and recorded `independence`.
- `R-003` Rejection feedback may become formulaic and not useful. Mitigation:
  measure repeated-failure-after-feedback rate.
- `R-004` Gates may become permissive to reduce iterations. Mitigation: escape-rate
  metric attributed to the originating gate.
- `R-005` Parallel implementation can produce collisions. Mitigation: disjoint story
  ownership and `MAX_HOTSPOT_COLLISIONS`.
- `R-006` Removing `lite` may increase cost for trivial changes. Mitigation:
  Increment (`W8`) for small increments; measure tokens per step.
- `R-007` `W8` may be used for changes that are not small. Mitigation: `A4` size
  estimate, `A1` recommendation, recorded `stakeholder_path_decision`, and telemetry
  on recommendations ignored and escapes.
- `R-009` Restrictive harness configurations block steps or prompt often.
  Mitigation: blocked actions are recorded and escalated, and telemetry shows the
  block rate per harness so the stakeholder can tune the configuration.
- `R-010` Permissive ("allow all") configurations let an agent act beyond its
  step. Mitigation: `NFR-010` scope discipline, `A8` review of story boundaries,
  and an explicit trade-off that the stakeholder owns through the harness
  configuration.
- `R-011` Mixed-model setups can make results hard to compare, or cost more than
  expected. Mitigation: every run records `model_profile`, and the report compares
  profiles on the same metrics, including tokens.
- `R-012` Some harnesses cannot run agents on different models, especially in
  sequential emulation. Mitigation: a non-blocking fallback to the session model,
  `model_requested` vs `model_actual` in telemetry, and a capability matrix entry.
- `R-013` A mandatory configuration adds friction to the first use of a project.
  Mitigation: the `defaults` path writes a minimal configuration in one step.
- `R-014` Stack detection proposes wrong or outdated standards. Mitigation:
  detected facts are drafts that require stakeholder approval before writing.
- `R-015` Stale increments conflict with the evolved PID. Mitigation: freshness
  checks before implementation and at closure.
- `R-016` Delegated closure may close a result the stakeholder would reject.
  Mitigation: `corrects` links and correction metrics.
- `R-017` Shared contexts weaken role separation. Mitigation: independence
  required for `A8` and `A7`, recorded per step.
- `R-018` The PID closure commit may precede the code commit. Mitigation: `A1`
  reports uncommitted code at closure and offers to commit it.
- `R-019` Integration of parallel stories may conflict. Mitigation: disjoint
  boundaries, implementer-owned conflict resolution, and `MAX_HOTSPOT_COLLISIONS`.

## Open questions
- None.

## Resolved questions
- `Q-002` Telemetry tooling: superseded on 2026-11-20 by `Q-OBS-002` of
  `PRD-product-coach-v4-observability-01`. A minimal `record` command validates
  and serializes writes; direct writes are the fallback. Metrics are still
  computed only by the deterministic `report`, never by a model. Harness token
  reports are visible to the stakeholder but usually not to agents, and they do
  not split usage by agent or step.
- `Q-001` Project-level standards overrides: resolved in Engineering standards.
- `Q-003` Removed. Dependency evaluation covers third-party code only, and no
  SaaS-specific step will be added. The step is renamed from `build-vs-buy` to
  dependency evaluation to avoid implying a purchase.
- `Q-004` Adapter generation and capability matrix: resolved in Harness
  portability.
- `Q-005` `A8` performs per-story reviews plus a final integrated review; token
  cost is observable per actor and step.
- `Q-006` Rejection categories: resolved in Handoff contract.
- `Q-007` Mode switching autonomy (resolved by the stakeholder): agents switch
  modes autonomously. Read/write and command execution permissions and approvals
  are managed by the harness and trusted as configured.
- `Q-008` Confirmed by the stakeholder (2026-11-19): agents declare
  abstract tiers (`deep-reasoning`, `balanced`, `fast`), adapters map them to
  harness model IDs, and projects can override the tier or set a concrete model
  per harness.
- `Q-009` Confirmed by the stakeholder: if a harness cannot honor the requested model, fall back
  to the session model without blocking, and record and warn.
- `Q-010` Confirmed by the stakeholder: default tiers are as in the Model assignment table
  (`deep-reasoning` for `A2`, `A4`, `A8`; `balanced` for the rest). Overrides are
  per agent or overlay, not per workflow step.
- `Q-011` Confirmed by the stakeholder (2026-11-19): a project kick-off (`W0`)
  is part of v4. It covers only the settings that are already configurable,
  stores them in `.productcoach/config.yaml` and project standard files, and
  delegates technology and standards to `A4`. The configuration must exist: if
  the stakeholder declines the kick-off, a minimal default configuration is
  written. Running it again edits the existing configuration. Writes use a new
  `write_scope=config`. In existing repositories, the detected stack is proposed
  as draft standards, subject to approval. No backward compatibility is
  required.

## Success criteria
- The same request yields equivalent workflow paths, gates, and artifacts on Copilot
  CLI, OpenCode, and Codex.
- Every rejected handoff in telemetry has complete `rejection_feedback`.
- Telemetry can show, per step, iteration distribution, first-pass acceptance,
  repeated failures, and escape rate.
- Stories and temporary artifacts are purged after acceptance, with PID/PRD as the
  only durable truth.
- No runtime artifact references `lite`/`full`, Change Contract, or Codex-specific
  paths.
- Every increment has a `pid_ref`, passes a freshness check before implementation
  and at closure, and has its PID changes applied when it is `DONE`.
- Every step runs in its `required_mode`, and every mode switch is recorded in
  telemetry.
- Two model profiles can run the same scenario, and the report compares them per
  agent on iterations, escapes, and tokens.
- No `W1` or `W8` run starts in a project without a valid configuration, and a
  kick-off in edit mode changes only the values the stakeholder asked for.
- The stakeholder never needs to look up a code: every agent, workflow, step, and
  limit is shown as `Name (code)`. Every closed PRD has its PID changes applied
  after a freshness check. Every `A8` review and `A7` validation records whether
  independence was achieved. An interrupted work item can be resumed from its
  progress file.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PID-product-coach-v4`
- To be updated when local measurement is available. No `0` is recorded because
  the runtime did not expose native usage.
