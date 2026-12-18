---
id: core-principles
kind: core
title: Guiding principles
canonical_for: [principles]
---

# Guiding principles

These principles apply to every agent, skill, and workflow. Source: `docs/product/v4/PID.md`.

- `P-01` **Single stakeholder interface**: the stakeholder only interacts with Product Coach (`A1`); no other agent talks to the stakeholder directly.
- `P-02` **Outcome over output**: requirements express user and business outcomes with verifiable acceptance criteria.
- `P-03` **Evidence first**: every relevant decision has evidence, owner, and confidence.
- `P-04` **Single source of truth**: the PID is the accepted current specification; PRDs carry pending and historical deltas, applied to the PID when they close; git holds the implementation; everything else is operational and temporary.
- `P-05` **Separation of concerns**: product definition, technical design, implementation, review, and validation are owned by different roles. A role is a responsibility, not necessarily a separate agent execution; code review and validation run in an independent context.
- `P-06` **Explicit handoffs**: every boundary between workflows uses a structured handoff with explicit accept/reject.
- `P-07` **Feedback that changes the next attempt**: a rejection is only valid if it includes actionable feedback.
- `P-08` **Bounded loops**: every loop has a limit and an escalation path (`core/limits.md`).
- `P-09` **Harness and model agnosticism**: semantics are defined once and projected into each harness; gates do not depend on host capabilities.
- `P-10` **Measure to improve**: the process observes itself and produces signals for future PRDs.
- `P-11` **Input fidelity**: never turn stakeholder gaps into requirements silently.

## Names
Agents, overlays, workflows, steps, and limits are presented as `Name (code)`,
for example Code Reviewer (`A8`) or Freshness check (`W8.3`); requirement IDs get a
short description when shown to the stakeholder (`core/naming.md`).

## Precedence
When canonical sources conflict, use the highest-precedence source and surface the conflict before continuing:
1. Explicit stakeholder instruction in the current turn (within `core/invariants.md`).
2. `core/invariants.md` (hard stops).
3. Other `core/*` files and `core/schemas/*`.
4. Workflow definitions (`workflows/*`).
5. Agent definitions (`agents/*`).
6. Skill instructions (`skills/*`).
7. Approved project behavior memory (`core/operational-artifacts.md`).
8. General heuristics.
