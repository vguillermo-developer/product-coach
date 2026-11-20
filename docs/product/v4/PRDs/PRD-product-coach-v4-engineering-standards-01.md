# PRD - Product Coach v4 Engineering Standards (01)

## Metadata
- id: `PRD-product-coach-v4-engineering-standards-01`
- slug: `product-coach-v4-engineering-standards`
- sequence: `01`
- state: `DONE` (`READY -> QA -> DONE` on 2026-11-20; `acceptance_basis=delegated`)
- implementation go-ahead: granted by the stakeholder (`2026-11-20`)
- owner: `product-coach`
- date: `2026-11-19`
- pid_ref: `docs/product/v4/PID.md@ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd` (replaces `pid_baseline_from`/`pid_baseline_to`)
- historical (pre-`pid_ref` metadata, kept for reference): pid_baseline_from `docs/product/v4/PID.md@2026-11-19-ready`; pid_baseline_to `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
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

## PID changes
none

## Freshness check record
- `2026-11-20` Technical Design & Planning (`W4.6`), before implementation
  (`python3 tools/pid_freshness.py check`): `pid_ref`
  `ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd`; current PID commit
  `ffdc64fb78e1db0d4cf295559c55f1c5e5b01edd`; `pid_changed: false`,
  `pid_worktree_dirty: false`; result `fresh` (PID changes `none`, 0
  operations); semantic check not required.

## Implementation record
Implemented on `2026-11-20` (Implementation (`W5`)) by a single agent that
emulated the roster sequentially (`sequential_pack`, bootstrap): independence of
the Code Reviewer (`A8`) review and the QA Engineer (`A6`) validation was
`not_achieved` for this run and is left to the coordinator. No code was
committed.

### Summary
- `STD-REQ-001`/`STD-REQ-002`: 11 default stack-agnostic standard files under
  `standards/` (56 rules, 4 to 6 per file), each with frontmatter `id`
  (`STD-<AREA>`), `title`, `version`, `applies_to`, `stack: any`, and rules
  `STD-<AREA>-NNN` with `level`, `rule`, `rationale`, and `check`.
  `standards/README.md` documents the format, the project override, the
  effective standards, and rule citation in reviews.
- `STD-REQ-003`: `tools/standards.py` (stdlib, reuses `tools/yaml_subset.py`,
  JSON output): `validate [--root] [--project]` checks the default set and the
  project standards; `effective [--root] [--project]` resolves
  `standards_effective` (`{rule_id, level, source, file}`) from
  `.productcoach/config.yaml` (`standards.path`, `standards.inherit_defaults`)
  and reports disabled rules, replaced files, and overridden rules.
- `STD-REQ-004`: Tech Lead (`A4`) resolves `standards_effective` with
  `tools/standards.py effective` in Architecture design (`W4.1`) in every run
  and stores it with the plan (`W4.5`); stories cite rule IDs in
  `standards_refs` (`story.v1` pattern and rule `ST-006`, `check_plan(...,
  standards_effective=...)`).
- `STD-REQ-005`: rule `RF-005` in `rejection_feedback.v1` and
  `tools/workflow_rules.py`: a `standards_violation` needs at least one
  `failed_criteria` item `STD-<AREA>-NNN` or `A4-decision:<decision_id>`;
  otherwise the rejection is invalid (`handoff_incomplete` in walkthroughs).
- `STD-REQ-006`: with no effective standards, `A4` records technical decisions
  with a `decision_id` and Code Reviewer (`A8`) cites them as
  `A4-decision:<decision_id>`; `W4`/`W5` complete unchanged.
- `tools/check_layout.py` validates the 11 default files (AC-STD-001).

### Files
- Standards: `standards/README.md` and the 11 files `standards/*.md`.
- Tools: `tools/standards.py` (new), `tools/check_layout.py`
  (`check_standards`), `tools/workflow_rules.py` (`RF-005`, `ST-006`).
- Core: `core/schemas/rejection_feedback.v1.yaml` (`RF-005`, example IDs),
  `core/schemas/story.v1.yaml` (`standards_refs` pattern, `ST-006`),
  `core/schemas/project_config.v1.yaml` (field descriptions and precedence
  rule).
- Agents, skills, workflows: `agents/tech-lead.md`, `agents/code-reviewer.md`
  (bodies only, no frontmatter change), `skills/design-architecture/SKILL.md`,
  `skills/decompose-stories/SKILL.md`, `skills/review-code/SKILL.md`,
  `workflows/W4-technical-design-planning.md` (Sequencing).
- Tests: `tests/standards/` (`test_standards.py`, fixtures `override`,
  `no-inherit`, `no-standards`, `no-config`, `invalid`); walkthrough fixtures
  `W8-review-loop.json` and `limit-reached-without-repetition.json` now cite
  `STD-STY-002`/`STD-ERR-002` instead of the old `std:` placeholders.
- `MANIFEST.md` (layout and tool descriptions).

### Decisions
- `D-1` Rule format: one `### STD-<AREA>-NNN <title>` heading per rule followed
  by `- level:`, `- rule:`, `- rationale:`, `- check:` bullets (continuation
  lines indented). `rule` is required for `must`/`should` in addition to the
  rationale and check, so every rule states what is verified.
- `D-2` `level: off` is accepted only in project files and needs only a
  rationale; default files use `must`/`should`. Disabled rules are excluded from
  `standards_effective` and reported in `disabled`.
- `D-3` Rule IDs must match the area of their file. A rule-level override
  therefore lives in a new-name project file with the same area (for example
  `security-overrides.md` with `id: STD-SEC`). A same-name project file
  replaces the whole default file and must keep its area. A rule ID defined
  twice in the project standards is an error. New project rules in a default
  area are recommended to start at `100`.
- `D-4` `standards.path` must be relative and inside the project; a missing
  config, missing keys, or a missing project directory mean defaults only;
  `inherit_defaults: false` without a project directory gives
  `none_effective: true`. `effective` without `--project` returns the defaults.
- `D-5` `RF-005` requires at least one rule ID (or `A4-decision:` reference)
  in `failed_criteria`, not every item, so acceptance criteria may be cited
  together with the rule. The A4 decision reference format is
  `A4-decision:<decision_id>` (for example `A4-decision:TD-1`).
- `D-6` `version-control.md` states properties of the changes (scoped per
  story, descriptive messages for commits the stakeholder authorizes, no
  generated artifacts, no history rewriting, separate mechanical changes); it
  never tells an agent to commit, consistent with the `W5` Git policy and
  `core/modes.md`.
- `D-7` `applies_to` values are limited to `A4`, `A5`, `A7`, `A8` as in the PRD
  format.

### Test results
- `python3 tools/check_layout.py`: OK (2656 checks).
- `python3 tools/build_adapters.py --check`: OK.
- `python3 -m unittest discover -s tests -t .`: 162 tests OK (19 new in
  `tests/standards/test_standards.py`): `AC-STD-001`
  (`DefaultStandardsTest`), `AC-STD-002` (`EffectiveStandardsTest`: same-name
  replacement, new file, rule-level override, `level: off`,
  `inherit_defaults: false`, missing config), `AC-STD-003`
  (`ReviewCitationTest`: feedback and walkthrough with and without the rule
  ID), `AC-STD-004` (`NoStandardsTest`: `none_effective`, plan with empty
  `standards_refs`, review against `A4-decision:TD-1`, W4 -> W5 -> W6
  walkthrough completes).

## Closure record (2026-11-20)
- Code Reviewer (`A8`), independent subagent: 1 finding, fixed by the
  coordinator: `STD-ARC-002` required decision alternatives, but the
  `design-architecture` output contract had no `alternatives` field (added).
- QA Engineer (`A6`): `check_layout.py` OK, `build_adapters.py --check` OK,
  162 unit tests OK; AC-STD-001..004 covered by `tests/standards/`.
- Review & Acceptance (`W7.1`): delegated by the stakeholder ("continue
  implementing", 2026-11-20). `W7.2` freshness `fresh`; `PID changes: none`.
  `QA -> DONE`.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-engineering-standards-01`
