# Working on Product Coach

**Repository-local self-hosting exception only.** These instructions apply when
developing this Product Coach repository. They are not Product Coach product
behavior: do not copy/export this file, the local bootstrap or
`.productcoach/local-toolset/` into distributed toolsets or other projects.
All installation/update writes stay inside this repository. Never install this
working copy in the user's home, global harness directories, another project or
an official product-release location.

## Self-development is not product behavior

This repository intentionally uses Product Coach to develop and test Product
Coach itself. That is a repository-local working and testing exception, not the
normal use case for projects consuming the tool.

- Keep the **product being developed**, the **installed toolset operating on
  this repository**, and the **consumer project's own artifacts** distinct.
- Do not turn self-development needs, local workarounds, bootstrap machinery or
  test arrangements into generic product requirements or distributed behavior.
  Consumers must not be required to develop Product Coach or reproduce this
  repository's self-hosting setup.
- Self-hosting findings can inform product improvements, but a general product
  change needs its own justification for intended consumer use and the normal
  definition, review and acceptance gates. Local convenience is not sufficient.
- Product Coach's installation/integration scope concerns its own package.
  Skills, agents or tools developed within a consumer project belong to that
  project; their provisioning or lifecycle is not implicitly Product Coach's
  responsibility.

Apply this distinction across all work in this repository, not only a particular
PRD, harness or development session.

## Use the installed toolset, not its live sources

This repository develops Product Coach itself. The stakeholder explicitly requires
a project-local, frozen working copy of the toolset while a PRD is in progress.
See `.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md` and
`.productcoach/local-toolset/README.md`.

- **Project root:** this repository. Product documents, implementation, tests,
  project configuration, progress and telemetry belong here.
- **ProductCoach root:** a specific local installed snapshot under
  `.productcoach/local-toolset/`. Read operational roles, rules,
  workflows, skills and runtime helpers from that release, not from this
  repository's live `SKILL.md`, `agents/`, `core/`, `skills/` or `workflows/`.
- For existing work, resolve its pin under `.productcoach/local-toolset/pins/`.
  For new work, resolve `ACTIVE.json` and pin that release before execution.
  Verify it using the local management helper. Missing or altered installation
  is a stop/report condition, not permission to fall back to live/global copies.
- Resolve the installed root once per work item. Pass the same absolute root,
  the real project root and the work id to every role/subagent. Independent
  review and validation still require fresh non-producing contexts.
- Run runtime utilities from the installed root with explicit real-project
  arguments as documented by each utility. Keep their operational outputs in
  this project's `.productcoach/`, never inside the installed release.
- Live sources can be read, edited and tested as the **product under development**.
  Developer build/test commands intentionally use live code. Do not treat live
  prompt changes as new operating instructions for the current work.
- Keep installed releases unchanged. Do not live-sync, use source symlinks,
  refresh after each edit, or replace the instructions of in-flight agents.
  These are workflow rules, not an OS sandbox or permission boundary.

## Refresh only at accepted PRD closure

After the PRD's required review/validation and stakeholder acceptance, its
authoritative state is `DONE`, and closure steps have completed:

1. Verify that the runtime sources being promoted are the reviewed, accepted
   result. Do not include unrelated in-progress runtime changes; defer refresh
   and report the reason if a coherent accepted source cannot be selected.
2. Use the local helper's documented `refresh` command with the closed PRD.
   Build and validate a separate release before changing `ACTIVE.json`; retain
   the previous installation if anything fails.
3. Verify the new installation and report its identity. New work uses it;
   existing work and parallel roles retain their previous pinned release.

This is an agent-executed closure step, not a background watcher or git hook.
Refreshing is not acceptance, release publication, permission to commit, or a
waiver of an unresolved review. Preserve user changes and existing provider,
credential, permission and harness settings.
Local snapshots are not official releases. Never register or promote unfinished
product builds globally; this setup does not change how Product Coach is
installed or used in other projects.
