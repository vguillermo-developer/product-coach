---
name: refine-prd
description: Audit and refine a not-yet-implemented PID or PRD for completeness, testability, coherence, and compatibility without silent scope change.
kind: skill
status: migrated
used_by: [A2, A3, A4]
loads: [core/document-model.md]
migrated_from:
  - internal-skills/refinar-pid-prd/SKILL.md
  - internal-skills/refinar-pid-prd/references/refinement-playbook.md
  - references/prompt-presets.md#prd-refine
---

# Refine PRD

## Purpose
Improve an existing PID or PRD only for scope that is not implemented yet: clarity, completeness, coherence, compatibility, and actionable precision.
Each role refines through its own lens: `A2` scope and value, `A3` user experience and visual criteria, `A4` technical feasibility.

## Modes
- `audit` (default when intent is not explicit): evaluate and propose improvements; no edits. `A3` and `A4` always work in `audit` (`plan` mode).
- `refine`: apply approved improvements. Only `A2` applies edits (`agent` mode, `write_scope=docs`).

## Eligibility
- Eligible: a PID in `DRAFT` or `TO REFINE` (its own definition); PRDs in `DRAFT`, `TO REFINE`, or `READY` whose scope is not implemented. Changes to a `READY` PID are refined as the PRD `PID changes`, never in the PID.
- Also eligible: a PRD returned `QA -> TO REFINE` by a freshness conflict at closure (`W7.2`). Refine only the failing `PID changes` and what they affect; the implemented code is kept, `W3` votes only on the changed parts, and `W5`/`W6` rerun only on what changes.
- Not eligible, return to `A1` for routing with one outcome:
  - `qa-fix`: PRD in `QA` and the change is an in-scope fix (`W6 -> W5` loop);
  - `new-prd`: substantial/new work beyond the PRD, or a `DONE` PRD (editorial errata excepted). Exception: an active standard PRD may use the explicitly approved bounded blocking-delta path in `core/delivery.md`; never apply it to W8 or call it an ordinary fix.
  - `close`: PRD in `QA` and evidence says it should go to acceptance (`W7`).
- Any change over implemented behavior that needs code changes or a compatibility transition is not refinement.
- Mixed request: split the eligible part from the rest after confirmation through `A1`.

## Procedure
1. Identify the target document and type (PID or PRD) and state the active role lens.
2. Discover related sources (`core/document-model.md` heuristics) and decide eligibility.
3. Run the coherence checks in `core/document-model.md`, then evaluate the quality dimensions:
   - completeness: actors, scenarios, use cases, constraints, edge cases;
   - unambiguity: concrete, measurable, testable requirements and acceptance criteria;
   - consistency: no contradictions inside the document or across related docs; no terminology drift;
   - traceability: requirements map to PID refs, acceptance criteria, and known impacts;
   - compatibility: intent fits current behavior boundaries, states, and rules;
   - visual quality (visual slice): explicit visual acceptance criteria, states, and evidence traceability, never collapsed into generic requirements;
   - dependency hardening: when the PRD carries a dependency evaluation block, it shows the gate result, security/origin review, compatibility assessment, stable-version path, and the committee vote for `adopt-third-party`, and compares at least the framework-native path with other viable paths (`skills/evaluate-dependency`).
4. Check document specifics:
   - PID: explicit problem and objective; clear included/excluded scope; use cases with actor and objective; stable requirement numbering; coverage metadata coherent with implementation evidence.
   - PRD: explicit state coherent with the operation; clear scope and use cases; testable, non-contradictory acceptance criteria; explicit dependencies and assumptions; `pid_ref` recorded and a `PID changes` section (literal `before` for every `MODIFY`/`REMOVE` of an item with an ID, provisional IDs for `ADD`, or `none`); `corrects` and `correction_class` when the PRD corrects closed work; no silent rewrite of another PRD; no edit of a `READY` PID.
5. Flag anti-patterns: vague requirements without acceptance criteria; missing negative cases or error paths; disconnected initiatives mixed in one scope; silent scope change; editing a `DONE` PRD to add behavior; popularity-only dependency recommendations; missing security/origin/compatibility review or committee vote for a proposed dependency.
6. Build a proposal grouped by severity. Escalate product decisions that evidence cannot settle to `A1`; ask whether to split mixed scope.
7. In `refine` mode, apply the approved refinements with explicit traceability.

## Simplified readiness (`W8.2`)
- `A2` and `A4` audit the increment PRD (`plan` mode) and each records `approve` or a rejection with `rejection_feedback`; there is no weighted vote and no committee.
- `A2` checks scope, acceptance criteria, and `PID changes` (literal `before` for every `MODIFY`/`REMOVE` of an item with an ID, provisional IDs for `ADD`); `A4` checks feasibility, size, and eligibility.
- A rejection returns the PRD to `W8.1`; both approvals go to `A1` for the stakeholder OK.

## Outputs
- Findings by severity and blocking questions.
- Proposed or applied refinements, with scope-change warnings when applicable.
- Visual and dependency evidence gaps when applicable.
- Suggested PRD state (`DRAFT`, `TO REFINE`, or `READY` candidate for `W3`) or a routing outcome (`qa-fix`, `new-prd`, `close`).
- Residual risks.

## Guardrails
- Never change code; never mutate `DONE` history.
- Never change scope implicitly; a scope change is a new PRD or an explicit, confirmed change.
- Project behavior memory only with explicit stakeholder approval (`core/operational-artifacts.md`).
