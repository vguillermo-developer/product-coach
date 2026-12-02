---
name: product-coach
description: Use Product Coach for this repository through its verified project-local frozen runtime, pinned per PRD.
---

# Project-local Product Coach bootstrap

This file is only a redirect, not a fork of Product Coach's prompt.
This self-hosting exception applies to **THIS repository only**. Do not export
or share this bootstrap/setup with other projects, install it in home/global
locations, or register it as an official Product Coach distribution.

1. Identify the **real project root**, the repository containing this file and
   `.productcoach/local-toolset/manage.py`. Do not treat this skill directory as
   the project root. Work documents, config, progress, and telemetry stay in the
   real project's `.productcoach/` and project document paths.
2. For an existing PRD, run `python3 -B <PROJECT>/.productcoach/local-toolset/manage.py
   check --project <PROJECT> --work-id <PRD-ID>`. For new work, first run `check`
   without work-id against ACTIVE, then `pin --project <PROJECT> --work-id <PRD-ID>`
   once its id is known. `pin` preserves an existing pin. Quote absolute paths.
3. The successful JSON result's **absolute `root`** is the ProductCoach root;
   read its original **`<root>/SKILL.md`** and follow its load order. All toolset
   references resolve from that root, never this bootstrap directory.
4. Resolve once and pass the same absolute ProductCoach root, real project root,
   and work id to **every role/subagent/context pack**, including independent
   reviewers/QA. Verify the selected pin before use. Do not substitute ACTIVE
   for an existing work pin or change an in-flight role's rules after refresh.
5. Run utilities from that snapshot with bytecode disabled. Pass the real
   project via `--project` to config/models/standards; telemetry uses `--root`
   for the real project. Use explicit real-project input/output paths for other
   utilities. Snapshot `__file__` supplies runtime resources.
6. Missing pin/install, invalid pointers, or altered/extra resources mean
   **stop and report**. No fallback to live source/global skills; no automatic
   bootstrap/repair/refresh. Reading/editing/testing repository sources as the
   product under development is distinct from executing toolset instructions.
7. Keep the current pinned workflow through all closure steps. Only after
   accepted QA/review and authoritative PRD `DONE`, follow
   `<PROJECT>/.productcoach/local-toolset/README.md` to refresh validated,
   reviewed/accepted sources for **future work**. Defer/report unrelated runtime
   WIP. Retain old releases/pins for existing parallel work. No live-sync.

This setup does not approve native adapter conformance or alter provider/security
configuration. Respect project escalation and authorization constraints.
