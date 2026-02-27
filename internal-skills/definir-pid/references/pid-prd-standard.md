# PID/PRD Standard (Embedded, Single-PRD Model)

## Canonical document model
- `PID`: canonical current specification of a product area (`what`, not `how`).
- `PRD`: single historical change document type (all changes use PRD).
- `PRD` states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.

## PID role (hybrid model)
- PID remains the canonical current specification of desired behavior for the area.
- PID should not contain implementation plan/tasks or low-level technical solution details.
- PID should stay coherent with implemented behavior and can include minimal coverage metadata (for example `pending` / `partial` / `covered`) to reduce ambiguity during planning.

## PRD role
- A PRD captures a concrete product change (historical change document / migration-like artifact).
- A PRD can cover new pending requirements or change existing behavior; the document type does not change.
- If the PRD changes PID requirements, include explicit requirement transition (`before -> after`) and record PID sync intent for closure.
- `DONE` PRDs are immutable except editorial errata; future changes require a new PRD.

## PRD state model (recommended transitions)
- `DRAFT -> TO REFINE` (optional)
- `DRAFT -> READY`
- `TO REFINE -> READY`
- `READY -> QA` (after implementation)
- `QA -> READY` (if QA requests in-scope fixes)
- `QA -> DONE` (scope validated and closed)
- `READY -> DRAFT/TO REFINE` only for substantial pre-implementation scope rework

## Naming conventions
- PID file: `PID.md` per product area.
- PRD folder: `PRDs/` (single folder for all PRDs).
- PRD file: `PRD-<slug>-01.md`.
- `-01/-02/...` is a sequence by slug and groups related PRDs lexicographically.
- PRD state is metadata, never part of the filename.

## Partitioning suggestion policy (optional, not mandatory)
- Do not require iteration by default.
- Suggest partitioning only when PRD complexity score `S` (0..10) meets threshold `T = 5 + K_PART`.
- Default `K_PART = 2` => default threshold `T = 7`.
- If partitioning is suggested, keep slug stable and increment sequence (`-01`, `-02`, ...).

## Core process rules
- Treat PRDs as live documents before implementation (until they are `DONE`).
- Analyze critically before planning: contradictions, ambiguities, missing requirements, and incompatibility with current implementation or related docs.
- Preserve requirement and decision traceability between PID, PRD, and execution tasks.
- Prefer vertical slices that produce verifiable behavior, but do not force partitioning unless complexity justifies it.

## PID content minimum
- Executive summary and product objective.
- Scope included / excluded.
- Context and problem statement.
- Use cases grouped by actor and objective.
- Functional requirements `RF-xxx`.
- Business rules / non-functional requirements `RN-xxx`.
- Product or architecture design decisions `DD-xxx` when relevant.
- (Optional but recommended) Coverage metadata for requirements/use cases (`pending` / `partial` / `covered`).

## PRD content minimum (single model)
- Metadata: `estado`, `slug`, sequence (implied by filename), and references.
- Summary and objective of the change.
- Scope included / excluded.
- Use cases and impacted scenarios (with compatibility notes if needed).
- Requirements / acceptance criteria for this change (PRD-local IDs optional, but be consistent).
- References to PID requirements and related PRDs.
- Solution approach at product/solution level (avoid low-level details unless needed).
- Dependencies and risks.
- `Cambios en codigo` section when useful for implementation localization.
- `Cambios a requisitos del PID` section when PID requirements are clarified/modified.
- QA/closure notes when moving through `QA` and `DONE`.

## PID update policy
- PID is the canonical current specification.
- PRDs are the history of change deltas.
- If a PRD changes PID requirements, document the transition inside the PRD and synchronize PID at closure (`QA -> DONE`) after validated implementation.
- Never use one PRD to silently rewrite another PRD's historical scope.

## Requirement numbering conventions
- PID: `RF-xxx`, `RN-xxx`, `DD-xxx`.
- PRD: use stable, document-local requirement identifiers only if helpful; otherwise rely on explicit references and acceptance criteria. Be consistent within the PRD.

## Coherence checks required in all skills
- Internal coherence inside each PID/PRD.
- External coherence across PID <-> PRD <-> implemented behavior.
- Compatibility with states, transitions, business rules, reports, permissions, and integrations.
- Completeness of use cases, acceptance criteria, edge cases, and dependencies.
- If coherence or compatibility breaks, stop and ask before changes.

## Context discovery heuristics (agnostic to file names)
- Search candidate folders: `docs/`, `product/`, `spec/`, `requirements/`, `context/`, `decisions/`, `adr/`.
- Search candidate files by filename/content hints: `pid`, `prd`, `scope`, `requirement`, `requisito`, `rf-`, `rn-`, `dd-`, `use case`, `caso de uso`, `business rule`, `decision`, `change`, `behavior`, PRD states.
- For project behavioral context, also scan docs and notes for decisions/rationale even without explicit PID/PRD keywords.
- If multiple conflicting sources exist, stop and ask which sources are canonical.
