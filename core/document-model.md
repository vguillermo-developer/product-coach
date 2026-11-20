---
id: core-document-model
kind: core
title: Document model (PID, PRD, increment PRD)
canonical_for: [document-model, naming, states, transitions, immutability, coherence-checks, context-discovery, increment-prd, pid-changes]
---

# Document model

## Canonical model
- `PID`: canonical current specification of a product area (`what`, not `how`). One `PID.md` per area.
- `PRD`: the single historical change document type. Every change ends documented in a PRD and/or the PID.
- `Increment PRD`: a PRD type (`kind: increment`) for a bounded change delivered through `W8` (Increment). It is written before implementation, pinned to a PID commit through `pid_ref`, and contains the `PID changes` it introduces; they are applied to the PID at closure (`W8.6`). See [Increment PRD](#increment-prd).
- There is no Change Contract and no `lite`/`full` flow (removed in v4).

## PID role
- The PID is the canonical current specification of desired behavior for the area.
- The PID contains no implementation plan, tasks, or low-level technical solution details.
- The PID may include minimal coverage metadata (`pending` / `partial` / `covered`) when useful.
- UI/UX diagnosis outputs (`ui-problem-framed`) may feed the PID when they still describe product friction, an unmet need, or a user-facing problem rather than a solution.

## PRD role
- A PRD captures a concrete product change as a historical delta.
- Every PRD declares `pid_baseline_from`, `pid_baseline_to`, and `coverage_delta`; increment PRDs declare `pid_ref` instead.
- If a PRD changes PID requirements, it includes the explicit requirement transition (`before -> after`) and records the PID sync intent for closure.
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
- PID: `DRAFT -> TO REFINE -> READY`.
- PRD: `DRAFT -> TO REFINE -> READY -> QA -> DONE`.
- Increment PRD: `DRAFT -> READY -> QA -> DONE` ([transitions](#increment-prd-states-and-transitions)).
- No persistent `IN_PROGRESS` state; active progress is runtime state only.

## PRD transitions
| Transition | Trigger |
|---|---|
| `DRAFT -> TO REFINE` | Draft complete enough for refinement (`W2`) |
| `DRAFT/TO REFINE -> READY` | Readiness committee approval (`W3`) |
| `READY -> TO REFINE` | `W4` rejects the PRD as not implementable, or substantial pre-implementation scope rework |
| `READY -> QA` | All stories implemented and approved by code review (`W5`) |
| `QA -> READY` | Validation (`W6`) requests in-scope fixes |
| `QA -> DONE` | Validation passed and explicit stakeholder acceptance (`W7`) |

## Increment PRD
- File `PRD-<area>-increment-<NN>.md`; title `PRD Increment - ...`; metadata `kind: increment`.
- `pid_ref`: `<PID path>@<hash of the last commit that touched the PID file>`; the PID at `pid_ref` is read with `git show <hash>:<path>`. A PID version, when declared, is informative only; there is no canonical PID versioning (git is the version source). If the PID has uncommitted changes when the increment is created, `A2` warns and `A1` asks the stakeholder to commit before `pid_ref` is recorded. Several increments may pin the same PID commit.
- `pid_ref_history`: previous refs, one entry per `rebased` freshness check.
- `corrects: <work_id>` (optional): the increment corrects the result of a closed PRD or increment.
- Required sections: summary, scope included/excluded, acceptance criteria, `PID changes`, simplified readiness record, freshness check record, closure record.
- `PID changes`: a table `| Op | Target | Before | After |` with `ADD` | `MODIFY` | `REMOVE` on `UC/FR/NFR/DD/R/P/Q` IDs or on PID sections.
  - `MODIFY`/`REMOVE` of an item with an ID: `before` quotes the PID text at `pid_ref` literally, between `"..."` (a `|` inside a cell is written `\|`).
  - Section-level operations (no ID): `before` may summarize the section.
  - New IDs are provisional (`FR-NEW-1`) and get final IDs when applied at closure.
- An increment never amends another PRD; an open PRD that already covers the change is modified directly (Refine/Fix).
- Freshness checks (`skills/check-pid-freshness`, `tools/pid_freshness.py`) run before implementation (`W8.3`) and at closure (`W8.6`): `fresh`, `rebased`, or `conflict`.
- Closure (`W8.6`) is atomic and idempotent: every operation is recorded as `pending` / `applied` with its final ID; the closure commit contains only the PID and the increment PRD.
- Increments close with `acceptance_basis=delegated`: the stakeholder OK in `W8.2` authorizes implementation and closure when the `A8` and `A6` gates pass. A later rejection opens a new increment (or PRD) with `corrects`.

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

## PID update policy
- The PID is the current specification; PRDs are change history.
- If a PRD changes PID requirements, sync the PID at closure (`W7`, by `A2`) after validated implementation.
- Increment PRDs never edit the PID before closure: `A2` applies their `PID changes` at `W8.6`, after the closure freshness check, and commits the PID together with the increment PRD.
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
- Metadata: `id`, `slug`, `sequence`, `state`, `owner`, `date`, `pid_baseline_from`, `pid_baseline_to`, `coverage_delta`, `depends_on` when relevant; for increment PRDs `kind: increment`, `pid_ref`, `pid_ref_history`, and optional `corrects`; `implementation_preauthorization: granted (<date>, <evidence ref>)` only when the stakeholder granted it (satisfies the `W4.6` go-ahead, `WF-008`).
- Summary and objective of the change.
- Scope included / excluded.
- Use cases and impacted scenarios.
- Requirements and acceptance criteria for this change.
- References to PID requirements and related PRDs.
- Dependencies and risks.
- Code changes section when useful for implementation localization.
- PID requirement changes section when PID requirements are clarified or modified (for increment PRDs, the `PID changes` table).
- Readiness committee record (`vote_record`, `weighted_result`, `unanimity_result`).
- QA/closure notes for transitions through `QA` and `DONE`.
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
