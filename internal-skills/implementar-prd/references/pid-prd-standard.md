# PID/PRD Standard (Embedded, Single-PRD Model)

## Canonical document model
- `PID`: canonical current specification of a product area (`what`, not `how`).
- `PRD`: single historical change document type (all complex/structural changes use PRD).
- `PRD` states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.

## PID role
- PID remains the canonical current specification of desired behavior for the area.
- PID must not contain implementation plan/tasks or low-level technical solution details.
- PID can include minimal coverage metadata (`pending` / `partial` / `covered`) when useful.
- `ui-problem-framed` outputs may feed PID when they still describe product friction, unmet need, or user-facing problem definition rather than a solution.

## PRD role
- A PRD captures a concrete product change as historical delta.
- If PRD changes PID requirements, include explicit requirement transition (`before -> after`) and record PID sync intent for closure.
- `DONE` PRDs are immutable except editorial errata; future changes require a new PRD.
- When a change includes `visual_slice`, PRD must keep explicit visual evidence and acceptance traceability.

## Hybrid execution support (`lite` / `full`)
- `full`: standard PRD lifecycle (`DRAFT -> TO REFINE -> READY -> QA -> DONE`).
- `lite`: Change Contract path for low-risk changes (`DRAFT -> APPROVED -> IMPLEMENTED -> QA-VALIDATED -> CLOSED`).
- Default rule:
- `lite` when `R <= 4` and no structural trigger.
- `full` when `R >= 5` or any structural trigger appears.

## Structural triggers that force `full`
- state/transition changes,
- API/data/permission contract changes,
- non-trivial cross-module coupling,
- need for real parallel engineering slices,
- high rollback cost.

## PRD state model (recommended transitions)
- `DRAFT -> TO REFINE` (optional)
- `DRAFT -> READY`
- `TO REFINE -> READY`
- `READY -> QA` (after implementation)
- `QA -> READY` (if QA requests in-scope fixes)
- `QA -> DONE` (scope validated and closed)
- `READY -> DRAFT/TO REFINE` only for substantial pre-implementation scope rework

## PRD readiness committee gate
- Members: `PO`, `UX`, `Tech Lead`.
- Vote weights: `PO=1`, `UX=1`, `Tech Lead=2`.
- Default transition to `READY` requires unanimity.
- `MAX_VOTE_ITERATIONS=3`.
- If iteration 3 still fails unanimity, escalate dissent/consequences to user.
- User may authorize `user-risk-override` to continue with explicit risk acceptance.

## Naming conventions
- PID file: `PID.md` per product area.
- PRD folder: `PRDs/` (single folder for all PRDs).
- PRD file: `PRD-<slug>-01.md`.
- `-01/-02/...` is a sequence by slug and groups related PRDs lexicographically.
- PRD state is metadata, never part of the filename.

## Core process rules
- Treat PRDs as live documents before implementation (until `DONE`).
- Analyze critically before planning: contradictions, ambiguities, missing requirements, and incompatibility with current implementation or related docs.
- Preserve requirement and decision traceability between PID, PRD (or Change Contract), and execution tasks.
- Keep `PID` as canonical source and PRD/Change Contract as change artifacts.

## PID content minimum
- Executive summary and product objective.
- Scope included / excluded.
- Context and problem statement.
- Use cases grouped by actor and objective.
- Functional requirements `RF-xxx`.
- Business rules / non-functional requirements `RN-xxx`.
- Product/design decisions `DD-xxx` when relevant.

## PRD content minimum
- Metadata: `estado`, `slug`, sequence (implied by filename), references.
- Summary and objective of the change.
- Scope included / excluded.
- Use cases and impacted scenarios.
- Requirements / acceptance criteria for this change.
- References to PID requirements and related PRDs.
- Dependencies and risks.
- `Cambios en codigo` section when useful for implementation localization.
- `Cambios a requisitos del PID` section when PID requirements are clarified/modified.
- QA/closure notes for transitions through `QA` and `DONE`.
- For `visual_slice`, include:
- `ui_review_pack_ref`
- visual acceptance criteria
- visual implementation notes
- `post_implementation_review_required=true`

## Build-vs-buy minimum (when dependency decision applies)
- Run `library-evaluation-gate` and record one closed outcome:
- `use-framework-native`
- `adopt-third-party`
- `build-in-house`
- `continue-search`
- `not-applicable`
- Evaluate `framework-native` before third-party adoption.
- Document at least:
- `framework_target_ref`
- `runtime_target_ref`
- `version_compatibility_assessment`
- `candidate_name`
- `official_source_ref`
- `official_repository_ref` when available
- `official_registry_ref` when available
- `latest_stable_version_ref` when applicable
- `documentation_assessment`
- `community_signal` (secondary evidence only)
- `license_assessment` when visible
- `origin_trust_assessment`
- `security_review_summary`
- `decision`
- `discard_reason` when a candidate is rejected
- rationale matching the decision:
- `framework_rationale`
- `adoption_rationale`
- `build_rationale`
- `search_next_step`
- Positive `adopt-third-party` additionally requires `committee_vote` with `proposer_engineer`, `Tech Lead`, `QA-Security Engineer`, and `unanimity_result=pass`.
- Reject prerelease/development adoption paths, suspicious origin, active unmitigated vulnerability exposure, clearly insufficient documentation, or visible incompatible license constraints unless the user explicitly overrides risk.

## Change Contract content minimum (`lite`)
- `change_contract_id`
- `pid_baseline_ref`
- objective
- business/user outcome expected
- in-scope / out-of-scope
- acceptance criteria
- constraints/non-goals
- `visual_slice` (`true`/`false`)
- `ui_review_pack_ref` when `visual_slice=true`
- visual acceptance criteria when `visual_slice=true`
- `brief_completeness_score` (`>= 0.85` for approval)
- `scope_freeze_status` (`draft`/`frozen`)
- `ux_impact_assessment` (`yes`/`no`/`unknown`)
- triad validation:
- `po_review` (`approve`/`reject`)
- `ux_review` (`approve`/`reject`/`n/a`) with rationale when `n/a`
- `tech_lead_review` (`approve`/`reject`)
- `user_approval` (`approved`/`rejected`)
- accepted risks
- QA plan (including `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` when runtime/visual validation applies)
- rollback plan
- `build-vs-buy` block when a dependency decision applies, with the same closed decision model and compatibility/security evidence required above

## PID update policy
- PID is canonical current specification.
- PRDs/Change Contracts are change history.
- If a PRD changes PID requirements, sync PID at closure (`QA -> DONE`) after validated implementation.
- Never use one PRD to silently rewrite another PRD historical scope.

## Coherence checks required in all skills
- Internal coherence inside each PID/PRD/Change Contract.
- External coherence across PID <-> PRD/Contract <-> implemented behavior.
- Compatibility with states, transitions, business rules, reports, permissions, integrations.
- Compatibility/security/origin evidence for dependency decisions when `build-vs-buy` applies.
- Completeness of use cases, acceptance criteria, edge cases, dependencies.
- If coherence/compatibility breaks, stop and ask before changes.

## Context discovery heuristics (agnostic to file names)
- Search candidate folders: `docs/`, `product/`, `spec/`, `requirements/`, `context/`, `decisions/`, `adr/`.
- Search content hints: `pid`, `prd`, `change contract`, `rf-`, `rn-`, `dd-`, `use case`, `business rule`, PRD states.
- Also scan behavior notes/changelogs for constraints and rationale.
- If multiple conflicting sources exist, stop and ask which are canonical.
