# Refinement Playbook (PID/PRD, Single-PRD Model)

## Scope of refinement
Refinement means improving an existing product document without changing implementation code, and only for scope not implemented yet.

For PRDs, refinement applies only while the PRD is not implemented (`DRAFT`, `TO REFINE`, or `READY`).
If requested changes impact already implemented behavior, or the PRD is in `QA`, route to QA/fix or new PRD flow.
If the PRD is `DONE`, do not mutate historical scope (except editorial errata).

## Eligibility gate
- **Eligible for refinement**:
- PID updates that clarify requirements without changing implemented behavior unexpectedly.
- PRD in `DRAFT`, `TO REFINE`, or `READY` where scope is not implemented yet.
- **Not eligible for refinement**:
- Any modification over implemented behavior that requires code changes or compatibility transition handling.
- PRD in `QA` when changes are QA findings/fixes (route to QA/fix flow).
- PRD in `DONE` for real scope/behavior changes (create a new PRD).
- **Mixed request**: split refinement (non-implemented part) from QA/fix or new PRD work after user confirmation.

## Quality dimensions
- **Completeness**: all relevant actors, scenarios, constraints, and edge cases are covered.
- **Unambiguity**: requirements and acceptance criteria are concrete, measurable, and testable.
- **Consistency**: no contradictions inside the document or across related docs.
- **Traceability**: requirements map clearly to PID references, acceptance criteria, and known impacts.
- **Compatibility**: planned intent is compatible with current behavior boundaries, states, and rules.
- **Dependency hardening**: when `build-vs-buy` applies, the document shows gateway result, security/origin review, compatibility assessment, and auditable decision rationale.

## Typical anti-patterns
- Vague requirements without acceptance criteria.
- Missing negative cases or error paths.
- Scope that mixes disconnected initiatives.
- Conflicting terminology across PID/PRDs.
- Silent scope changes during refinement instead of explicit PRD change or QA/fix flow.
- Editing a `DONE` PRD to add new behavior instead of creating a new PRD.
- Popularity-only dependency recommendations without primary evidence.
- Missing security/origin/compatibility review for a proposed dependency.
- Missing `committee_vote` or stable-version path for `adopt-third-party`.

## PID/PRD-specific checks
- PID:
- Problem statement and objective are explicit.
- Included/excluded scope is clear.
- Use cases include actor + objective.
- `RF/RN/DD` numbering is consistent and stable.
- Coverage metadata (if used) is coherent with known implementation evidence.

- PRD:
- PRD state is explicit and coherent with requested operation.
- Scope and use cases are clear.
- Acceptance criteria are testable and non-contradictory.
- Dependencies and assumptions are explicit.
- If the PRD changes PID requirements, `Cambios a requisitos del PID` is explicit.
- PRD does not silently rewrite another PRD's historical scope.
- If a dependency decision applies, `library-evaluation-gate` result is explicit and the document compares at least `framework-native` vs other viable paths.
- If `adopt-third-party` is proposed, compatibility/security evidence and `committee_vote.unanimity_result=pass` are explicit.

## Discovery heuristics
- Candidate folders: `docs/`, `product/`, `spec/`, `requirements/`, `context/`, `decisions/`, `adr/`.
- Content signals: `PID`, `PRD`, PRD states (`DRAFT`, `READY`, `QA`, `DONE`), `RF-`, `RN-`, `DD-`, `alcance`, `scope`, `caso de uso`, `acceptance`, `estado`, `transicion`, `decision`, `change`.
- Also inspect behavior notes/changelogs for historical constraints.

## Routing outcomes when refinement is not eligible
- `qa-fix`: PRD is in `QA` and requested changes are in-scope fixes.
- `nuevo-prd`: requested changes add/modify scope beyond the current PRD (especially if PRD is `DONE`).
- `cerrar`: PRD is in `QA` and evidence indicates it should move to `DONE` instead of being refined.

## Memory protocol
Use project-local memory folder `<project-root>/.agent-behaviour-memory/`.

Files:
- `rules.yaml`
- `decisions.log.md`
- `pending.md`

Rules:
- Never write memory without explicit user approval.
- Never alter core behavior from memory.
- Stop and ask on core/memory conflicts.
- Promote memory to core only on explicit user request.
