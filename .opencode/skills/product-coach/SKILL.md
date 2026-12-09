---
name: product-coach
description: Use the repository sources for Product Coach work; use its verified project-local frozen runtime only for W5/W6 execution.
---

# Project-local Product Coach routing

This file routes work in **THIS repository only**; it is not a fork of Product
Coach's prompt. Do not export or share this bootstrap/setup with other projects,
install it in home/global locations, or register it as an official distribution.

1. Identify the **real project root**: the repository containing this file.
   Work documents, config, progress, and telemetry stay in that project.
2. For read-only questions (including PRD inventory, state, and readiness), read
   the canonical project documents under `docs/product/` and cross-check
   `MANIFEST.md` as needed. Do not require or invoke `.productcoach/local-toolset/`
   for these questions.
3. Use the project-local frozen runtime only when executing **W5 (Implementation)
   or W6 (Validation)**. For that work, verify the existing PRD pin with
   `python3 -B <PROJECT>/.productcoach/local-toolset/manage.py check --project
   <PROJECT> --work-id <PRD-ID>`. For new work, check ACTIVE first and pin the
   release once the work id is known. `pin` preserves an existing pin. Quote
   absolute paths.
4. The successful JSON result's **absolute `root`** is the ProductCoach root;
   read its original **`<root>/SKILL.md`** and follow its load order. Resolve
   that root once and pass it, the real project root, and work id to every W5/W6
   role/subagent/context pack, including independent reviewers/QA.
5. Run W5/W6 runtime utilities from that snapshot with bytecode disabled and
   explicit real-project arguments/paths. Keep operational outputs in the
   project's `.productcoach/`, never inside the installed release.
6. Missing pins/install, invalid pointers, or altered/extra resources are a
   stop/report condition **for W5/W6 execution**; do not fall back to live/global
   instructions for those workflows. No automatic bootstrap/repair/refresh.
   Reading/editing/testing repository sources as the product under development
   remains distinct from using the installed runtime.
7. Keep the current pinned snapshot throughout its W5/W6 work and closure.
   Only after required QA/review, stakeholder acceptance and authoritative PRD
   `DONE`, follow `<PROJECT>/.productcoach/local-toolset/README.md` to validate
   accepted sources and refresh for future work. Defer unrelated runtime WIP;
   retain old releases/pins for existing parallel work. No live-sync.

This setup does not approve native adapter conformance or alter provider/security
configuration. Respect project escalation and authorization constraints.
