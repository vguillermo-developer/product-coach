# PRD - Product Coach v4 Audit Redirection (01)

## Metadata
- id: `PRD-product-coach-v4-audit-redirection-01`
- slug: `product-coach-v4-audit-redirection`
- sequence: `01`
- state: `DONE` (`DRAFT -> TO REFINE -> READY -> QA -> DONE` on 2026-11-20)
- owner: `product-coach`
- date: `2026-11-20`
- pid_ref: `docs/product/v4/PID.md@bd59d4bfe85a2522f6319f8085da9b6f4e47b05c`
- pid_ref_history: [`docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7`]
- coverage_delta: `partial` (`P-04`, `P-05`, `NFR-002`, `FR-013`, `FR-022`,
  `DD-013`, Workflows, Documents and states, Technical stories, Interaction
  modes, Model assignment, Scope excluded, Success criteria)
- depends_on: `PRD-product-coach-increment-01` (increment PRD format, `pid_ref`,
  `skills/check-pid-freshness`)
- source: `docs/product/product-coach-v4-audit.md` (audit of v2, v3, and v4,
  2026-11-19)
- visual_slice: `false`
- implementation pre-authorization: granted (`2026-11-20`, stakeholder: "Ok a todo" and "implement them all sequentially")
- note: this PRD already uses `pid_ref` and a `PID changes` section, the format
  it introduces for every PRD. Provisional IDs (`FR-NEW-n`) are local to this PRD.

## Summary
Apply the conclusions of the v4 audit that still hold after the Increment
workflow was defined. v4 keeps its methodology and its layers. This PRD fixes
the ambiguities the audit found, and keeps the process from turning every
responsibility into another agent, context, document, and handoff:
- readable names for agents, workflows, steps, and limits;
- the PID as the accepted baseline, with PRD changes applied at closure on
  every path;
- roles separated from agent executions, with independence required only where
  it matters;
- a minimal git policy for commits, parallel work, and integration;
- session recovery and preservation of durable decisions before cleanup;
- model tiers marked as an experimental hypothesis.

