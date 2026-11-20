# PRD - Product Coach v4 Audit Redirection (01)

## Metadata
- id: `PRD-product-coach-v4-audit-redirection-01`
- slug: `product-coach-v4-audit-redirection`
- sequence: `01`
- state: `DRAFT`
- owner: `product-coach`
- date: `2026-11-20`
- pid_ref: `docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7`
- pid_ref_history: []
- coverage_delta: `partial` (`P-04`, `P-05`, `NFR-002`, `FR-013`, `FR-022`,
  `DD-013`, Workflows, Documents and states, Technical stories, Interaction
  modes, Model assignment, Scope excluded, Success criteria)
- depends_on: `PRD-product-coach-increment-01` (increment PRD format, `pid_ref`,
  `skills/check-pid-freshness`)
- source: `docs/product/product-coach-v4-audit.md` (audit of v2, v3, and v4,
  2026-11-19)
- visual_slice: `false`
- implementation pre-authorization: not granted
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
| `PRD-product-coach-increment-01` | Validation completed: `Q-1` and `Q-2` resolved; functional criteria validated by the QA Engineer (`A6`); delegated closure; conflict at closure; eligibility; literal `before` | `DRAFT`, stakeholder OK pending |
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

## Readiness committee (W3)
- Not started. Next step: feasibility notes from the Tech Lead (`A4`) in
  Definition & Refinement (`W2.4`), then the Readiness (`W3`) vote.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-audit-redirection-01`
