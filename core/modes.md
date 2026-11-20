---
id: core-modes
kind: core
title: Interaction modes
status: stub
owner_prd: PRD-product-coach-v4-interaction-modes-01
canonical_for: [modes]
---

# Interaction modes (stub)

Defined by `PRD-product-coach-v4-interaction-modes-01`. Until then, the PID
"Interaction modes" section is authoritative.

Profiles referenced by agents and workflows:
- `ask`: converse and answer without changing files.
- `plan`: analyze and produce a plan or review artifact without changing product or code files.
- `agent`: change files and run commands within a `write_scope`:
  - `docs`: PID and PRDs;
  - `tmp`: `.productcoach/tmp/` and other operational artifacts;
  - `code`: story boundaries only (in a story worktree for parallel stories);
  - `integration`: merging parallel story branches into the main working tree,
    `A4` only. The same integration activity of the Tech Lead (`A4`) includes
    managing the temporary worktrees and branches of parallel stories (creating
    the base branch `pc/<work-id>/base` and the story worktrees, removing them
    after integration) and a code commit only with a recorded
    `commit_authorization` (`PRD-product-coach-v4-audit-redirection-01`,
    `workflows/W5-implementation.md`, Git policy).

No `write_scope` allows committing code to the stakeholder's branches without a
recorded stakeholder authorization (`stakeholder_decision: commit_authorization`).
The only commit there without it is the closure commit of the Product Owner
(`A2`), which contains only the PID and the closed PRD (`core/document-model.md`,
Git policy). `code` in a parallel story includes the operational, local commit of
the finished story on its own temporary branch `pc/<work-id>/<story-id>`, inside
its worktree; that branch is never pushed and is removed after integration.

Agents switch modes autonomously; permissions and execution approvals belong to the harness.
