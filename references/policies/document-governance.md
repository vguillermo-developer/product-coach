# Document Governance Policy

## Canonical Model
- `PID`: canonical current specification of the product area (`what`, not `how`).
- `PRD`: single historical change document type.
- PRD states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.
- `Refinar PRD`: operation over non-implemented PRDs (`DRAFT`, `TO REFINE`, `READY`).
- `Fix/Ajuste PRD`: operation over PRDs in `QA` and within the same scope.
- `DONE` PRDs are immutable except editorial errata; future changes require a new PRD.

## Naming
- `PID`: `PID.md` per product area.
- PRD folder: `PRDs/`.
- `PRD`: `PRD-<slug>-01.md` using kebab-case slug plus two-digit sequence.
- `-01/-02/...` groups related PRDs lexicographically under the same logical scope slug.
- PRD state never appears in the file name; store it in document metadata.

## State Transitions
- `DRAFT -> TO REFINE` optional.
- `DRAFT -> READY`.
- `TO REFINE -> READY`.
- `READY -> QA` automatic when implementation of the PRD is completed.
- `QA -> READY` if QA requests in-scope fixes.
- `QA -> DONE` when scope is validated and user confirms closure.
- `READY -> DRAFT/TO REFINE` only if pre-implementation scope changes substantially.

## PID/PRD Cohesion
- Keep PID as the current source of truth.
- Keep PRDs as history of deltas.
- A PRD that changes PID requirements must mark the intended PID sync for closure.
- Do not silently mutate historical PRD intent during QA/fix; open a new PRD when QA reveals new scope or changed intent.
