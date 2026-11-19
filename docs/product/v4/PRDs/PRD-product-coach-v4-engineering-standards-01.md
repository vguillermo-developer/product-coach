# PRD - Product Coach v4 Engineering Standards (01)

## Metadata
- id: `PRD-product-coach-v4-engineering-standards-01`
- slug: `product-coach-v4-engineering-standards`
- sequence: `01`
- state: `READY`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
- coverage_delta: `partial` (`FR-010`, `FR-011`, `FR-014`, `UC-010`, Engineering standards section)
- depends_on: `PRD-product-coach-v4-architecture-split-01`

## Summary
Ship a default set of stack-agnostic engineering standards owned by the Tech Lead
(`A4`), consulted in `W4` and verified by the Code Reviewer (`A8`) in `W5`. A target
project may override or extend them through `.productcoach/config.yaml`. Standards
are optional at runtime.

## Change goal
- `A4` designs against explicit, citable rules instead of implicit preferences.
- `A8` rejects with precise references (`failed_criteria` = standard rule IDs).
- Projects keep control: they can replace, extend, or disable the defaults.

## Current gap
- v3 has no engineering standards; technical decisions depend on each model's
  defaults, which hurts cross-model consistency (`NFR-001`).
- v3 has no code reviewer that could enforce standards.

## Scope included
### Standard file format (`standards/<area>.md`)
- Frontmatter: `id` (`STD-<AREA>`), `title`, `version`, `applies_to` (`A4` | `A5` |
  `A7` | `A8`), `stack` (`any` by default).
- Body: rules with stable IDs `STD-<AREA>-NNN`, a level (`must` | `should`), the
  rationale, and how `A8` verifies the rule (`check`).

### Default standards set (stack-agnostic)
| File | Area | Examples of rules |
|---|---|---|
| `architecture.md` | `ARC` | Respect existing module boundaries; document decisions with alternatives |
| `code-style.md` | `STY` | Follow the project formatter/linter when present; consistent naming |
| `error-handling.md` | `ERR` | No swallowed errors; actionable messages |
| `testing.md` | `TST` | Tests for each story AC; no unrelated test removal; deterministic tests |
| `security.md` | `SEC` | No secrets in code; validate external input; least privilege |
| `dependencies.md` | `DEP` | Dependency evaluation before adding; pin versions per ecosystem norms |
| `api-contracts.md` | `API` | Backward compatibility unless the PRD says otherwise; versioned changes |
| `frontend.md` | `FE` | Visual states covered; accessibility basics; responsive behavior per UX criteria |
| `observability.md` | `OBS` | Meaningful logs at boundaries; no sensitive data in logs |
| `documentation.md` | `DOC` | Comment only non-obvious code; update docs affected by the change |
| `version-control.md` | `VCS` | Small, scoped changes per story; descriptive commit messages |

### Project override (`.productcoach/config.yaml`)
```yaml
standards:
  path: docs/engineering/standards/   # default
  inherit_defaults: true              # false disables all defaults
```
- A project file with the same name replaces the default file.
- A project file with a new name extends the set.
- A project rule with the same `STD-` ID as a default rule replaces it; a rule
  can be disabled explicitly with `level: off` and a rationale.

### Effective standards
- `A4` resolves `standards_effective` in `W4`: a list of `{rule_id, level, source:
  default|project, file}`. It is stored with the plan and referenced by stories
  (`standards_refs`).
- If no standards are effective, `A4` records its own technical decisions in the
  architecture, and `A8` reviews consistency against them.

## Scope excluded
- Stack-specific packs (for example TypeScript, Python, Java); left to project
  overrides (see `Q-STD-001`).
- Automated linting or enforcement tooling.

## Requirements
- `STD-REQ-001` The default standards set exists under `standards/`, with stable
  rule IDs.
- `STD-REQ-002` Each rule declares a level, a rationale, and a check.
- `STD-REQ-003` The override mechanism resolves per file and per rule as specified.
- `STD-REQ-004` `A4` records `standards_effective` in every `W4` run.
- `STD-REQ-005` `A8` cites rule IDs in `failed_criteria` for every
  `standards_violation`.
- `STD-REQ-006` With no effective standards, the workflow still runs: `A4`
  decides, and `A8` checks consistency.

## Acceptance criteria
- `AC-STD-001` All 11 default files exist and validate against the standard file
  format.
- `AC-STD-002` A test project with a same-name override, a new file, and
  `inherit_defaults: false` produces the expected `standards_effective` in each
  case.
- `AC-STD-003` A seeded violation is rejected by `A8` with the correct rule ID.
- `AC-STD-004` A run without standards completes `W4`/`W5` with recorded decisions.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: default set, override, and optionality match the PID
- `UX` (weight 1): approve: frontend.md is bound to A3 visual acceptance criteria
- `Tech Lead` (weight 2): approve: rules are citable by ID and each has a check
- weighted_result: `4/4`
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-STD-001` Generic rules are too vague to verify. Mitigation: every rule has a
  `check`; rules without one are `should`.
- `R-STD-002` Defaults conflict with project conventions. Mitigation: the project
  formatter/linter and overrides take precedence.

## References and traceability
- PID: Engineering standards section, `FR-010`, `FR-011`, `FR-014`, `Q-001`
  (resolved).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-STD-001` Ship optional stack packs later in a separate PRD? Resolved: yes,
  after v4.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-engineering-standards-01`
