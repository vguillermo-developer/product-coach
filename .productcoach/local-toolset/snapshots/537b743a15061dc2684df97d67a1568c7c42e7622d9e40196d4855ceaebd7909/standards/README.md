# Default engineering standards

Owner: `PRD-product-coach-v4-engineering-standards-01`.

Stack-agnostic standards owned by Tech Lead (`A4`) (`agents/tech-lead.md`),
consulted in Technical Design & Planning (`W4`) and verified by Code Reviewer
(`A8`) (`agents/code-reviewer.md`) in Implementation (`W5`) and Increment (`W8`).
Projects override or extend them through `.productcoach/config.yaml`
(`core/schemas/project_config.v1.yaml`). Standards are optional at runtime.
Stack-specific packs are out of scope (`Q-STD-001`); projects add them as
project standards.

## Default set
| File | Area | Topic |
|---|---|---|
| `architecture.md` | `ARC` | Module boundaries, recorded decisions, shared contracts |
| `code-style.md` | `STY` | Project formatter/linter, naming, focused units |
| `error-handling.md` | `ERR` | No swallowed errors, actionable messages |
| `testing.md` | `TST` | Tests per story acceptance criterion, deterministic tests |
| `security.md` | `SEC` | No secrets, input validation, least privilege |
| `dependencies.md` | `DEP` | Dependency evaluation, pinned versions, licenses |
| `api-contracts.md` | `API` | Backward compatibility, versioned breaking changes |
| `frontend.md` | `FE` | Visual states, accessibility, responsive behavior per UX criteria |
| `observability.md` | `OBS` | Boundary logs, no sensitive data in logs |
| `documentation.md` | `DOC` | Comment non-obvious code, update affected docs |
| `version-control.md` | `VCS` | Scoped changes per story, descriptive messages |

## File format
Each standard is a Markdown file with YAML frontmatter:

```yaml
---
id: STD-TST                 # STD-<AREA>; AREA is upper-case letters
kind: standard              # optional
title: Testing
version: 1
applies_to: [A4, A5, A6, A8] # subset of A4, A5, A6, A8
stack: any                  # any, or the stack the file targets
---
```

The body lists rules, one `###` heading per rule:

```markdown
### STD-TST-001 Tests for each story acceptance criterion
- level: `must`
- rule: what the code or change must satisfy.
- rationale: why the rule exists.
- check: how Code Reviewer (`A8`) verifies it.
```

- Rule IDs are `STD-<AREA>-NNN` (three digits), use the area of the file `id`,
  are unique, and are never renumbered.
- `level` is `must` or `should`. Project files may also use `off` to disable a
  rule; `off` requires a `rationale` and needs no `rule` or `check`.
- Every `must`/`should` rule has a title, `rule`, `rationale`, and `check`
  (`STD-REQ-002`). A rule that cannot be checked reliably is `should`
  (`R-STD-001`).
- `python3 tools/standards.py validate` validates the default files;
  `--project <root>` also validates the project standards.

## Project override
```yaml
# <project>/.productcoach/config.yaml
standards:
  path: docs/engineering/standards/   # default; relative to the project root
  inherit_defaults: true              # false disables all default standards
```

- A project file with the same name as a default file replaces the whole default
  file. It keeps the area of the default file (same `id`).
- A project file with a new name extends the set. It may use a new area or an
  existing one.
- A project rule with the same `STD-` ID as a default rule replaces that rule (for
  example, `testing-overrides.md` with `id: STD-TST` and a rule
  `STD-TST-003`). New project rules in a default area should use numbers from
  `100` to avoid collisions with later default rules.
- `level: off` with a `rationale` disables a rule; it is excluded from the
  effective set and reported as disabled.
- `inherit_defaults: false` uses only the project files.
- A rule ID defined twice in the project standards is an error.
- Missing config file, missing keys, or a missing project directory mean the
  defaults apply.
- The project formatter/linter and project standards take precedence over the
  defaults (`R-STD-002`).

## Effective standards
Tech Lead (`A4`) resolves `standards_effective` in Architecture design (`W4.1`)
and records it with the plan:

```bash
python3 tools/standards.py effective --project <project-root>
```

The output (JSON) lists `standards_effective` as
`{rule_id, level, source: default|project, file}`, plus the disabled rules,
replaced files, and overridden rules. Stories cite the applicable entries in
`standards_refs` (`core/schemas/story.v1.yaml`).

When no standard is effective (`none_effective: true`), `A4` records its own
technical decisions in the architecture (`technical_decisions`, IDs such as
`TD-1`), and `A8` reviews consistency against them only (`STD-REQ-006`).

## Citing rules in reviews
Every `standards_violation` rejection by `A8` cites the violated rule IDs in
`failed_criteria` (`STD-REQ-005`): `STD-<AREA>-NNN`, or `A4-decision:<decision_id>`
when no standards are effective. `tools/workflow_rules.py` rejects a
`standards_violation` feedback without one (`RF-005`).
