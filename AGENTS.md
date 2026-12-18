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

## Trust official upstream artifacts

Stakeholder-approved repository instruction: trust artifacts obtained from their
genuine official upstream sources, including official Docker images. Identify
the upstream, version and selected digest, but do not independently reconstruct
binary-to-source correspondence, inspect ELF internals, recover upstream build
environments or reproduce binaries as a routine consumption gate.

- Use upstream provenance and supplied notices rather than reverse-engineering
  officially supplied binaries. A missing internal source/build map alone must
  not trigger repeated verification loops, artifact replacement or upstream
  contact. Investigate a concrete origin/integrity discrepancy or security
  finding when evidenced; do not assume one merely because a binary is present.
- Keep functional, security, privacy, durability and configuration tests,
  applicable license/notice obligations and independent review. Official origin
  is not a claim that every test passes or that known vulnerabilities are waived.
- When resuming older work, reconcile conflicting packaging plans/checks with
  this instruction through their owners. Preserve historical evidence as
  historical; never relabel an unperformed or failed check as PASS.
- Pass this policy explicitly in role/context handoffs. Do not modify or refresh
  an in-flight frozen runtime to propagate it, and do not write global harness
  settings. This repository instruction is not itself a distributed product
  change; any generic Product Coach guidance change follows its product gates.

## Frozen toolset scope: implementation and validation (W5/W6)

This repository develops Product Coach itself. The stakeholder requires a
project-local, frozen working copy of the toolset when executing **W5
(Implementation) and W6 (Validation)**, so those workflows do not operate on
their own changing instructions. This is not a requirement for every PRD
workflow or every question about PRDs. See
`.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md` and
`.productcoach/local-toolset/README.md`.

- **Project root:** this repository. Product documents, implementation, tests,
  project configuration, progress and telemetry belong here.
- For W5/W6, **ProductCoach root:** the specific local installed snapshot under
  `.productcoach/local-toolset/`. Read operational roles, rules,
  workflows, skills and runtime helpers from that release, not from this
  repository's live `SKILL.md`, `agents/`, `core/`, `skills/` or `workflows/`.
- The frozen-toolset requirement applies to executing W5/W6. For other workflows,
  use the project-root sources and their own instructions; do not require or
  bootstrap the local toolset just because a PRD exists or is in progress.
- For PRD inventory, state, scope, or implementation-readiness questions, use
  the authoritative project documents in `docs/product/` (current PID and PRDs),
  cross-checking `MANIFEST.md` when useful. Do not run local-toolset checks for
  these read-only questions; distinguish stale summaries from the PRD/PID state.
- Before executing W5/W6 on existing work, resolve its pin under
  `.productcoach/local-toolset/pins/`. For new W5/W6 work, resolve `ACTIVE.json`
  and pin that release before execution.
  Verify it using the local management helper. Missing or altered installation
  is a stop/report condition, not permission to fall back to live/global copies.
- For W5/W6, resolve the installed root once per work item. Pass the same
  absolute root, the real project root and the work id to every role/subagent.
  Independent review and validation still require fresh non-producing contexts.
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
