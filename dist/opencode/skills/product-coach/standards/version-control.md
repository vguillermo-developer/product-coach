---
id: STD-VCS
kind: standard
title: Version control
version: 1
applies_to: [A4, A5, A6, A8]
stack: any
owner_prd: PRD-product-coach-v4-engineering-standards-01
---

# Version control (`STD-VCS`)

These rules describe properties of the changes. They never authorize a commit:
the Git policy of Implementation (`W5`) and `core/modes.md` apply (no code reaches
the stakeholder's branches without a recorded stakeholder authorization; parallel
stories use only their temporary story branches).

## Rules

### STD-VCS-001 Scoped, reviewable changes per story
- level: `must`
- rule: The changes of a story are kept small, stay inside its `boundaries`, and
  contain only the work of that story.
- rationale: Scoped changes are reviewable and can be integrated or reverted
  independently.
- check: Every changed file is inside the story `boundaries`; no unrelated
  change is mixed in.

### STD-VCS-002 Descriptive messages for authorized commits
- level: `must`
- rule: When the stakeholder authorizes a commit, its message summarizes what
  changed and why, and references the PRD and story IDs.
- rationale: History is the long-term record of intent.
- check: Messages of authorized commits name the change, the reason, and the
  PRD or story IDs.

### STD-VCS-003 No generated or local artifacts in the change
- level: `must`
- rule: Build outputs, caches, local environment files, and editor settings are
  not part of the change unless the project versions them.
- rationale: Generated and local files create noise and conflicts.
- check: The diff contains no file that matches the project's ignore rules or is
  a build or cache artifact.

### STD-VCS-004 No history rewriting of shared branches
- level: `must`
- rule: The change never force-pushes or rewrites the history of the
  stakeholder's branches; temporary story branches stay local and are removed
  after integration.
- rationale: Rewriting shared history destroys other people's work.
- check: No force push or rebase of a shared branch; no temporary story branch
  remains after integration.

### STD-VCS-005 Separate mechanical changes
- level: `should`
- rule: Large mechanical changes (formatting, renames, moves) are kept apart
  from behavior changes, as their own story or clearly separated in the diff.
- rationale: Mixed diffs hide behavior changes from reviewers.
- check: Behavior changes are not buried inside a mass reformat or rename.
