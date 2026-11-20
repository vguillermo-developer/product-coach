---
name: write-prd
description: Create or update a PRD pinned to a PID commit (pid_ref) with its PID changes and hand it to readiness in TO REFINE, or write an increment PRD in W8; record corrects and correction_class for corrections of closed work.
kind: skill
status: migrated
used_by: [A2]
loads: [core/document-model.md]
migrated_from:
  - internal-skills/definir-prd/SKILL.md
  - internal-skills/definir-prd/references/pid-prd-standard.md
  - internal-skills/definir-prd/references/memory-protocol.md
  - references/prompt-presets.md#prd-create-draft
---

# Write PRD

## Purpose
Create a PRD in `DRAFT` (or update a non-implemented PRD) as the delta of one concrete product change, pinned to a PID commit (`pid_ref`) and carrying its `PID changes`, coherent with the PID (`core/document-model.md` "PRD role", "PID changes and `pid_ref`").
In `W8`, write increment PRDs (`kind: increment`, "Increment PRD" below) and record their state transitions.
Readiness voting belongs to `skills/vote-readiness`; closure documentation belongs to `skills/document-change`.

## Inputs
- `stakeholder_brief` from `W1` (never raw stakeholder input or the `intake_packet`).
- PID, related PRDs, and implemented behavior.
- `A3` input from `skills/review-ui-ux` (`ui-ready-for-solutioning`, `ui_review_pack_ref`) for visual slices.
- `A4` feasibility input (`skills/refine-prd`).
- `rejection_feedback` from `W3` or `W4` when the PRD comes back.
- In `W8.1`: the increment definition input collected by `A1` (`skills/clarify-and-brief`), the `A4` size estimate, and `rejection_feedback` when the increment returns to `W8.1`.

## Procedure
1. Discover product docs and behavior context (`core/document-model.md` heuristics).
2. Identify the operation and confirm the PRD state from evidence; if the state is unknown, ask (through `A1`) before editing:
   - new PRD -> create in `DRAFT`;
   - update of a `DRAFT`/`TO REFINE`/`READY` PRD -> apply here or via `skills/refine-prd`;
   - change to a `DONE` PRD -> invalid; propose a new PRD (editorial errata excepted).
3. Run the coherence, compatibility, and completeness checks in `core/document-model.md`.
4. Escalate blocking questions to `A1` before writing. Stop on contradictions, missing definitions, PRD-state ambiguity, or mixed disconnected scope; for mixed or complex scope, propose a partitioning into several PRDs (`-01/-02/...`).
5. Draft the PRD following "PRD content minimum" and naming in `core/document-model.md`: metadata, scope, use cases, requirements, testable acceptance criteria, traceability to PID requirements and related PRDs, dependencies, and risks. Record a per-PRD implementation pre-authorization only when the stakeholder granted it. Present agents, workflows, steps, and limits as `Name (code)` (`core/naming.md`).
6. Record `pid_ref` and the `PID changes` section for every new PRD (`RED-004`, format below). Never edit a `READY` PID: the changes live in the PRD and are applied at closure (`skills/maintain-pid` `apply-prd-changes`). A PRD that implements a `baseline: target` PID without changing it records `PID changes: none` and its `coverage_delta`. `pid_baseline_from` / `pid_baseline_to` are no longer written.
   - `pid_ref`: `<PID path>@<hash of the last commit that touched the PID>` (`git log -1 --format=%H -- <PID>`). Read the PID at that commit with `git show <hash>:<path>`. If the PID has uncommitted changes, warn `A1`, who asks the stakeholder to commit before `pid_ref` is recorded. Start `pid_ref_history: []`.
   - `PID changes`: a table `| Op | Target | Before | After |` with `ADD` | `MODIFY` | `REMOVE` on `UC/FR/NFR/DD/R/P/Q` IDs or PID sections; `MODIFY`/`REMOVE` of an item with an ID quotes the PID text at `pid_ref` literally, between `"..."` (a `|` inside a cell is written `\|`); section-level operations may summarize `before`; new IDs are provisional (`FR-NEW-1`) and get final IDs at closure.
   - Add the sections `Freshness check record`, `Implementation record` (filled at closure), and `Closure record`.
7. Corrections of closed work: when the change corrects the result of a closed PRD or increment, record `corrects: <work_id>` and `correction_class` (`avoidable` | `new_information`) as confirmed by the stakeholder through `A1` (`core/document-model.md`, Corrections of closed work). Clarification questions during discovery are never corrections.
8. For a visual slice, include `ui_review_pack_ref`, visual acceptance criteria, visual implementation notes, and `post_implementation_review_required=true`.
9. If the solution may introduce or update a third-party code dependency, note it as an open item for `A4`. The decision is made in `W4` by `skills/evaluate-dependency`, and its block is added to the PRD when it applies.
10. When the draft is complete enough for refinement, set `TO REFINE` and hand the PRD to `W3`.
11. When committee or refinement work needs intermediate context across turns, use `.productcoach/tmp/<work-id>/committee-context/` per `core/operational-artifacts.md`.

## Increment PRD (`W8`)
- File `PRD-<area>-increment-<NN>.md`, title `PRD Increment - ...`, metadata `kind: increment`; optional `corrects: <work_id>` and `correction_class` when it corrects a closed PRD or increment.
- `pid_ref`, `pid_ref_history`, and `PID changes` as in step 6.
- Never edit the PID in `W8.1`; the PID changes live in the PRD until closure (`W8.6`).
- Required sections: summary, scope included/excluded, acceptance criteria (visual ones included), `PID changes`, simplified readiness record, freshness check record, implementation record, closure record.
- An increment never amends another PRD. If an open PRD already covers the change, modify that PRD instead (Refine/Fix) and report it to `A1`.
- State transitions recorded by `A2`: `DRAFT -> READY` (`W8.2`), `READY -> QA` (`W8.4`), `QA -> READY` (validation fixes), `READY -> DRAFT` and `QA -> DRAFT` (freshness conflict or scope change). `QA -> DONE` belongs to `skills/document-change` at `W8.6`. An increment PRD is never created in `DONE`.

## Outputs
- PRD draft or update, with the operation selected and the evidence for the detected state.
- Findings: coherence, compatibility, completeness.
- Blocking questions escalated to `A1`.
- `pid_ref` and the `PID changes` section (or `PID changes: none`); `corrects` and `correction_class` when they apply.
- Visual review refs when a visual slice exists.
- Partitioning suggestion when needed.

## Guardrails
- Write only product documentation (`agent` mode, `write_scope=docs`); never change code.
- Use the single PRD model; an increment PRD is a PRD type, and there are no other change-document types.
- Preserve semantics: the PID is the accepted current specification; the PRD is the delta, applied at closure. Never use one PRD to modify another, and never edit a `READY` PID from this skill.
- Project behavior memory only with explicit stakeholder approval (`core/operational-artifacts.md`).
- Write the PRD in the stakeholder's language by default; use English when unclear.
