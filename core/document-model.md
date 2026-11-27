---
id: core-document-model
kind: core
title: Document model (PID, PRD, increment PRD)
canonical_for: [document-model, naming, states, transitions, immutability, coherence-checks, context-discovery, increment-prd, pid-changes, pid-baseline, corrections, closure-commit]
---

# Document model

## Canonical model
- `PID`: canonical current specification of a product area (`what`, not `how`). One `PID.md` per area.
- `PRD`: the single change document type. A PRD carries the pending changes to the PID (`PID changes`), pinned to a PID commit through `pid_ref`; they are applied to the PID when the PRD closes. Every change ends documented in a PRD and/or the PID.
- `Increment PRD`: a PRD type (`kind: increment`) for a bounded change delivered through `W8` (Increment). It is written before implementation, pinned to a PID commit through `pid_ref`, and contains the `PID changes` it introduces; they are applied to the PID at closure (`W8.6`). See [Increment PRD](#increment-prd).
- There is no Change Contract and no `lite`/`full` flow (removed in v4).

## PID role
- The PID is the accepted current specification of the area (`P-04`): it describes accepted behavior; proposed behavior lives in PRDs until they close.
- Baseline metadata: `baseline: target | accepted` (see [PID baseline](#pid-baseline)).
- The PID contains no implementation plan, tasks, or low-level technical solution details.
- The PID may include minimal coverage metadata (`pending` / `partial` / `covered`) when useful.
- UI/UX diagnosis outputs (`ui-problem-framed`) may feed the PID when they still describe product friction, an unmet need, or a user-facing problem rather than a solution.

## PRD role
- A PRD captures a concrete product change as a delta: pending until it closes, historical afterwards.
- Every new PRD declares `pid_ref`, a `PID changes` section, and `coverage_delta` (see [PID changes and `pid_ref`](#pid-changes-and-pid_ref)). `pid_baseline_from` / `pid_baseline_to` remain only in older PRDs.
- A PRD that implements a target baseline without changing it records `PID changes: none` and its `coverage_delta`.
- When a change includes a `visual_slice`, the PRD keeps explicit visual evidence and acceptance traceability.
- PRDs are live documents until `DONE`.

## Naming
- PID file: `PID.md` per product area.
- PRD folder: `PRDs/` (single folder for all PRDs of the area).
- PRD file: `PRD-<slug>-<NN>.md` (kebab-case slug plus two-digit sequence). `-01/-02/...` groups related PRDs under the same slug.
- Increment PRD file: `PRD-<area>-increment-<NN>.md`.
- The state is metadata, never part of the file name.
- Requirement ID prefixes: `FR-` (functional), `NFR-` (non-functional), `DD-` (design decision), `UC-` (use case), `R-` (risk), `Q-` (question).

## States
- PID: `DRAFT -> TO REFINE -> READY`, plus the baseline metadata `baseline: target | accepted`.
- PRD: `DRAFT -> TO REFINE -> READY -> QA -> DONE`.
- Increment PRD: `DRAFT -> READY -> QA -> DONE` ([transitions](#increment-prd-states-and-transitions)).
- No persistent `IN_PROGRESS` state; active progress is runtime state only.

## PRD transitions
| Transition | Trigger |
|---|---|
| `DRAFT -> TO REFINE` | Draft complete enough for refinement (`W2`) |
| `DRAFT/TO REFINE -> READY` | Readiness committee approval (`W3`) |
| `READY -> TO REFINE` | `W4` rejects the PRD as not implementable, a freshness conflict before the go-ahead (Freshness and go-ahead (`W4.6`)), or substantial pre-implementation scope rework |
| `READY -> QA` | All stories implemented and approved by code review (`W5`) |
| `QA -> READY` | Validation (`W6`) requests in-scope fixes, or an exact authorized bounded blocking standard amendment returns to affected implementation/validation (`core/delivery.md`) |
| `QA -> TO REFINE` | Freshness conflict at closure (Freshness and PID changes (`W7.2`)); the implemented code is kept |
| `QA -> DONE` | Validation passed, explicit stakeholder acceptance, closure freshness check passed, and PID changes applied (`W7`) |

## PID baseline
- `baseline: target`: a new product may set its PID `READY` as the target vision before anything is built. Its initial PRD breakdown (`target_scope`) implements it without PID changes (`PID changes: none`).
- `baseline: accepted`: the PID describes accepted behavior. When every PRD of the initial breakdown is `DONE`, the Product Owner (`A2`) sets `baseline: accepted` during the last closure.
- Later PRDs always carry PID changes, applied at closure, whatever the baseline value.

## PID changes and `pid_ref`
Applies to every new PRD, standard and increment.
- `pid_ref`: `<PID path>@<hash of the last commit that touched the PID file>`; the PID at `pid_ref` is read with `git show <hash>:<path>`. A PID version, when declared, is informative only; there is no canonical PID versioning (git is the version source). If the PID has uncommitted changes when the PRD is created, `A2` warns and `A1` asks the stakeholder to commit before `pid_ref` is recorded. Several PRDs may pin the same PID commit.
- `pid_ref_history`: previous refs, one entry per `rebased` freshness check.
- `PID changes`: a table `| Op | Target | Before | After |` with `ADD` | `MODIFY` | `REMOVE` on `UC/FR/NFR/DD/R/P/Q` IDs or on PID sections, or `none` when the PRD implements a target baseline without changing it.
  - `MODIFY`/`REMOVE` of an item with an ID: `before` quotes the PID text at `pid_ref` literally, between `"..."` (a `|` inside a cell is written `\|`).
  - Section-level operations (no ID): `before` may summarize the section.
  - New IDs are provisional (`FR-NEW-1`) and get final IDs when applied at closure.
- Freshness checks (`skills/check-pid-freshness`, `tools/pid_freshness.py`): `fresh`, `rebased` (`pid_ref` updated, previous ref appended to `pid_ref_history`), or `conflict`.
  - Standard path: before the go-ahead for `W5` (Freshness and go-ahead (`W4.6`)) and at closure after stakeholder acceptance (Freshness and PID changes (`W7.2`)).
  - Increment path: Freshness check (`W8.3`) and Closure (`W8.6`).
- Conflict handling, standard path:
  - before implementation (`W4.6`): PRD `READY -> TO REFINE`, back to `W2` with `rejection_feedback`; nothing is implemented;
  - at closure (`W7.2`): the implemented code is kept; PRD `QA -> TO REFINE`; `W2` revises the PID changes; `W3` votes only on the changed parts; `W5` and `W6` rerun only on what changes. The PID is not changed and the PRD is not `DONE` until the conflict is resolved.
- Closure is atomic and idempotent: every operation is recorded as `pending` / `applied` with its final ID (closure record); the PID commit is re-checked before the closure commit; an applied operation is never applied twice (`python3 tools/pid_freshness.py status <prd>`).

## Corrections of closed work
- A PRD or increment that corrects the result of closed work records `corrects: <work_id>` and `correction_class`:
  - `avoidable`: the delivered result missed agreed criteria, or misread the request;
  - `new_information`: the stakeholder changed or added requirements based on information not available before.
- Product Coach (`A1`) proposes the class and the stakeholder confirms it; the confirmed class is recorded in the PRD metadata.
- Clarification questions during discovery are never counted as corrections.

## Git policy
- Closure commit: when PID changes are applied (Review & Acceptance (`W7`) or Closure (`W8.6`)), the Product Owner (`A2`) commits only the PID and the closed PRD, in one commit.
- Any other commit only with explicit stakeholder authorization, recorded as `stakeholder_decision: commit_authorization` (which files or stories, and when).
- Implemented code stays uncommitted in the main working tree for the stakeholder to review. At closure, Product Coach (`A1`) states which code changes are still uncommitted and offers to commit them; with the authorization, the Tech Lead (`A4`) commits exactly the authorized changes (`write_scope=integration`).
- Parallel stories use temporary worktrees and branches (`core/operational-artifacts.md`, Story worktrees); each implementer commits its finished story on its own temporary branch `pc/<work-id>/<story-id>`. Those commits are operational, local, never pushed, and never reach the stakeholder's branches; the branches are removed after integration.

## Increment PRD
- File `PRD-<area>-increment-<NN>.md`; title `PRD Increment - ...`; metadata `kind: increment`.
- `pid_ref`, `pid_ref_history`, `PID changes`, freshness checks, and closure follow [PID changes and `pid_ref`](#pid-changes-and-pid_ref).
- `corrects: <work_id>` and `correction_class` (optional): the increment corrects the result of a closed PRD or increment ([Corrections of closed work](#corrections-of-closed-work)).
- Required sections: summary, scope included/excluded, acceptance criteria, `PID changes`, simplified readiness record, freshness check record, implementation record, closure record.
- An increment never amends another PRD; an open PRD that already covers the change is modified directly (Refine/Fix).
- Freshness checks run before implementation (`W8.3`) and at closure (`W8.6`).
- Closure (`W8.6`) is atomic and idempotent; the closure commit contains only the PID and the increment PRD.
- Increments close with `acceptance_basis=delegated`: the stakeholder OK in `W8.2` authorizes implementation and closure when the `A8` and `A6` gates pass. A later rejection opens a new increment (or PRD) with `corrects` and `correction_class`.

### Increment PRD states and transitions
States: `DRAFT -> READY -> QA -> DONE` (no `TO REFINE`). An increment PRD is never created directly in `DONE`.

| Transition | Trigger |
|---|---|
| `DRAFT -> READY` | `A2` and `A4` approval and stakeholder OK (`W8.2`) |
| `READY -> DRAFT` | Freshness conflict before implementation (`W8.3`), or a scope change before implementation |
| `READY -> QA` | All stories implemented and approved by code review (`W8.4`) |
| `QA -> READY` | Validation (`W8.5`) requests in-scope fixes |
| `QA -> DRAFT` | Freshness conflict at closure (`W8.6`, code kept), or a scope change after implementation started |
| `QA -> DONE` | Closure freshness check passed and PID changes applied (`W8.6`) |

## Operations by state
- **Refine** applies to PRDs not implemented yet (`DRAFT`, `TO REFINE`, `READY`).
- **Fix** applies to PRDs in `QA` and stays within the same scope; it preserves the historical PRD intent.
- `DONE` PRDs are immutable except for editorial errata; future changes require a new PRD or increment. Nothing is ever appended to a `DONE` PRD.
- If QA reveals new scope or changed intent, stop and propose a new PRD.
- Exception for an open standard PRD: `core/delivery.md` permits a bounded
  blocking delta validated by A2/A4 and explicitly authorized by the stakeholder,
  reusing W4.4..W4.6 for changed parts only. In W5 it may retain READY; from QA
  use QA -> READY, renew affected approvals and revalidate before QA. Keep the
  original story blocked on distinct assigned unblocking work. Substantial
  changes use ordinary refinement/new work. W8 and DONE rules are unchanged.

## PID update policy
- The PID is the accepted current specification; PRDs carry the pending changes and are the change history.
- A `READY` PID is edited only when a PRD's `PID changes` are applied at closure: Freshness and PID changes (`W7.2`) for standard PRDs, Closure (`W8.6`) for increments, by `A2`, after the closure freshness check, and committed together with the closed PRD.
- A PID in `DRAFT` or `TO REFINE` is edited directly during its own definition (PID definition (`W2.2`)). Definition & Refinement (`W2`) never edits a `READY` PID: PID changes go into the PRD (`W2.3`, `W2.5`).
- Never use one PRD to silently rewrite another PRD's historical scope.

## PID content minimum
- Executive summary and product objective.
- Scope included / excluded.
- Context and problem statement.
- Use cases grouped by actor and objective (`UC-xxx`).
- Functional requirements (`FR-xxx`).
- Non-functional requirements and business rules (`NFR-xxx`).
- Product/design decisions (`DD-xxx`) when relevant.

## PRD content minimum
- Metadata: `id`, `slug`, `sequence`, `state`, `owner`, `date`, `pid_ref`, `pid_ref_history`, `coverage_delta`, `depends_on` when relevant, and `corrects` + `correction_class` when the PRD corrects closed work; for increment PRDs also `kind: increment`. Older PRDs keep `pid_baseline_from` / `pid_baseline_to`; `implementation_preauthorization: granted (<date>, <evidence ref>)` only when the stakeholder granted it (satisfies the `W4.6` go-ahead, `WF-008`).
- Summary and objective of the change.
- Scope included / excluded.
- Use cases and impacted scenarios.
- Requirements and acceptance criteria for this change.
- References to PID requirements and related PRDs.
- Dependencies and risks.
- Code changes section when useful for implementation localization.
- `PID changes` section (table, or `none`), and the freshness check record.
- Readiness committee record (`vote_record`, `weighted_result`, `unanimity_result`).
- `Implementation record` at closure: stories summary, technical decisions and their rationale (from the `A4` completion report), lasting constraints proposed for the project standards and their approval status, and the tests and validation report reference.
- Preserve pending/debt decisions and grouped increment proposals durably in the
  implementation record or referenced decision records before cleanup. The
  completion summary is a derived view, not automatic increment authorization.
- QA/closure notes for transitions through `QA` and `DONE`, and the closure record (each PID operation with its status and final ID).
- Dependency evaluation block when a dependency decision applies (`skills/evaluate-dependency`).
- For a `visual_slice`: `ui_review_pack_ref`, visual acceptance criteria, visual implementation notes, and `post_implementation_review_required=true`.

## Coherence checks (required in every skill that reads or writes PID/PRD)
- Internal coherence inside each PID/PRD.
- External coherence across PID <-> PRD <-> implemented behavior.
- Compatibility with states, transitions, business rules, reports, permissions, and integrations.
- Compatibility/security/origin evidence for dependency decisions when dependency evaluation applies.
- Completeness of use cases, acceptance criteria, edge cases, and dependencies.
- If coherence or compatibility breaks, stop and ask (through `A1`) before changes.

## Context discovery heuristics (agnostic to file names)
- Candidate folders: `docs/`, `product/`, `spec/`, `requirements/`, `context/`, `decisions/`, `adr/`.
- Content hints: `pid`, `prd`, `fr-`, `nfr-`, `dd-`, `use case`, `business rule`, PRD states. Legacy hints: `rf-`, `rn-`, `change contract`.
- Also scan behavior notes and changelogs for constraints and rationale.
- If multiple conflicting sources exist, stop and ask which ones are canonical.