The audit items about portability, operational writes, and observability are
applied directly to the PRDs that own them (see
[Amendments to other PRDs](#amendments-to-other-prds)).

## Stakeholder decisions (2026-11-20)
- `SD-RED-001` One standard PRD for cross-cutting changes. Specific adjustments
  go directly into the `READY` PRDs that own them. `DONE` PRDs are not changed.
- `SD-RED-002` The Increment PRD is closed first; this PRD depends on it.
- `SD-RED-003` The PID is the accepted baseline. PRDs carry pending changes,
  applied when they close, on the standard path as well.
- `SD-RED-004` A new product may set its PID `READY` as a target vision before
  anything is built. After that, the PID changes only through PRDs.
- `SD-RED-005` Every PRD uses `pid_ref` with a commit hash. The standard path
  runs freshness checks before Implementation (`W5`) and at Review & Acceptance
  (`W7`).
- `SD-RED-006` Code Reviewer (`A8`) review and QA Engineer (`A6`) validation
  always run in an independent context. Other roles may share a context.
- `SD-RED-007` Telemetry records how each role was executed and whether
  independence was achieved.
- `SD-RED-008` No risk classes. The light path is Increment (`W8`); review
  intensity is tuned later with telemetry data.
- `SD-RED-009` Portability means the same invariants and gate outcomes, with
  limitations declared per harness.
- `SD-RED-010` Without real subagents, the run continues; the limitation is
  recorded and reported once.
- `SD-RED-011` "No event is ever lost" becomes explicit pending events plus
  detectable losses.
- `SD-RED-012` A minimal `telemetry.py record` command validates and serializes
  writes; direct writes stay as the fallback. This supersedes `Q-002`.
- `SD-RED-013` Efficacy metrics are added: stakeholder corrections, first-pass
  delivery acceptance, defects after `DONE`, tokens per accepted change, and
  rework tokens. Monetary cost is out of scope.
- `SD-RED-014` Product Coach commits only when it applies PID changes at closure,
  or when the stakeholder authorizes it. Code stays in the working tree.
- `SD-RED-015` Parallel stories use one worktree and temporary branch each; the
  Tech Lead (`A4`) integrates; the integrated review runs after integration.
- `SD-RED-016` One progress file per work item supports resuming a session.
- `SD-RED-017` Durable technical decisions are kept in the PRD implementation
  record, or in project standards when they are lasting constraints.
- `SD-RED-018` The default model tiers are an experimental hypothesis.
- `SD-RED-019` No comparison against the native harness or v3 and no baseline:
  measurement starts from zero with v4.
- `SD-RED-020` Agents, overlays, workflows, steps, and limits are named with
  their existing descriptive names, always shown as `Name (code)`.

## Change goal
- The stakeholder can follow the process without looking up codes.
- At any time it is possible to answer: what behavior is accepted, what change
  is proposed, why, which implementation materializes it, and which evidence
  shows it works.
- Agent executions are added only when they bring independence, isolation, or
  parallelism, and how each role ran is visible.
- Parallel work and interrupted sessions do not lose or corrupt work.

## Current gap
- Codes (`A4`, `W6.2`, `MAX_QA_FIX_CYCLES`) are the main vocabulary; the
  stakeholder must look them up.
- Definition & Refinement (`W2`) edits the PID before implementation, while
  Review & Acceptance (`W7`) syncs it again at closure. The PID mixes accepted and
  proposed behavior. PRD baselines use labels (`@2026-11-19-ready`), not commits.
- Every role is described as an agent instance. Sequential emulation claims
  "identical outputs", and there is no record of whether an independent review
  really happened.
- v4 has no git policy: commits, branches, worktrees, and integration of
  parallel stories are undefined.
- There is no way to resume an interrupted work item, and the cleanup does not
  check that durable decisions were kept.
- The default model tiers are presented as settled, without evidence.

## Scope included
### 1. Naming (`Name (code)`)
- Every agent, overlay, workflow, workflow step, and limit has a display name.
  Codes stay as stable identifiers.
- Product Coach (`A1`) and every document present them as `Name (code)`, for
  example "Code Reviewer (`A8`)" or "Freshness check (`W8.3`)". Tables may use a
  name column next to a code column.
- Requirement IDs (`FR-`, `NFR-`, `DD-`, `UC-`, `R-`, `Q-`) keep their codes. When
  Product Coach mentions one to the stakeholder, it adds a short description.
- Existing names are kept:

| Code | Name | Code | Name |
|---|---|---|---|
| `A1` | Product Coach | `W0` | Project Kick-off |
| `A2` | Product Owner | `W1` | Intake & Discovery |
| `A3` | UX | `W2` | Definition & Refinement |
| `A4` | Tech Lead | `W3` | Readiness |
| `A5` | Software Engineer | `W4` | Technical Design & Planning |
| `A6` | QA Engineer | `W5` | Implementation |
| `A7` | Frontend Engineer | `W6` | Validation |
| `A8` | Code Reviewer | `W7` | Review & Acceptance |
| `committee_member` | Committee Member | `W8` | Increment |
| `proposer_engineer` | Proposer Engineer | | |
| `qa_security` | QA-Security Engineer | | |

- Limits get display names:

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

- Workflow steps get a short name (two to four words, verb or noun phrase) in
  the workflow frontmatter (`name`) and step table, for example "Brief gate
  (`W1.3`)". Names are listed in `workflows/README.md`.
- Telemetry keeps codes; `tools/telemetry.py report` shows `Name (code)`.
- Historical documents (v2, v3, and `DONE` PRDs) are not rewritten.

### 2. PID as the accepted baseline (standard path)
- The PID describes the accepted behavior of the area. PRDs carry the pending
  changes in a `PID changes` section (format of `PRD-product-coach-increment-01`:
  `ADD | MODIFY | REMOVE`, literal `before` for items with an ID).
- Definition & Refinement (`W2`) never edits a `READY` PID. The PID is edited
  only:
  - during its own definition (PID `DRAFT` / `TO REFINE`);
  - when a PRD's PID changes are applied at closure: Review & Acceptance (`W7`)
    for standard PRDs, Closure (`W8.6`) for increments.
- Target baseline: PID metadata `baseline: target | accepted`.
  - A new product may set its PID `READY` with `baseline: target`. It describes
    the initial vision, and its initial PRD breakdown implements it without
    PID changes.
  - When every PRD of the initial breakdown is `DONE`, the Product Owner (`A2`)
    sets `baseline: accepted` during the last closure.
  - Later PRDs always carry PID changes, applied at closure, whatever the
    baseline value.
- `pid_ref` replaces `pid_baseline_from` / `pid_baseline_to` in every new PRD.
  `coverage_delta` is kept.
- A PRD that implements a target baseline without changing it records
  `PID changes: none` and its `coverage_delta`.

### 3. Freshness checks on the standard path
- `skills/check-pid-freshness` (from `PRD-product-coach-increment-01`) runs:
  - at the end of Technical Design & Planning (`W4`), right before the stakeholder
    go-ahead for Implementation (`W5`);
  - in Review & Acceptance (`W7`), after stakeholder acceptance and before the
    PID changes are applied.
- `rebased` updates `pid_ref` and appends the previous ref to `pid_ref_history`.
- Conflict before Implementation (`W5`): PRD `READY -> TO REFINE`, back to
  Definition & Refinement (`W2`) with `rejection_feedback`; nothing is
  implemented.
- Conflict in Review & Acceptance (`W7`): the implemented code is kept; PRD
  `QA -> TO REFINE`; Definition & Refinement (`W2`) revises the PID changes;
  Readiness (`W3`) votes only on the changed parts; Implementation (`W5`) and
  Validation (`W6`) rerun only on what changes. The PID is not changed and the
  PRD is not `DONE` until the conflict is resolved.
- Closure is atomic and resumable as defined for increments: the PID commit is
  re-checked before the closure commit, and applied operations are tracked so
  they are never applied twice.

### 4. Roles and agent executions
- A role (`A1`..`A8` and overlays) is a responsibility with decision rights, not
  a mandatory agent instance.
- Execution modes:

| `execution_mode` | Meaning | Independent |
|---|---|---|
| `subagent` | A fresh context started through the harness | Yes |
| `sequential_pack` | Same session, role switched with a separate context pack | No |
| `shared_context` | The role is performed by the agent that already holds the context (for example the Tech Lead (`A4`) implementing a small story) | No |

- Independence is required for:
  - Code Reviewer (`A8`) reviews;
  - QA Engineer (`A6`) validation.

  Each runs in a fresh context that did not produce the code under review.
- Any other role may share a context with another role. Each role still
  produces its own attributable output (vote, review, story, report).
- The Product Coach (`A1`) chooses the simplest mode that meets these rules. A
  `subagent` is also used when real parallelism or context isolation brings a
  clear benefit (for example parallel stories, or a context that would
  otherwise grow too large).
- When the harness cannot start a fresh context for a required independent
  role, the run continues, the step records `independence: not_achieved`, and
  the Product Coach (`A1`) informs the stakeholder once per session.
- No risk classes or intensity levels are introduced. The light path is
  Increment (`W8`). Review intensity is revisited in a future PRD with telemetry
  data.
- Telemetry fields per step: `execution_mode` and `independence`
  (`achieved` | `not_achieved` | `not_required`) (consumed by
  `PRD-product-coach-v4-observability-01`).

### 5. Git policy
- Commits by Product Coach:
  - Closure commit: when PID changes are applied (Review & Acceptance (`W7`) or
    Closure (`W8.6`)), the Product Owner (`A2`) commits only the PID and the
    closed PRD.
  - Any other commit only with explicit stakeholder authorization, recorded as
    a `stakeholder_decision`.
- Implemented code stays uncommitted in the main working tree for the
  stakeholder to review. At closure, the Product Coach (`A1`) states which code
  changes are still uncommitted and offers to commit them (with authorization).
- Sequential stories work directly in the main working tree.
- Parallel stories (Implementation (`W5`)):
  - each parallel story runs in its own git worktree on a temporary branch;
  - commits on temporary story branches are operational and local; they never
    reach the stakeholder's branches;
  - the Tech Lead (`A4`) integrates each finished story into the main working
    tree as uncommitted changes (for example `git merge --squash --no-commit`),
    with the new `write_scope=integration`;
  - integration conflicts that need code edits return to the owning implementer
    with `rejection_feedback`; collisions count toward `MAX_HOTSPOT_COLLISIONS`
    (Parallel collisions);
  - the Code Reviewer (`A8`) integrated review runs after integration;
  - temporary branches and worktrees are removed after integration.
- Worktrees isolate files, not resources: shared non-git resources (databases,
  ports, external services) are declared in the plan, and stories that share
  them run sequentially.
- Worktrees are not a security sandbox.
- The worktree location is decided in Technical Design & Planning (`W4`) of this
  PRD; it must be gitignored or outside the main working tree.

### 6. Session recovery
- One progress file per work item: `.productcoach/tmp/<work-id>/progress.md`.
- Fields: `work_id`, PRD ref and state, current workflow and step (`Name (code)`),
  last completed step, open handoffs, active artifacts (stories, worktrees,
  pending events), pending stakeholder decisions, and the next action.
- Updated at every step end and handoff by the actor that completes the step.
- At session start, the Product Coach (`A1`) lists open work items from their
  progress files and offers to resume.
- Purged with the other temporary artifacts at closure.

### 7. Durable decisions before cleanup
- Before purging temporary artifacts at closure, the Product Coach (`A1`) checks
  that durable decisions are recorded:
  - technical decisions and their rationale for this change: PRD section
    `Implementation record`, written by the Product Owner (`A2`) from the Tech
    Lead (`A4`) input;
  - lasting technical constraints for the project: project standards, proposed
    by the Tech Lead (`A4`) and written only after stakeholder approval
    (`write_scope=config`);
  - verified behavior: tests and the validation report reference.
- Cleanup does not start until the check passes. Telemetry is never purged.

### 8. Corrections of closed work
- A PRD or increment that corrects the result of closed work records
  `corrects: <work_id>` and `correction_class`:
  - `avoidable`: the delivered result missed agreed criteria, or misread the
    request;
  - `new_information`: the stakeholder changed or added requirements based on
    information not available before.
- The Product Coach (`A1`) proposes the class, and the stakeholder confirms it.
- Clarification questions during discovery are never counted as corrections.

### 9. Model tiers as a hypothesis
- The default tier assignment (`core/models.md`) is marked as an experimental
  hypothesis, to be confirmed or changed with telemetry data (model profile
  comparison).

## Scope excluded
- Comparative evaluation against the native harness or v3, and any baseline
  measurement.
- Risk classes or control-intensity levels.
- Monetary cost.
- A distributed workflow engine, vector database, agent-to-agent protocol, or
  autonomous memory.
- Rewriting `DONE` PRDs or v2/v3 documents.
- Renaming codes.

## Use cases
- `UC-NEW-1` The stakeholder reads "QA Engineer (`A6`) rejected Validation
  (`W6`)" and understands it without looking up the codes.
- `UC-NEW-2` A standard PRD is defined while another PRD closes and changes the
  PID; the freshness check before Implementation (`W5`) rebases or flags a
  conflict.
- `UC-NEW-3` On a harness without subagents, the Code Reviewer (`A8`) review
  runs sequentially; the run continues, and the stakeholder is told that the
  review was not independent.
- `UC-NEW-4` Two stories run in parallel worktrees; the Tech Lead (`A4`)
  integrates them, and the Code Reviewer (`A8`) reviews the integrated result.
- `UC-NEW-5` A session ends during Implementation (`W5`); the next session
  resumes from the progress file.
- `UC-NEW-6` The stakeholder rejects a closed increment; a new increment with
  `corrects` and `correction_class` is opened.

## Requirements
- `RED-001` Every agent, overlay, workflow, workflow step, and limit has a
  display name, and Product Coach (`A1`) and documents present them as
  `Name (code)`.
- `RED-002` Definition & Refinement (`W2`) never edits a `READY` PID. PID changes
  live in the PRD and are applied at closure.
- `RED-003` A PID declares `baseline: target | accepted`; `target` switches to
  `accepted` when its initial PRD breakdown is `DONE`.
- `RED-004` Every new PRD records `pid_ref` and a `PID changes` section.
- `RED-005` The standard path runs the freshness check before the Implementation
  (`W5`) go-ahead and before applying PID changes in Review & Acceptance (`W7`),
  with the conflict handling defined above.
- `RED-006` Roles are separated from executions; every step records
  `execution_mode` and `independence`.
- `RED-007` Code Reviewer (`A8`) review and QA Engineer (`A6`) validation run in
  a fresh context. When that is impossible, the run continues, records
  `independence: not_achieved`, and the stakeholder is informed once per session.
- `RED-008` Product Coach commits only the PID and the closed PRD at closure, or
  with recorded stakeholder authorization.
- `RED-009` Parallel stories run in separate worktrees and temporary branches,
  the Tech Lead (`A4`) integrates them as uncommitted changes, and the integrated
  review runs after integration.
- `RED-010` Each open work item has a progress file that lets a new session
  resume it.
- `RED-011` Cleanup starts only after durable decisions are recorded in the PRD
  implementation record or in approved project standards.
- `RED-012` Corrections of closed work record `corrects` and `correction_class`.
- `RED-013` `core/models.md` marks the default tiers as an experimental
  hypothesis.

## Acceptance criteria
- `AC-RED-001` `tools/check_layout.py` fails when an agent, overlay, workflow,
  workflow step, or limit has no display name.
- `AC-RED-002` `agents/product-coach.md` (Output format and Stakeholder
  interaction) requires `Name (code)` for agents, workflows, steps, and limits,
  and a short description for requirement IDs.
- `AC-RED-003` No workflow step edits a `READY` PID outside Review & Acceptance
  (`W7`) and Closure (`W8.6`); `tools/check_layout.py` checks the `maintain-pid`
  steps.
- `AC-RED-004` Walkthrough fixtures cover: `fresh`, `rebased`, a conflict before
  Implementation (`W5`), and a conflict in Review & Acceptance (`W7`) that keeps
  the code and returns to Definition & Refinement (`W2`).
- `AC-RED-005` A fixture where the Code Reviewer (`A8`) runs as
  `sequential_pack` records `independence: not_achieved`, and only one
  stakeholder warning per session.
- `AC-RED-006` The Tech Lead (`A4`) implementing a story in `shared_context` is
  valid; the Code Reviewer (`A8`) reviewing in `shared_context` with the
  implementer is reported as `not_achieved`.
- `AC-RED-007` No runtime instruction tells an agent to commit code without a
  recorded stakeholder authorization; the closure commit contains only the PID
  and the closed PRD.
- `AC-RED-008` A plan with two parallel stories produces two worktrees; after
  integration, the main working tree holds the uncommitted changes, the temporary
  branches and worktrees are gone, and the integrated review follows.
- `AC-RED-009` Given a progress file at Implementation (`W5`), a new session
  resumes at the recorded step without repeating completed steps.
- `AC-RED-010` Cleanup is blocked while the durable decision check is not passed.
- `AC-RED-011` `skills/write-prd` writes `pid_ref`, `PID changes`, and, when they
  apply, `corrects` and `correction_class`.

## Amendments to other PRDs
Applied together with this PRD (2026-11-20):

| PRD | Change | State |
|---|---|---|
| `PRD-product-coach-increment-01` | Validation completed: `Q-1` and `Q-2` resolved; functional criteria validated by the QA Engineer (`A6`); delegated closure; conflict at closure; eligibility; literal `before` | `DONE` (2026-11-20) |
| `PRD-product-coach-v4-observability-01` | `record` command (supersedes `Q-002`); efficacy metrics; `execution_mode`, `independence`, `acceptance_basis`; freshness, PID sync, and correction events; Increment (`W8`) health; detection of missing events | `READY -> TO REFINE` |
| `PRD-product-coach-v4-harness-adapters-01` | Same invariants and gate outcomes instead of identical behavior; limitations register; harness security guarantees in the capability matrix; conformance scenarios for Increment (`W8`) and missing subagents | `READY -> TO REFINE` |
| `PRD-product-coach-v4-interaction-modes-01` | Pending events instead of "never lost"; Increment (`W8`) step references | `READY` (refinement record) |
| `PRD-product-coach-v4-observability-export-01` | None: `OBX-003` (no corrupted lines from parallel agents) is covered by `record` | `DRAFT` |
| `DONE` PRDs | None | - |

## Audit traceability
| Audit item | Decision | Where |
|---|---|---|
| `AUD-01` Roles vs executions | Applied | Section 4 |
| `AUD-02` `change_brief` | Superseded by the increment PRD | `PRD-product-coach-increment-01` |
| `AUD-03` PID/PRD authority | Applied | Sections 2, 3, 8 |
| `AUD-04` Portability | Applied | `PRD-product-coach-v4-harness-adapters-01` |
| `AUD-05` Modes and writes | Applied | `PRD-product-coach-v4-interaction-modes-01`; `write_scope=integration` here |
| `AUD-06` Token observability | Applied | `PRD-product-coach-v4-observability-01` |
| `AUD-07` Proportional controls | Not applied as risk classes; Increment is the light path | Section 4 |
| `AUD-08` Parallel isolation | Applied | Section 5 |
| `AUD-09` Context after closure | Applied | Sections 6, 7 |
| `AUD-10` Security controls | Applied as a capability matrix dimension | `PRD-product-coach-v4-harness-adapters-01` |
| `AUD-11` Model tiers | Applied | Section 9 |
| `AUD-12` Evaluation | Not applied: no comparison or baseline; efficacy metrics only | `PRD-product-coach-v4-observability-01` |

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Section "Metadata" | Section summary: area, target version, state, readiness, type, date, language, baselines | Adds `baseline: target` with `target_scope`: the PRDs of the section "PRD breakdown" |
| MODIFY | `P-04` | "`P-04` **Single source of truth**: PID is the current specification; PRDs are the history of deltas; everything else is operational and temporary." | "`P-04` **Single source of truth**: the PID is the accepted current specification; PRDs carry pending and historical deltas, applied to the PID when they close; git holds the implementation; everything else is operational and temporary." |
| MODIFY | `P-05` | "`P-05` **Separation of concerns**: product definition, technical design, implementation, review, and validation are owned by different agents." | "`P-05` **Separation of concerns**: product definition, technical design, implementation, review, and validation are owned by different roles. A role is a responsibility, not necessarily a separate agent execution; code review and validation run in an independent context." |
| ADD | Section "Naming" (after "Actors") | - | Section 1 of this PRD: display names for agents, overlays, workflows, steps, and limits, presented as `Name (code)` |
| MODIFY | Section "Workflows", `W2` row, exit | "PID updated as needed + PRD `TO REFINE` handed to `W3`" | "PRD `TO REFINE` with its PID changes handed to `W3`; a `READY` PID is never edited" |
| MODIFY | Section "Workflows", `W7` row, exit | "Stakeholder accepts: PRD `DONE`, PID synced by `A2` and presented by `A1`, temporary artifacts purged" | "Stakeholder accepts: freshness check, PID changes applied and committed by `A2` and presented by `A1`, PRD `DONE`, durable decisions recorded, temporary artifacts purged" |
| ADD | Section "Workflows", rules | - | "A freshness check runs before the `W5` go-ahead and before PID changes are applied in `W7`; conflicts follow the conflict handling of `PRD-product-coach-v4-audit-redirection-01`." |
| ADD | Section "Documents and states" | - | "Every PRD records `pid_ref` (PID path and commit hash) and a `PID changes` section; `pid_baseline_from`/`pid_baseline_to` remain only in older PRDs. A PID declares `baseline: target \| accepted`. PRD transitions add `QA -> TO REFINE` for a freshness conflict at closure. Corrections of closed work record `corrects` and `correction_class`." |
| MODIFY | Section "Technical stories (temporary)", deletion bullet | "Stories are deleted once the stakeholder confirms correct implementation of the PRD (`W7` acceptance). Telemetry keeps story ids, not content." | "Stories are deleted at closure, after durable decisions are recorded in the PRD implementation record or in approved project standards. Telemetry keeps story ids, not content." |
| ADD | Section "Roles and executions" (after "Technical stories") | - | Sections 4, 5, 6, and 7 of this PRD: execution modes and independence, git policy, session recovery, durable decisions before cleanup |
| MODIFY | Section "Interaction modes", `write_scope` bullet | "`write_scope` values: `docs` (PID/PRD), `tmp` (`.productcoach/tmp/`), `code` (story boundaries only), and `config` (`.productcoach/config.yaml` and the project standard files under `standards.path`)." | "`write_scope` values: `docs` (PID/PRD), `tmp` (`.productcoach/tmp/`), `code` (story boundaries only), `integration` (merging parallel story branches into the main working tree, `A4` only), and `config` (`.productcoach/config.yaml` and the project standard files under `standards.path`)." |
| MODIFY | Section "Model assignment" | Section summary: tiers, default assignment, project override, harness limits | Adds: "The default assignment is an experimental hypothesis, to be confirmed or changed with model profile comparisons in telemetry." |
| MODIFY | `FR-013` | "`FR-013` `W5` supports multiple `A5`/`A7` instances in parallel with disjoint ownership." | "`FR-013` `W5` supports multiple `A5`/`A7` instances in parallel with disjoint ownership; each parallel story runs in its own git worktree and temporary branch, and `A4` integrates them before the integrated review." |
| MODIFY | `FR-022` | "`FR-022` Technical stories are temporary and purged after `W7` acceptance." | "`FR-022` Technical stories and other temporary artifacts are purged at closure, after durable decisions are recorded." |
| ADD | `FR-NEW-1` | - | Every agent, overlay, workflow, workflow step, and limit has a display name; `A1` and documents present them as `Name (code)`. |
| ADD | `FR-NEW-2` | - | `W2` never edits a `READY` PID; PRD PID changes are applied at closure (`W7` or `W8.6`). |
| ADD | `FR-NEW-3` | - | Every PRD records `pid_ref`; freshness checks run before the `W5` go-ahead and before PID changes are applied in `W7`. |
| ADD | `FR-NEW-4` | - | Every step records `execution_mode` and `independence`; `A8` review and `A6` validation require a fresh context, and when it is unavailable the run continues and the stakeholder is informed once per session. |
| ADD | `FR-NEW-5` | - | Product Coach commits only the PID and the closed PRD at closure, or with recorded stakeholder authorization. |
| ADD | `FR-NEW-6` | - | Each open work item keeps a progress file that allows resuming it in a new session. |
| ADD | `FR-NEW-7` | - | Cleanup starts only after durable decisions are recorded. |
| ADD | `FR-NEW-8` | - | Corrections of closed work record `corrects` and `correction_class` (`avoidable` \| `new_information`). |
| MODIFY | `NFR-002` | "`NFR-002` Determinism: same input and evidence yield the same workflow decisions." | "`NFR-002` Determinism of contracts: transitions, gates, limits, and schemas are checkable rules; the same recorded inputs and evidence yield the same rule outcomes. Model reasoning itself is not deterministic." |
| MODIFY | `DD-013` | "`DD-013` Agents reference abstract model tiers. Concrete model IDs live in per-harness adapter mappings and project overrides, so the canonical source stays harness-neutral and setups can be compared." | "`DD-013` Agents reference abstract model tiers. Concrete model IDs live in per-harness adapter mappings and project overrides, so the canonical source stays harness-neutral and setups can be compared. The default assignment is an experimental hypothesis." |
| ADD | `DD-NEW-1` | - | Roles are responsibilities; executions adapt to the harness and the task. Independence is required only for code review and validation. There are no risk classes. |
| ADD | `DD-NEW-2` | - | The PID is the accepted baseline; PRDs carry deltas applied at closure, pinned by `pid_ref`. |
| ADD | `DD-NEW-3` | - | Minimal git policy: closure commits for PID and PRD only; code stays uncommitted; parallel stories use temporary worktrees and branches. |
| MODIFY | `DD-003` | "`DD-003` Workflows follow the agile lifecycle (`W1..W7`) plus a small-change workflow (`W8`) and a project kick-off (`W0`), not cost modes." | "`DD-003` Workflows follow the agile lifecycle (`W1..W7`) plus the Increment workflow (`W8`) and a project kick-off (`W0`), not cost modes." |
| MODIFY | `R-006` | "`R-006` Removing `lite` may increase cost for trivial changes. Mitigation: `W8` for small changes; measure tokens per step." | "`R-006` Removing `lite` may increase cost for trivial changes. Mitigation: Increment (`W8`) for small increments; measure tokens per step." |
| ADD | `R-NEW-1` | - | Shared contexts weaken role separation. Mitigation: independence required for `A8` and `A6`, recorded per step. |
| ADD | `R-NEW-2` | - | The PID closure commit may precede the code commit. Mitigation: `A1` reports uncommitted code at closure and offers to commit it. |
| ADD | `R-NEW-3` | - | Integration of parallel stories may conflict. Mitigation: disjoint boundaries, implementer-owned conflict resolution, and `MAX_HOTSPOT_COLLISIONS`. |
| ADD | Section "Scope excluded" | - | "Comparative evaluation against the native harness or v3; risk classes; monetary cost." |
| ADD | Section "Success criteria" | - | "The stakeholder never needs to look up a code: every agent, workflow, step, and limit is shown as `Name (code)`. Every closed PRD has its PID changes applied after a freshness check. Every `A8` review and `A6` validation records whether independence was achieved. An interrupted work item can be resumed from its progress file." |

## Affected artifacts (for implementation)
- `core/document-model.md`, `core/operational-artifacts.md`, `core/modes.md`,
  `core/models.md`, `core/limits.md`, `core/principles.md`,
  `core/schemas/workflow.v1.yaml`, `core/schemas/agent.v1.yaml`,
  `core/schemas/handoff.v1.yaml`.
- `workflows/README.md`, `workflows/W2-definition-refinement.md`,
  `workflows/W4-technical-design-planning.md`, `workflows/W5-implementation.md`,
  `workflows/W7-review-acceptance.md`, and step names in every workflow.
- `agents/*.md` (display names, execution rules), `agents/product-coach.md`
  (Actor resolution, Parallelism and fallback policy, Output format, session
  start), `agents/tech-lead.md` (integration).
- `skills/write-prd`, `skills/maintain-pid`, `skills/refine-prd`,
  `skills/decompose-stories`, `skills/implement-story`, `skills/review-code`,
  `skills/document-change`, `skills/record-telemetry`.
- `tools/check_layout.py`, `tools/workflow_rules.py`, `tests/handoffs/`.
- `MANIFEST.md`.

## Implementation order
1. `PRD-product-coach-increment-01`.
2. This PRD.
3. Interaction modes, engineering standards, observability, harness adapters,
   and project kick-off, as in the PID breakdown.

## Risks
- `R-RED-001` Naming every step adds maintenance. Mitigation: names live in the
  workflow frontmatter and are checked by `tools/check_layout.py`.
- `R-RED-002` Applying PID changes only at closure delays visible PID updates
  for long PRDs. Mitigation: open PRDs and their PID changes are listed by
  `A1` when context is needed.

## Open questions
- None.

## Refinement record (Definition & Refinement (`W2.4`), 2026-11-20)
- Tech Lead (`A4`) feasibility notes:
  - Step names: one `name` per step id in the workflow frontmatter, checked by
    `tools/check_layout.py`; overlay and limit names live in
    `agents/overlays.md` frontmatter and `core/limits.md`.
  - Freshness on the standard path reuses `tools/pid_freshness.py` (Increment);
    the walkthrough engine already supports reject targets for the conflict paths.
  - Execution modes and independence are rules plus telemetry fields; telemetry
    tooling arrives with `PRD-product-coach-v4-observability-01`, so this PRD
    defines the fields in `core/schemas/telemetry_event.v1.yaml` and the rules
    in agents and workflows.
  - Git policy is instructions plus `write_scope=integration`; worktrees live
    under `.productcoach/worktrees/` (gitignored), decided here as `W4` input.
- Product Owner (`A2`): `DD-003` and `R-006` rows added to the PID changes, to
  remove the remaining "small-change" wording after the Increment PRD.

## Freshness check record
- `2026-11-20` before the implementation go-ahead (`tools/pid_freshness.py
  check`): PID changed since `18b83e9` (Increment closure `bd59d4b`); every
  operation passes the mechanical check -> `rebased`. Semantic check (`A2`): the
  Increment changes touch only `W8` items and do not contradict any `after` of
  this PRD. `pid_ref` updated to `bd59d4b`.
- `2026-11-20` `W7.2` closure check (`python3 tools/pid_freshness.py check`):
  `pid_ref` `bd59d4bfe85a2522f6319f8085da9b6f4e47b05c`; current PID commit
  `bd59d4bfe85a2522f6319f8085da9b6f4e47b05c`; result `fresh` (PID unchanged and
  clean; 26 operations `pass`, 8 section-level operations `skipped` for the
  semantic check, 0 failing); semantic check not required.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: covers every audit item kept by the stakeholder; PID
  changes quoted literally
- `UX` (weight 1): approve: `Name (code)` naming addresses the stakeholder's
  readability problem; `visual_slice=false`
- `Tech Lead` (weight 2): approve: feasible with stdlib tooling and existing
  checks; worktree location decided
- weighted_result: `4/4`
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-20)
- note: committee emulated sequentially by a single model (bootstrap)

## Implementation record
Implemented on `2026-11-20` (Implementation (`W5`)) by a single agent that
emulated the roster sequentially (`sequential_pack`, bootstrap): independence of
the Code Reviewer (`A8`) review and the QA Engineer (`A6`) validation was
`not_achieved` for this run and is left to the coordinator. No code was
committed.

### Stories
- S1 Naming (section 1): `name` for every workflow step (frontmatter and a Name
  column in every body Steps table), `workflows/README.md` index Name column and
  a "Names" section, overlay display names (`<overlay>_display_name` in
  `agents/overlays.md`, Name column in the generated `agents/INDEX.md`), a Name
  column in `core/limits.md`, new `core/naming.md` (canonical for display
  names, loaded by Product Coach (`A1`)), a "Names" rule in
  `core/principles.md`, and `Name (code)` rules in `agents/product-coach.md`
  (Stakeholder interaction, Output format) and `SKILL.md`.
- S2 PID as accepted baseline (sections 2, 8): `core/document-model.md` (PID
  baseline `target | accepted`, "PID changes and `pid_ref`" for every PRD,
  `QA -> TO REFINE`, corrections with `corrects` + `correction_class`, git
  policy, PID update policy, PRD content minimum with `Implementation record`);
  PID definition (`W2.2`) edits only a PID in `DRAFT`/`TO REFINE`; skills
  `maintain-pid` (`apply-increment` generalized to `apply-prd-changes`, baseline
  switch), `write-prd`, `refine-prd`, `document-change`; `P-04`/`P-05` aligned
  with the PID.
- S3 Freshness on the standard path (section 3): Freshness and go-ahead
  (`W4.6`, Product Owner (`A2`) `check-pid-freshness` before the go-ahead),
  Freshness and PID changes (`W7.2`), PRD closure (`W7.3`, implementation
  record and closure commit), Closure report and cleanup (`W7.4`);
  `skills/check-pid-freshness`; `tools/pid_freshness.py` accepts
  `PID changes: none`; `freshness_outcome` routes `W4.6` and `W7.2`.
- S4 Roles and executions (section 4): execution modes and independence in
  `agents/product-coach.md` (replaces "Parallelism and fallback policy") and
  `workflows/README.md` (Roles and executions); `independence: required` on every
  Code Reviewer (`A8`) `review-code` and QA Engineer (`A6`) `validate-technical`
  step; `execution_mode`, `independence`, `agent_context_id` in
  `core/schemas/telemetry_event.v1.yaml` (fields only); `sender_context_id` in
  `handoff.v1`; skills `review-code`, `validate-technical`, `record-telemetry`;
  agents `code-reviewer`, `qa-engineer`.
- S5 Git policy (section 5): `write_scope=integration` (Tech Lead (`A4`) only) in
  `core/modes.md`, `workflow.v1`, `agent.v1`, and `agents/tech-lead.md`
  (`agent(integration)`, integration responsibility, `W7`); Implementation
  (`W5`) Git policy (worktrees under `.productcoach/worktrees/<work-id>/<story-id>/`,
  branches `pc/<work-id>/<story-id>`, integration in Integration and review
  (`W5.3`) before the integrated review, conflicts to the implementer, cleanup,
  shared non-git resources); `story.v1` (`shared_resources`, `worktree`,
  `branch`, `ST-005`); `stakeholder_decision: commit_authorization`; skills
  `decompose-stories`, `implement-story`; `.gitignore`.
- S6 Session recovery and durable decisions (sections 6, 7): progress file
  (`core/schemas/progress.v1.yaml`, `core/operational-artifacts.md` Session
  recovery, `workflows/README.md` rule, `A1` Session start); durable decision
  checklist (`core/operational-artifacts.md`) before the purge in `W7.4` and
  `W8.6`; `Implementation record` in `W7.3` and `W8.6`.
- S7 Model tiers (section 9): `core/models.md` marks the default assignment as
  an experimental hypothesis.
- S8 Tools and tests: `tools/check_layout.py` (display names of agents,
  overlays, workflows, steps, and limits; README Names; step name per
  `step_id`; Name column in the body tables; `independence: required`;
  `maintain-pid` only at `W7.2`/`W8.6` or with "PID in DRAFT or TO REFINE";
  `integration` reserved to `A4`; `W4`/`W7` events; no instruction to commit code
  without authorization); `tools/workflow_rules.py` (`freshness_outcome` for
  `W4.6`/`W7.2`, `prd_transition_allowed`, `independence_outcome`,
  `step_requires_independence`, `evaluate_executions`, `worktree_plan`,
  `integration_sequence`, `check_plan` `ST-005`, `parse_progress`,
  `resume_point`, `cleanup_allowed`, `resume` CLI, `validate progress`);
  `tools/build_adapters.py` (overlay names); `tools/pid_freshness.py`
  (standard PRDs, `PID changes: none`). Tests: `tests/handoffs/test_redirection.py`
  (33), walkthroughs `W4-freshness-conflict-back-to-w2` and
  `W7-freshness-conflict-keeps-code`, execution fixtures `AC-RED-005`/`AC-RED-006`,
  progress fixture, `tests/freshness` `StandardPrdTest` (3); existing tests
  adapted to the Name column, `agent(integration)`, and step names.

### Decisions
- `D-1` Step names live in a `name` field of every frontmatter step entry
  (entries sharing a `step_id` share the name) and in a Name column of the body
  Steps table (second column), checked against the frontmatter and against the
  `workflows/README.md` Names section.
- `D-2` No step was renumbered: the freshness check before the go-ahead is an
  `A2` entry of Freshness and go-ahead (`W4.6`); `A4` integration is an entry of
  Integration and review (`W5.3`) before the `A8` integrated review; worktree
  creation is an `A4` entry of Story implementation (`W5.1`). Escalation
  attribution ignores the `integration` entries (`responsible_actor`).
- `D-3` `Name (code)` is applied to new and edited text, tables, and headings;
  existing runtime sentences were not rewritten in bulk (`core/naming.md`).
- `D-4` A code commit authorized by the stakeholder
  (`stakeholder_decision: commit_authorization`) is executed by the Tech Lead
  (`A4`) with `write_scope=integration`, as a conditional entry of `W7.4` and
  `W8.6`; Product Coach (`A1`) keeps `agent(tmp)` only. `write_scope=integration`
  keeps the PID definition (merging parallel story branches into the main
  working tree, `A4` only); worktree and temporary-branch management and the
  authorized code commit are part of that same `A4` activity (`core/modes.md`).
  The only other commits are operational and local, never on the stakeholder's
  branches and never pushed: each parallel implementer (`A5`/`A7`,
  `write_scope=code`) commits its finished story, and every fix, in its worktree
  on `pc/<work-id>/<story-id>`, and `A4` creates the snapshot commit of
  `pc/<work-id>/base`. The commit-policy check (`D-6`) allows a line that names
  the temporary story branch.
- `D-5` One integration procedure for both paths (`workflows/W5-implementation.md`,
  Git policy; `integration_sequence`). `A4` always creates the temporary base
  branch `pc/<work-id>/base`: `HEAD` when the main working tree is clean;
  otherwise (for example uncommitted `foundation` stories) a snapshot commit built
  in a temporary index (`GIT_INDEX_FILE=<tmp> git add -A`, `git write-tree`,
  `git commit-tree <tree> -p HEAD`), which includes untracked non-ignored files
  and never touches the stakeholder's index (`git stash create` was dropped: it
  keeps tracked files only). Story worktrees start from the base; each story is
  integrated with `git diff --binary pc/<work-id>/base pc/<work-id>/<story-id> | git apply`
  as unstaged changes (new files untracked), atomically (nothing applied on
  failure, which returns to the implementer with `rejection_feedback`). Not used:
  `git merge --squash --no-commit` (stages into the stakeholder's index and
  leaves conflict markers on failure) and `git apply --index`/`--3way` (require
  and modify the index; fail on unstaged paths). After integration `A4` removes
  the worktrees (`git worktree remove`, never `--force`, so uncommitted story
  work is never deleted), the story branches, and `pc/<work-id>/base`. The
  example in section 5 (`git merge --squash --no-commit`) is replaced by this
  procedure; the outcome (uncommitted changes in the main working tree) is the
  same.
