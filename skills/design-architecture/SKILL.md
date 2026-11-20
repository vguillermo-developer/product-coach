---
name: design-architecture
description: Assess whether a READY PRD is implementable and propose its architecture with recorded technical decisions and standards_effective, before story decomposition (W4.1).
kind: skill
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
used_by: [A4]
loads: [core/schemas/rejection_feedback.v1.yaml, core/limits.md]
---

# Design Architecture

## Purpose
First step of `W4` (`W4.1`), owned by `A4` in `plan` mode. It turns a `READY`
PRD into an architecture that `skills/decompose-stories` can split into stories
(`FR-009`). It produces no code and no story files. The content, file format,
and precedence of engineering standards are defined in `standards/README.md`;
this skill resolves and records the result as `standards_effective`.

## Inputs
- PRD in `READY` and the canonical PID (`core/document-model.md`).
- Default engineering standards (`standards/`) and project standards from
  `.productcoach/config.yaml` (`standards.path`), when present.
- The current code and docs of the affected area (evidence map).
- `ui_review_pack` for visual slices.
- On a replan from `W5`: the `rejection_feedback` and the previous architecture.

## Procedure
1. Confirm the PRD state is `READY`. Any other state is a `handoff_incomplete`
   rejection of the inbound handoff.
2. Assess implementability against the PRD requirements and acceptance criteria:
   contradictions, ambiguities, uncovered requirements, compatibility risks with
   implemented behavior. Do not assume unstated requirements.
3. If the PRD is not implementable, do not edit it. Reject the inbound handoff to
   `W2` with `rejection_feedback`: `feasibility_issue` (PRD asks for something
   that cannot be built as specified) or `requirement_gap` /
   `acceptance_criteria_gap` (PRD incomplete). Record the self-check before
   attributing the problem to `W2`. The PRD goes `READY -> TO REFINE`.
4. Resolve `standards_effective` with
   `python3 tools/standards.py effective --project <project-root>`: each
   effective rule as `{rule_id, level, source: default|project, file}`, from the
   default standards and the project standards of `.productcoach/config.yaml`
   (`standards.path`, `standards.inherit_defaults`). Record the result in every
   `W4` run (`STD-REQ-004`), including the disabled rules it reports. Invalid
   project standards (`valid: false`) are reported to `A2` and never silently
   ignored. If none are effective (`none_effective: true`), record that
   explicitly and decide technical choices yourself (step 6, `STD-REQ-006`).
5. Propose the architecture: affected modules and files, interfaces and shared
   contracts, data flow, error handling, test strategy, and compatibility or
   transition needs. Prefer the smallest design that meets the PRD.
6. Record each technical decision with a `decision_id` (for example `TD-1`),
   alternatives considered, evidence, owner (`A4`), and confidence. With no
   effective standards these decisions are the review baseline of `A8`, cited as
   `A4-decision:<decision_id>`. A decision that reverses an earlier one requires
   `decision-supersedes` metadata (`core/invariants.md`).
7. Flag dependency evaluation (`W4.2`, `skills/evaluate-dependency`) when the
   design may introduce or update a third-party code dependency. Domain-specific
   or differentiating capabilities may skip it with a recorded justification.
8. For a visual slice, request the pre-implementation review (`W4.3`,
   `skills/review-ui-ux`) with the parts of the architecture that affect the UI.
9. On a replan, address every `failed_criteria` of the received feedback and
   state the `change_rationale`; replans are bounded by `MAX_REPLAN_CYCLES`.
10. Hand the architecture straight to `skills/decompose-stories` (`W4.4`); there
    is no extra architecture gate. `A1` presents it with the plan summary in
    `W4.6`.

## Outputs
- `architecture`: components, affected files/modules, interfaces, data flow,
  test strategy, compatibility/transition notes.
- `technical_decisions`: `{decision_id, decision, alternatives, evidence, owner, confidence}`.
- `standards_effective` (possibly empty, explicitly recorded), stored with the
  plan by `skills/decompose-stories`.
- `dependency_evaluation_trigger`: `required` with candidate and reason, or
  `not-applicable`.
- `visual_review_request` when `visual_slice=true`.
- Or a rejection to `W2` with `rejection_feedback` (`core/schemas/rejection_feedback.v1.yaml`).

## Guardrails
- `plan` mode only: no code, no PRD edits, no story files.
- `A8` later reviews code against this architecture and `standards_effective`;
  never weaken a standard to make a design pass.
- Product questions escalate to `A2` (then `A1`); never to the stakeholder.
- Record step telemetry with `skills/record-telemetry`.
