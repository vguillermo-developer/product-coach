# PRD Increment - Increment workflow (product-coach increment 01)

## Metadata
- id: `PRD-product-coach-increment-01`
- kind: `increment`
- state: `DONE` (`READY -> QA -> DONE` on `2026-11-20`; `acceptance_basis=delegated`)
- implementation pre-authorization: granted (`2026-11-20`, stakeholder OK in Simplified readiness (`W8.2`): "Ok a todo")
- owner: `product-coach`
- date: `2026-11-19` (revised `2026-11-20` with the stakeholder answers)
- pid_ref: `docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7`
- pid_ref_history: [] (one entry per rebase after a freshness check)
- related: `PRD-product-coach-v4-audit-redirection-01` depends on this PRD. It
  reuses `pid_ref` and the freshness check for the standard path, and defines the
  `Name (code)` naming convention used here.

## Summary
Replace the Small Change workflow (`W8`), which documents after delivery, with
the **Increment workflow** (`W8`). An increment PRD is a separate PRD type: it
pins the PID through a git commit, defines a bounded change, and contains the PID
changes it introduces. The PID is not edited beforehand; the PRD's PID changes
are applied when the increment closes.

## Change goal
- A fast, low-overhead path for small functional increments and adjustments.
- One self-contained document per increment: scope, acceptance criteria, and
  PID changes, written before implementation.
- Old increments can be implemented later without silent conflicts with a PID
  that has changed since.

## Scope included
### Naming
- Workflow `W8` is renamed **Increment** (file `workflows/W8-increment.md`).
- Steps: Definition (`W8.1`), Simplified readiness (`W8.2`), Freshness check
  (`W8.3`), Implementation (`W8.4`), Validation (`W8.5`), Closure (`W8.6`).

### Increment PRD (new document type)
- File name: `PRD-<area>-increment-<NN>.md`; the type also appears in the title
  (`PRD Increment - ...`) and in metadata (`kind: increment`).
- `pid_ref`: `<PID path>@<hash of the last commit that touched the PID file>`.
  The PID is read with `git show <hash>:<path>`. If the PID declares a version,
  it is recorded for information only. No canonical PID versioning is
  introduced; git is the version source.
- If the PID has uncommitted changes when the increment is created, the Product
  Owner (`A2`) warns, and the Product Coach (`A1`) asks the stakeholder to commit
  before `pid_ref` is recorded.