- `D-6` The commit-policy check (`AC-RED-007`) is line-based: an imperative "commit
  the code/changes/story/implementation/work/diff" fails unless the line names the
  authorization or is a prohibition (negation, "Must not do" section). One
  qualifier word is matched ("commit the finished story"; never PID/PRD), and a
  line that names the temporary story branch (`pc/<work-id>/<story-id>`,
  "temporary branch") is allowed (`D-4`).
- `D-7` The `READY`-PID check (`AC-RED-003`) allows `maintain-pid` writes only in
  `W7.2` and `W8.6`, or with a step condition containing "PID in DRAFT or TO
  REFINE" (PID definition (`W2.2`)).
- `D-8` `core/schemas/telemetry_event.v1.yaml` stays a stub owned by the
  observability PRD; it only declares the `execution_mode`, `independence`, and
  `agent_context_id` fields. `tools/telemetry.py report` (`Name (code)` in
  reports) is out of this PRD (observability).
- `D-9` The progress file is Markdown with a YAML frontmatter validated by
  `progress.v1`; `resume_point` returns the step to run and the completed steps
  to skip; a recorded `current_step` equal to `last_completed_step` resumes at the
  next step.
- `D-10` `cleanup_allowed` encodes the durable decision checklist; lasting
  constraints `pending_approval` block cleanup. Writing project standards needs
  `write_scope=config` (interaction modes / project kick-off PRDs); this PRD adds
  no step for it.
- `D-11` `PID changes: none` is accepted by `tools/pid_freshness.py` (empty
  operation list) for PRDs that implement a target baseline.
- `D-12` PID metadata: `baseline: target` with `target_scope` = the PRDs of the
  section "PRD breakdown" (this PRD and the Increment PRD are not part of it).
- `D-13` The stakeholder confirms `correction_class` through `A1`; the class is
  recorded in the PRD metadata (`corrects` + `correction_class`).

### Code review fixes (2026-11-20)
The independent Code Reviewer (`A8`) rejected the git policy; fixed:
- HIGH: parallel story work was never committed to its temporary branch, so
  integration merged nothing and `git worktree remove` failed or deleted work.
  Now each parallel implementer commits the finished story in its worktree on
  `pc/<work-id>/<story-id>` (operational, local, never pushed), stated in
  `skills/implement-story`, `W5` (exit criteria, outputs, Git policy),
  `workflows/README.md`, `core/modes.md`, `core/document-model.md`,
  `core/operational-artifacts.md`, `agents/software-engineer.md`,
  `agents/frontend-engineer.md`, and `agents/tech-lead.md`.
  `integration_sequence` gives every parallel `implement` action a `commit` with
  its own `branch`; no other action commits.
- MEDIUM: the temporary-base fallback lost untracked files (`git stash create`),
  failed on unstaged paths (`git apply --3way`), and never removed
  `pc/<work-id>/base`; replaced as in `D-5`.