- Several increments may pin the same PID commit.
- Optional `corrects: <work_id>` when the increment corrects the result of a
  closed PRD or increment (see [Closure](#closure-without-a-final-acceptance-step)).
- Required sections: summary, scope included/excluded, acceptance criteria,
  `PID changes`, simplified readiness record, freshness check record, closure
  record.
- `PID changes`: a list of operations `ADD | MODIFY | REMOVE` on
  `UC/FR/NFR/DD/R/P/Q` IDs or on PID sections, each with `before` and `after`.
  - `MODIFY` and `REMOVE` of an item with an ID: `before` quotes the PID text at
    `pid_ref` literally.
  - Section-level operations (no ID): `before` may summarize the section.
  - New IDs are provisional (`FR-NEW-1`) and get final IDs when applied at
    closure.
- An increment never amends another PRD. If an open PRD already covers the
  change, that PRD is modified directly (Refine/Fix); the Product Coach (`A1`)
  advises this.

### States
- `DRAFT -> READY -> QA -> DONE` (no `TO REFINE`). An increment PRD is never
  created directly in `DONE`.
- `READY -> DRAFT`: freshness conflict before implementation, or a scope change
  before implementation.
- `QA -> READY`: validation requests in-scope fixes.
- `QA -> DRAFT`: freshness conflict at closure, or a scope change after
  implementation started.

### Path selection and eligibility
- Blocking: the change overlaps code owned by a PRD currently in Technical
  Design & Planning (`W4`), Implementation (`W5`), or Validation (`W6`), or by
  another increment in Implementation (`W8.4`) or Validation (`W8.5`). The change
  waits, or it is added to that PRD (Refine/Fix).
- Recommendation triggers: estimated stories above `MAX_SMALL_CHANGE_STORIES`
  (Increment size, advisory), a need for parallel execution, or a change to a
  shared contract (public API, data model, permissions, external integrations).
  The Product Coach (`A1`) recommends the standard path. It never forces it. The
  stakeholder decides, and the decision is recorded (`stakeholder_path_decision`).
- There is no mandatory promotion to Definition & Refinement (`W2`).
- Third-party code dependencies are allowed. A new or updated dependency runs
  dependency evaluation (`skills/evaluate-dependency`, Tech Lead (`A4`) with
  Proposer Engineer and QA-Security Engineer) during Simplified readiness
  (`W8.2`), before the stakeholder OK.
- Choosing the Increment path never disables an invariant of
  `core/invariants.md` (input normalization, visual slice review, E2E opt-in,
  implementation confirmation, dependency evaluation).

### Workflow `W8` Increment
| Step | Actor | Output |
|---|---|---|
| Definition (`W8.1`) | Product Coach (`A1`) with the stakeholder; Product Owner (`A2`) writes (`write-prd`, `agent(docs)`); Tech Lead (`A4`) estimates size and checks eligibility (`plan`); UX (`A3`) pre-implementation review for visual slices (`plan`) | Increment PRD `DRAFT` with `pid_ref`, scope, acceptance criteria (visual criteria included), PID changes, and path decision |
| Simplified readiness (`W8.2`) | Product Owner (`A2`) and Tech Lead (`A4`) approve (no weighted vote); dependency evaluation when needed; Product Coach (`A1`) gets the stakeholder OK | PRD `READY`; the stakeholder OK is the implementation go-ahead and the closure authorization |
| Freshness check (`W8.3`) | Product Owner (`A2`), `skills/check-pid-freshness` | `fresh` / `rebased` / `conflict` |
| Implementation (`W8.4`) | Tech Lead (`A4`) writes stories; Software Engineer (`A5`) / Frontend Engineer (`A7`) implement; Code Reviewer (`A8`) reviews | Review-approved change; PRD `QA` |
| Validation (`W8.5`) | QA Engineer (`A6`) validates every acceptance criterion, functional ones included; UX (`A3`) post-implementation review for visual slices | One validation report |
| Closure (`W8.6`) | Product Owner (`A2`) repeats the freshness check, applies the PID changes (`maintain-pid`), sets the PRD `DONE`, and commits the PID and the PRD; Product Coach (`A1`) informs the stakeholder and purges `tmp` | PID updated and committed; PRD `DONE` |

- Approval gates: Code Reviewer (`A8`) code review and QA Engineer (`A6`)
  validation. There is no functional validation by the Product Owner (`A2`) and
  no stakeholder acceptance step.
- Visual slices: UX (`A3`) reviews before implementation (in Definition) and
  after implementation (in Validation). The post-implementation verdict is part
  of the QA Engineer (`A6`) validation report, and a blocking UX finding fails
  validation. UX review is not a separate approval gate.
- Closure commit: only the PID and the increment PRD. Code stays in the working
  tree for the stakeholder to review and commit. The Product Coach (`A1`) says
  so at closure.
- Handoff contract, rejection feedback, and anti-loop limits apply as in the
  standard workflows.

### Freshness check (`skills/check-pid-freshness`)
Runs before implementation (`W8.3`) and at closure (`W8.6`). The skill is shared
with the standard path (`PRD-product-coach-v4-audit-redirection-01`).
- Mechanical check: for each `MODIFY`/`REMOVE` with an ID, the `before` text is
  still present literally in the current PID; for each `ADD`, the target does
  not exist yet.
- Semantic check: the Product Owner (`A2`) confirms that no `after` contradicts
  PID changes made after `pid_ref`. The rationale is recorded.
- Results:
  - No PID commit since `pid_ref` -> `fresh`.
  - PID changed, and every operation still passes both checks -> `rebased`:
    update `pid_ref`, and record the previous ref in `pid_ref_history`.
  - Any operation fails a check -> `conflict`.
- Each run is written to the freshness check record (date, `pid_ref`, current
  PID commit, result, failing operations).

### Conflict handling
- Before implementation (`W8.3`): the PRD goes `READY -> DRAFT` and returns to
  Definition (`W8.1`). Nothing is implemented.
- At closure (`W8.6`), after implementation:
  - the implemented code is kept in the working tree;
  - the PRD goes `QA -> DRAFT` and returns to Definition (`W8.1`) to revise the
    PID changes with the stakeholder, followed by Simplified readiness (`W8.2`)
    with a new stakeholder OK;
  - when the revision changes behavior or acceptance criteria, only the delta
    is implemented, and Code Reviewer (`A8`) and QA Engineer (`A6`) rerun only on
    the changed code and criteria;
  - the PID is not touched and the PRD is not `DONE` until the conflict is
    resolved.

### Atomic and resumable closure
- The Product Owner (`A2`) records the PID commit used by the closure freshness
  check. Before the closure commit, if the last PID commit changed, the check
  runs again.
- The closure record lists every PID operation with its status (`pending` /
  `applied`). On resume after an interruption, an operation whose `after` is
  already in the PID is marked `applied` and is not applied twice.

### Closure without a final acceptance step
- The stakeholder OK in Simplified readiness (`W8.2`) authorizes implementation
  and closure, provided the Code Reviewer (`A8`) and QA Engineer (`A6`) gates pass.
- `DONE` stays immutable. If the stakeholder later rejects the result, a new
  increment (or PRD) is opened with `corrects: PRD-...`.
- Increments close with `acceptance_basis=delegated`; telemetry never mixes them
  with explicit stakeholder acceptance from Review & Acceptance (`W7`) without
  this label.

### Scope changes during an increment
- Any scope change returns to Definition (`W8.1`): the PRD is revised, and
  Simplified readiness (`W8.2`) runs again with a new stakeholder OK.
- `MAX_SCOPE_EXPANSIONS` (Scope expansions) applies: the third non-critical
  expansion goes to a new PRD or increment, chosen by the stakeholder.

### Replaced artifacts
- `change_brief` is replaced by the increment PRD.
- `prd_amendment` and documentation after delivery are removed.

## Scope excluded
- Canonical PID versioning.
- Increments that amend other PRDs.
- Changes to Intake & Discovery (`W1`) .. Review & Acceptance (`W7`); the
  standard path is aligned by `PRD-product-coach-v4-audit-redirection-01`.

## Acceptance criteria
- AC-1: An increment PRD can be created without editing the PID first, and it records `pid_ref` with a commit hash.
- AC-2: The PID at `pid_ref` can be retrieved with git.
- AC-3: Implementation does not start until the freshness check (`W8.3`) passes with `fresh` or `rebased`.
- AC-4: A conflict before implementation returns the PRD to Definition (`W8.1`, `READY -> DRAFT`); nothing is implemented or applied to the PID.
- AC-5: At closure, the PID changes are applied after a second freshness check, committed together with the PRD, and the PRD moves to `DONE`.
- AC-6: The Product Coach (`A1`) never forces a path; recommendations and stakeholder decisions are recorded.
- AC-7: The approval gates are Code Reviewer (`A8`) review and QA Engineer (`A6`) validation only.
- AC-8: Validation rules no longer require `change_brief`, `prd_amendment`, or creation directly in `DONE` for `W8`.
- AC-9: A conflict at closure keeps the code, returns the PRD to Definition (`QA -> DRAFT`), and leaves the PID unchanged and the PRD not `DONE`.
- AC-10: Resuming an interrupted closure never applies a PID operation twice.
- AC-11: The QA Engineer (`A6`) report covers every acceptance criterion of the increment PRD, functional ones included.
- AC-12: For a visual slice, UX (`A3`) reviews before and after implementation, and a blocking post-implementation finding fails validation.
- AC-13: A new or updated third-party dependency is evaluated before the stakeholder OK.
- AC-14: An overlap with code owned by a PRD in `W4`..`W6` (or an increment in `W8.4`..`W8.5`) blocks the Increment path.
- AC-15: The mechanical freshness check fails when a quoted `before` no longer matches the PID literally.

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Section "Small change workflow (W8)" | Section summary: delivery first, documentation after; mandatory eligibility; promotion to the standard path; documentation target rules (`W8.5`) | Replaced by the section "Increment workflow (W8)", with the content of this PRD: Naming, Increment PRD, States, Path selection and eligibility, Workflow, Freshness check, Conflict handling, Atomic and resumable closure, Closure without a final acceptance step, Scope changes |
| MODIFY | Section "Operating model", `W8` line | "Small changes (W8): Stakeholder <-> A1 -> A4 -> A5/A7 -> A8 -> A6 + A2 -> A1 -> A2 documents" | "Increments (W8): Stakeholder <-> A1 + A2 (increment PRD) -> A2 + A4 readiness -> A2 freshness -> A4 -> A5/A7 -> A8 -> A6 -> A2 applies PID changes -> A1 informs" |
| MODIFY | Section "Removed from v3", Change Contract bullet | "Change Contract and its states. A Change Contract was documentation written before implementation. The v4 small-change workflow (`W8`) is different: it writes the documentation after delivery, into a PRD and/or the PID." | "Change Contract and its states. Increments (`W8`) use an increment PRD instead: a PRD type pinned to a PID commit, with its own simplified states." |
| MODIFY | Section "Interaction modes" (mode table and switching rules) | Section summary: step references `W8.1`, `W8.2`, `W8.4`, `W8.5` of the Small Change workflow | Step references follow the Increment numbering: `A1` in `W8.1`/`W8.2`; `A4` stories in `W8.4`; `A2` docs in `W8.1` and `W8.6`; `A5`/`A7` in `W8.4`; the stakeholder go-ahead before `W5`/`W8.4` |
| MODIFY | `UC-011` | "`UC-011` Stakeholder requests a small change in conversation; it is delivered through `W8` and documented afterwards in a PRD and/or the PID." | "`UC-011` Stakeholder requests an increment; `A2` writes an increment PRD pinned to the PID commit; it is implemented, and its PID changes are applied at closure." |
| MODIFY | `FR-023` | "`FR-023` Every change ends documented in a PRD and/or the PID. Standard changes are documented before delivery (`W2`); small changes are documented after delivery (`W8.5`). There is no `lite`/Change Contract path." | "`FR-023` Every change is documented in a PRD before implementation: a standard PRD from `W2`, or an increment PRD from `W8.1`. There is no `lite`/Change Contract path." |
| MODIFY | `FR-032` | "`FR-032` `W8` lets the stakeholder request small changes in conversation with `A1`, without prior PRD/PID definition, when all eligibility criteria are met and the stakeholder confirms the path." | "`FR-032` `W8` lets the stakeholder request an increment in conversation with `A1`. The increment is defined in an increment PRD, without prior PID edits." |
| MODIFY | `FR-033` | "`FR-033` `W8` keeps the delivery gates: `A8` code review, `A6` technical validation, `A2` functional validation, and `A3` review for visual slices." | "`FR-033` `W8` approval gates are `A8` code review and `A6` validation of every acceptance criterion. For visual slices, `A3` reviews before and after implementation; its post-implementation verdict is part of the `A6` report, and a blocking finding fails validation." |
| MODIFY | `FR-034` | "`FR-034` `W8` promotes the change to `W2` as soon as a mandatory eligibility criterion is no longer met. When the advisory size limit (`MAX_SMALL_CHANGE_STORIES=3`) is exceeded, `A1` recommends the standard path, and the stakeholder's decision is respected and recorded." | "`FR-034` An overlap with code owned by a PRD in `W4`..`W6` or an increment in `W8.4`..`W8.5` blocks `W8`. Size above `MAX_SMALL_CHANGE_STORIES`, parallel execution, or a shared-contract change makes `A1` recommend the standard path; `A1` never forces it, and the stakeholder's decision is recorded." |
| MODIFY | `FR-035` | "`FR-035` A small change is closed only after `A2` documents it in a non-`DONE` PRD that covers it, or in a new increment PRD, plus the PID when the specification changes." | "`FR-035` An increment closes when a second freshness check passes, `A2` applies and commits its PID changes, and the PRD is `DONE`." |
| ADD | `FR-NEW-1` | - | An increment PRD records `pid_ref` = PID path plus the hash of the last commit that touched it; there is no canonical PID versioning. |
| ADD | `FR-NEW-2` | - | A freshness check runs before implementation and at closure. A conflict returns the PRD to `W8.1`; at closure the implemented code is kept, and the PID is not changed until the conflict is resolved. |
| ADD | `FR-NEW-3` | - | An increment never amends another PRD; open PRDs are modified directly. |
| ADD | `FR-NEW-4` | - | The stakeholder OK in `W8.2` authorizes implementation and closure when the `A8` and `A6` gates pass. A later rejection opens a new increment or PRD with `corrects`. |
| ADD | `FR-NEW-5` | - | Choosing `W8` never disables an invariant; a new or updated third-party dependency is evaluated in `W8.2`. |
| ADD | `FR-NEW-6` | - | Closure applies the PID changes atomically and idempotently, and commits only the PID and the increment PRD. |
| MODIFY | `DD-011` | "`DD-011` Small changes are delivered first and documented afterwards (`W8`). The definition path is optional for them; delivery gates and documentation are not." | "`DD-011` Increments are self-contained PRDs pinned by git commit; the PID is updated at closure. The standard definition path is optional for them; the `A8` and `A6` gates and the invariants are not." |
| MODIFY | Section "Documents and states", increment bullet | "Increment PRDs from `W8` are created directly in `DONE`, because they document changes that are already delivered and accepted." | "Increment PRDs follow `DRAFT -> READY -> QA -> DONE`, with `READY -> DRAFT` and `QA -> DRAFT` on a freshness conflict or a scope change, and `QA -> READY` for in-scope fixes." |
| MODIFY | `R-007` | "`R-007` `W8` may be used to bypass definition for changes that are not small. Mitigation: eligibility confirmed by `A4`, mandatory promotion for hard criteria, a recorded `stakeholder_path_decision` when the advisory size limit is exceeded, and telemetry on `W8` promotion rate, size overrides, and escapes." | "`R-007` `W8` may be used for changes that are not small. Mitigation: `A4` size estimate, `A1` recommendation, recorded `stakeholder_path_decision`, and telemetry on recommendations ignored and escapes." |
| REMOVE | `R-008` | "`R-008` Changes delivered through `W8` may stay undocumented. Mitigation: a small change cannot close without `documentation_status=done`; telemetry tracks documentation completion." | - (documentation exists before implementation) |
| ADD | `R-NEW-1` | - | Stale increments conflict with the evolved PID. Mitigation: freshness checks before implementation and at closure. |
| ADD | `R-NEW-2` | - | Delegated closure may close a result the stakeholder would reject. Mitigation: `corrects` links and correction metrics. |
| MODIFY | Section "Observability", `W8` health bullet | "**`W8` health**: promotion rate to `W2`, escapes from `W8`, documentation completion (target 100%), and the time between acceptance and documentation;" | "**`W8` health**: recommendation rate and stakeholder overrides, freshness results (`fresh` / `rebased` / `conflict`), escapes from `W8`, and corrections of closed increments;" |
| MODIFY | Section "Success criteria", `W8` bullet | "Every small change delivered through `W8` is documented in a PRD and/or the PID (100% documentation completion in telemetry)." | "Every increment has a `pid_ref`, passes a freshness check before implementation and at closure, and has its PID changes applied when it is `DONE`." |

## Affected artifacts (for implementation)
- `workflows/W8-small-change.md` -> `workflows/W8-increment.md`; `workflows/README.md`.
- `core/document-model.md`, `core/limits.md`, `core/operational-artifacts.md`.
- `skills/write-prd`, `skills/maintain-pid`, `skills/clarify-and-brief`,
  `skills/document-change`, `skills/validate-technical` (every acceptance
  criterion in `W8`), new `skills/check-pid-freshness`.
- `core/schemas/change_brief.v1.yaml` (removed); `core/schemas/handoff.v1.yaml`
  and other schemas that reference it.
- `tools/workflow_rules.py` (`w8_path`, `documentation_targets` -> path
  recommendation and freshness rules), `tools/check_layout.py`.
- `tests/handoffs/fixtures/w8_*`, `tests/handoffs/fixtures/walkthroughs/W8-*`.
- `agents/product-owner.md`, `agents/product-coach.md`, `agents/qa-engineer.md`,
  `agents/ux.md`, `agents/tech-lead.md`.
- `MANIFEST.md`.

## Resolved questions (stakeholder, 2026-11-20)
- `Q-1` UX (`A3`) review for visual slices in `W8`: kept before and after
  implementation as `plan` steps. The post-implementation verdict is part of the
  QA Engineer (`A6`) validation; there is no separate approval gate.
- `Q-2` `W8` is renamed from "Small Change" to "Increment"
  (`workflows/W8-increment.md`).
- Functional criteria: the QA Engineer (`A6`) validates every acceptance
  criterion in `W8`.
- Closure: the stakeholder OK in `W8.2` authorizes closure; later rejections
  open a new increment with `corrects`.
- Conflict at closure: the code is kept, the PRD returns to `W8.1`, and the
  gates rerun only on what changes.
- Eligibility: dependencies allowed with evaluation; overlap with PRDs in
  `W4`..`W6` blocks; shared contracts trigger a recommendation.
- `before` is literal for `MODIFY`/`REMOVE` of items with an ID; section-level
  operations may summarize.

## Open questions
- None.

## Freshness check record
- `2026-11-20` (informative, during definition): `pid_ref`
  `18b83e94868a02698218507cdcbf780ef8afc7a7` is still the last PID commit ->
  `fresh`. The formal check (`W8.3`) runs after the stakeholder OK.
- `2026-11-20` `W8.3` (`python3 tools/pid_freshness.py check`, before any PID
  edit): `pid_ref` `18b83e94868a02698218507cdcbf780ef8afc7a7`; current PID commit
  `18b83e94868a02698218507cdcbf780ef8afc7a7`; PID working tree clean; result
  `fresh` (`semantic_check: not_required`). Mechanical check: 22 operations
  `pass` (every quoted `before` found literally; `FR-NEW-*`/`R-NEW-*` are
  provisional), 2 section-level operations (1, 4) `skipped` (summarized
  `before`); failing operations: none.
- `2026-11-20` `W8.6` (closure, before applying the PID changes): `pid_ref`
  `18b83e94868a02698218507cdcbf780ef8afc7a7`; current PID commit
  `18b83e94868a02698218507cdcbf780ef8afc7a7` (PID commit used by the closure);
  PID working tree clean; result `fresh`; failing operations: none. The last PID
  commit did not change before the PID changes were applied.

## Readiness (simplified)
- Product Owner (`A2`): approve: scope, PID changes with literal `before`, and
  acceptance criteria are complete.
- Tech Lead (`A4`): approve: affected artifacts identified; freshness check and
  idempotent closure are implementable with git and the stdlib.
- Stakeholder OK: granted on `2026-11-20` ("Ok a todo"). It is the
  implementation go-ahead and the closure authorization. PRD `DRAFT -> READY`.
- note: `A2` and `A4` emulated sequentially by a single model (bootstrap).

## Implementation record
Implemented on `2026-11-20` (`W8.4`), by a single agent emulating the roster
sequentially (bootstrap); independent review (`A8`) and validation (`A6`) are left
to the coordinator.

### Stories
- S1 Workflow: `workflows/W8-small-change.md` -> `workflows/W8-increment.md`
  (`git mv`, rewritten): structured steps `W8.1`..`W8.6`, gate, routing
  (`accept_targets: [terminal, W2]`, `reject_targets: [W8, W1]`), limits, and
  telemetry events `freshness_check`, `pid_sync`, `closure` (replacing
  `documentation`); `workflows/README.md` index and routing label
  `increment-candidate`; `W1`/`W2` entry wording only.
- S2 Freshness: new skill `skills/check-pid-freshness` (`A2`) and stdlib tool
  `tools/pid_freshness.py` (`check`: fresh / rebased / conflict, JSON output, exit
  0/1/2; `status`: applied / pending / unknown for idempotent closure).
- S3 Contracts and rules: `core/schemas/change_brief.v1.yaml` removed;
  `workflow.v1` event vocabulary, `story.v1`, `handoff.v1`, and
  `stakeholder_brief.v1` (`increment_candidate`) updated; `tools/workflow_rules.py`
  (`increment_path_recommendation`, `increment_transition_allowed`,
  `freshness_outcome`, `scope_change`, `increment_prd_id`);
  `tools/check_layout.py` (W8 Increment files, removed W8 artifacts and terms,
  `A2` roster skill `check-pid-freshness`, W8 events).
- S4 Core, agents, and skills: `core/document-model.md` (increment PRD type,
  states and transitions, PID update policy), `core/limits.md`,
  `core/operational-artifacts.md`; agents `A1`..`A8` and `agents/overlays.md`
  (`proposer_engineer`/`qa_security` in `W8.2`); skills `write-prd`,
  `maintain-pid` (`apply-increment`), `clarify-and-brief`, `document-change`
  (`close-increment`), `refine-prd`, `validate-technical`, `validate-functional`,
  `decompose-stories`, `evaluate-dependency`, `review-ui-ux`, `review-code`,
  `implement-story`; `agents/INDEX.md` regenerated.
- S5 Tests: `tests/freshness/` (temporary git repository: fresh, rebased,
  conflict on a literal `before` mismatch (`AC-15`), `ADD` of an existing ID,
  literal `before` required, status pending/applied); `tests/handoffs`:
  `w8_path.json` replaces the size and documentation fixtures, walkthroughs
  `W8-review-loop` (renumbered), `W8-conflict-before-implementation` (replaces the
  promotion walkthrough), and `W8-conflict-at-closure-keeps-code`.
- S6 Docs: `MANIFEST.md`; editorial link fixes to the renamed `W8` file in
  `docs/product/v4/migration/v3-to-v4-traceability.md` and
  `.productcoach/change-contracts/README.md`.

### Decisions
- `D-1` `W8.2` approval by `A2` + `A4` uses `skills/refine-prd` in `plan` mode (no
  weighted vote, no `vote.v1` committee); `A2` then records readiness with
  `write-prd` (as `W3.3` does).
- `D-2` `W8.4` adds an `A2` `write-prd` `agent(docs)` step for `READY -> QA` (as
  `W5.4` does); the PRD table names the outcome (PRD `QA`) but not the writer.
- `D-3` In `W8.5`, the `A3` post-implementation review runs before the `A6` report,
  so that the report includes the verdict.
- `D-4` Moving an increment to the standard path is an accepted handoff
  `W8 -> W2` (`accept_targets: [terminal, W2]`); conflicts, fixes, and scope
  changes return within `W8`; the third non-critical expansion opens a new PRD or
  increment through `W1` (`reject_targets: [W8, W1]`).
- `D-5` Routing label `small-change-candidate` -> `increment-candidate`, and
  `stakeholder_brief.small_change_candidate` -> `increment_candidate`
  (`stakeholder_path_decision` values: `increment` | `standard_path`).
- `D-6` The limit name `MAX_SMALL_CHANGE_STORIES` is kept (Increment size,
  advisory), as the PRD does; the removed-term check is case-sensitive so that
  it does not flag it.
- `D-7` The mechanical check runs against the PID at the last commit that touched
  it (not the working tree), and also when `pid_ref` is current: a quoted
  `before` that does not match the PID at `pid_ref` is a PRD defect reported as
  `conflict`. A `pid_ref` on a later commit that did not touch the PID resolves to
  the last PID commit at or before it.
- `D-8` `status` reports `unknown` for section-level operations with a summarized
  text; `A2` confirms them (operations 1 and 4 here).
- `D-9` The closure commit (PID + PRD) and `QA -> DONE` are left to the
  coordinator after independent review, as instructed; no commit was made.
- `D-10` PID items outside the `PID changes` table were not edited (an edit of
  the anti-loop limits table was reverted after code review: the PID changes
  only through the PID changes table; `core/limits.md` carries the Increment
  wording). Residual
  "small-change" wording remains in `DD-003`, `R-006`, and the historical PRD
  breakdown; it is left for `PRD-product-coach-v4-audit-redirection-01` (naming).
  The PID "Workflows" table has no `W8` row, so none was changed.

### Test results
- `python3 tools/check_layout.py`: OK (2066 checks).
- `python3 tools/build_adapters.py --check`: OK.
- `python3 -m unittest discover -s tests -t .`: 77 tests OK (11 new in
  `tests/freshness`).

## Closure record
- PID commit used by the closure freshness check:
  `18b83e94868a02698218507cdcbf780ef8afc7a7` (`W8.6`, `fresh`).
- PID changes applied to the working tree on `2026-11-20`
  (`python3 tools/pid_freshness.py status`: 22 `applied`, 0 `pending`, 2 `unknown`
  section-level operations confirmed as applied by `A2`):

| # | Op | Target | Final ID | Status |
|---|---|---|---|---|
| 1 | MODIFY | Section "Small change workflow (W8)" -> "Increment workflow (W8)" | - | applied |
| 2 | MODIFY | Section "Operating model", `W8` line | - | applied |
| 3 | MODIFY | Section "Removed from v3", Change Contract bullet | - | applied |
| 4 | MODIFY | Section "Interaction modes" (mode table and switching rules) | - | applied |
| 5 | MODIFY | `UC-011` | `UC-011` | applied |
| 6 | MODIFY | `FR-023` | `FR-023` | applied |
| 7 | MODIFY | `FR-032` | `FR-032` | applied |
| 8 | MODIFY | `FR-033` | `FR-033` | applied |
| 9 | MODIFY | `FR-034` | `FR-034` | applied |
| 10 | MODIFY | `FR-035` | `FR-035` | applied |
| 11 | ADD | `FR-NEW-1` | `FR-053` | applied |
| 12 | ADD | `FR-NEW-2` | `FR-054` | applied |
| 13 | ADD | `FR-NEW-3` | `FR-055` | applied |
| 14 | ADD | `FR-NEW-4` | `FR-056` | applied |
| 15 | ADD | `FR-NEW-5` | `FR-057` | applied |
| 16 | ADD | `FR-NEW-6` | `FR-058` | applied |
| 17 | MODIFY | `DD-011` | `DD-011` | applied |
| 18 | MODIFY | Section "Documents and states", increment bullet | - | applied |
| 19 | MODIFY | `R-007` | `R-007` | applied |
| 20 | REMOVE | `R-008` | - (removed) | applied |
| 21 | ADD | `R-NEW-1` | `R-015` | applied |
| 22 | ADD | `R-NEW-2` | `R-016` | applied |
| 23 | MODIFY | Section "Observability", `W8` health bullet | - | applied |
| 24 | MODIFY | Section "Success criteria", `W8` bullet | - | applied |

- Consistency edit outside the table: PID anti-loop limits text for
  `MAX_SCOPE_EXPANSIONS` and `MAX_SMALL_CHANGE_STORIES` (aligned with
  `core/limits.md`).
- Pending: independent `A8` review and `A6` validation, `QA -> DONE` with
  `acceptance_basis=delegated`, and the closure commit with only the PID and this
  PRD (code left in the working tree for the stakeholder).

### Gates and closure (2026-11-20)
- Code Reviewer (`A8`), independent subagent: 5 findings, all fixed:
  `status` reported a shortening `MODIFY` as applied before it was; `ADD`
  operations were never `pending`; `maintain-pid` lost its `Outputs` heading; the
  PID anti-loop limits table had been edited outside the PID changes table
  (reverted); wrong pass count in the `W8.3` record. Two tests added.
- QA Engineer (`A6`): `check_layout.py` OK (2066 checks), `build_adapters.py
  --check` OK, 79 unit tests OK; AC-1..AC-15 covered by `tests/freshness/`,
  `tests/handoffs/`, and the workflow and skill definitions.
- Closure: `status` 22 `applied`, 2 section-level operations confirmed by `A2`.
  PRD `QA -> DONE` with `acceptance_basis=delegated` (stakeholder OK of
  `W8.2`). Committed together with the implementation, because this repository
  is the Product Coach source itself.