- Minor: `core/modes.md` defines `write_scope=integration` with the PID sentence
  and lists worktree/branch management and the authorized code commit as part of
  the same `A4` integration activity (`D-4`).
- `tools/check_layout.py` commit-policy check: also catches a qualified
  instruction ("commit the finished story"); a line that names the temporary
  story branch is allowed.
- End-to-end verification (git 2.54, scratch repositories, then as
  `GitPolicyEndToEndTest`, which runs the commands of `integration_sequence`):
  fallback with a modified tracked file, a new untracked file, and a
  stakeholder-staged file in the main working tree, base built in a temporary
  index, two worktrees on story branches, edits (text, new, binary) committed on
  the story branches, both integrated into the main working tree as unstaged
  changes, worktrees and all `pc/*` branches removed: `HEAD`, branch, and the
  stakeholder's index (`git ls-files -s`) unchanged, foundation and story changes
  present. Same for the clean-tree path. Also verified: an integration conflict
  applies nothing; `git worktree remove` refuses a worktree with uncommitted
  work; `git merge --squash --no-commit` stages the changes into the index and
  leaves conflict markers on a conflict.

### Test results
- `python3 tools/check_layout.py`: OK (2539 checks).
- `python3 tools/build_adapters.py --check`: OK.
- `python3 -m unittest discover -s tests -t .`: 116 tests OK (37 new).

## Closure record
- PID commit used by the closure freshness check:
  `bd59d4bfe85a2522f6319f8085da9b6f4e47b05c` (`W7.2`, `fresh`).
- PID changes applied to the working tree on `2026-11-20`
  (`python3 tools/pid_freshness.py status`: 30 `applied`, 0 `pending`, 4 `unknown`
  section-level operations (1, 4, 10, 12) confirmed as applied by hand):

| # | Op | Target | Final ID | Status |
|---|---|---|---|---|
| 1 | MODIFY | Section "Metadata" (`baseline: target`, `target_scope`) | - | applied |
| 2 | MODIFY | `P-04` | `P-04` | applied |
| 3 | MODIFY | `P-05` | `P-05` | applied |
| 4 | ADD | Section "Naming" (after "Actors") | - | applied |
| 5 | MODIFY | Section "Workflows", `W2` row, exit | - | applied |
| 6 | MODIFY | Section "Workflows", `W7` row, exit | - | applied |
| 7 | ADD | Section "Workflows", rules | - | applied |
| 8 | ADD | Section "Documents and states" | - | applied |
| 9 | MODIFY | Section "Technical stories (temporary)", deletion bullet | - | applied |
| 10 | ADD | Section "Roles and executions" (after "Technical stories") | - | applied |
| 11 | MODIFY | Section "Interaction modes", `write_scope` bullet | - | applied |
| 12 | MODIFY | Section "Model assignment" | - | applied |
| 13 | MODIFY | `FR-013` | `FR-013` | applied |
| 14 | MODIFY | `FR-022` | `FR-022` | applied |
| 15 | ADD | `FR-NEW-1` | `FR-059` | applied |
| 16 | ADD | `FR-NEW-2` | `FR-060` | applied |
| 17 | ADD | `FR-NEW-3` | `FR-061` | applied |
| 18 | ADD | `FR-NEW-4` | `FR-062` | applied |
| 19 | ADD | `FR-NEW-5` | `FR-063` | applied |
| 20 | ADD | `FR-NEW-6` | `FR-064` | applied |
| 21 | ADD | `FR-NEW-7` | `FR-065` | applied |
| 22 | ADD | `FR-NEW-8` | `FR-066` | applied |
| 23 | MODIFY | `NFR-002` | `NFR-002` | applied |
| 24 | MODIFY | `DD-013` | `DD-013` | applied |
| 25 | ADD | `DD-NEW-1` | `DD-015` | applied |
| 26 | ADD | `DD-NEW-2` | `DD-016` | applied |
| 27 | ADD | `DD-NEW-3` | `DD-017` | applied |
| 28 | MODIFY | `DD-003` | `DD-003` | applied |
| 29 | MODIFY | `R-006` | `R-006` | applied |
| 30 | ADD | `R-NEW-1` | `R-017` | applied |
| 31 | ADD | `R-NEW-2` | `R-018` | applied |
| 32 | ADD | `R-NEW-3` | `R-019` | applied |
| 33 | ADD | Section "Scope excluded" | - | applied |
| 34 | ADD | Section "Success criteria" | - | applied |

- No PID item outside the table was edited. `baseline` stays `target`: the PRD
  breakdown is not `DONE` yet.
- Code Reviewer (`A8`), independent subagent: 3 findings. Two fixed (story
  commits on temporary branches; temporary-base fallback losing untracked
  files, failing `git apply --index`, and leaving `pc/<work-id>/base`), with an
  end-to-end git test (`GitPolicyEndToEndTest`). The third is a process-order
  deviation of this bootstrap run, recorded here: the PID changes were written
  to the working tree before the `A8`/`A6` gates. Nothing was committed before
  the gates passed, and the closure check and `status` were run again after
  them.
- QA Engineer (`A6`): `check_layout.py` OK (2539 checks), `build_adapters.py
  --check` OK, 116 unit tests OK; AC-RED-001..011 covered by
  `tests/handoffs/test_redirection.py` and the layout checks.
- Review & Acceptance (`W7.1`): acceptance delegated by the stakeholder through
  the implementation plan approved on 2026-11-20 (implement every pending PRD
  sequentially, validating between PRDs, one commit per closed PRD);
  `acceptance_basis=delegated`.
- `W7.2` closure check rerun after the gates: `fresh` at `bd59d4b`; `status`
  30 `applied`, 4 section-level operations confirmed by `A2`.
- `QA -> DONE`. Committed together with the implementation, because this
  repository is the Product Coach source itself.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-audit-redirection-01`
