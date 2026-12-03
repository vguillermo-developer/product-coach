---
name: implement-story
description: Implement one technical story within its declared boundaries, with task discipline, reconciliation, and handoff to code review.
kind: skill
status: migrated
used_by: [A5, A6]
loads: [core/limits.md, core/schemas/story.v1.yaml, core/delivery.md]
migrated_from:
  - internal-skills/implementar-prd/SKILL.md
  - internal-skills/implementar-prd/references/memory-protocol.md
  - references/prompt-presets.md#prd-implement-ready-standard
  - references/policies/delivery-governance.md#implementation-handoff
---

# Implement Story

## Purpose
Implement exactly one story from the `W4` plan (`W5`, `W8.4`), keeping awareness of the whole plan, strict boundary discipline, and traceability to requirements.

## Inputs
- The story file (`story.v1`), the execution plan, the architecture, and `standards_effective`.
- `rejection_feedback` from `A8` (`W5`) or from validation (`W6 -> W5`) when this is a retry.

## Preconditions (stop and escalate to `A4` if any fails)
- A stakeholder go-ahead or a recorded per-PRD pre-authorization exists (`core/invariants.md` "Implementation confirmation").
- The stories in `depends_on` are done.
- If the story adds or updates a dependency, its dependency evaluation is closed; `adopt-third-party` has `unanimity_result=pass` and a stable-version path (`skills/evaluate-dependency`).
- Visual story (`A6`): `ui_review_pack_ref`, `ui_acceptance_criteria`, and `review_verdict=ui-ready-for-visual-implementation` are present.

## Procedure
1. Plan locally in `plan` mode before touching code. The local plan is mandatory when the plan marks the story as parallel or handed off; optional otherwise.
2. Restate the story boundary (`in-scope`, `out-of-scope`, dependencies, done criteria) and the remaining-plan context.
3. Switch to `agent` mode with `write_scope=code`, limited to the story `boundaries`. A sequential story works in the main working tree; a parallel story works only in its own worktree (`story.v1` `worktree`, branch `pc/<work-id>/<story-id>`), created by `A4`.
4. Execute only the current story. Log future-scope work as deferred items (parking lot) instead of implementing it opportunistically.
5. If the story requires crossing into another story's scope, or a shared foundation is discovered, stop, explain, and ask `A4` to replan. A blocker exception proceeds only once approved through replan.
6. Report hotspot collisions with parallel implementers to `A4` (`MAX_HOTSPOT_COLLISIONS`). An integration conflict returned by `A4` with `rejection_feedback` is resolved in your story code; it counts as a collision.
7. Cover each story acceptance criterion with tests per `standards_effective`.
8. When the change alters implemented behavior, produce a compatibility/transition assessment.
9. Run post-story reconciliation and emit the status block. Parallel story: commit the finished story in its worktree on its temporary branch `pc/<work-id>/<story-id>` (`git add -A && git commit`), and again after every fix; `A4` integrates only committed work and cannot remove a worktree with uncommitted work. This commit on the temporary branch is operational and local: never push that branch, never merge it yourself, and never touch the main working tree or its index.
10. Hand off to `A8` for review (`handoff.v1`). For a visual story, also provide screenshot or equivalent evidence for the post-implementation review (`skills/review-ui-ux`).
11. On rejection, address the `rejection_feedback` and declare `change_rationale` on the retry. Retries follow `MAX_REVIEW_CYCLES` / `MAX_QA_FIX_CYCLES` and the repeated-failure rule in `core/limits.md`.
    Return to the assigned persistent reviewer with the fix delta and evidence refs, not another full context packet. Run selected checks by impact, reusing only complete evidence bound to current source/requirements/environment. Do not repeat completed suites merely after interruption.
12. Fixes after validation stay within PRD scope and preserve its intent. If a fix reveals new scope or changed intent, stop and escalate to `A4` for PO/TL disposition through A1; only an exact authorized bounded standard amendment may use the exception in `core/delivery.md`.

## Outputs
- Code changes inside the story boundaries.
- Status block (single definition, referenced by agents): `current_story` (story id), `boundary`, `deferred_items`, `cross_story_exceptions`, `reconciliation_notes`.
- Requirement-to-change traceability and impacted files.
- Compatibility/transition assessment when applicable: `compatibility_impact`, `transition_required`, `before -> after`, regression risks, mitigations.
- PID-impacting notes for `A2` when implementation reveals them.
- `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` passed through when already planned or constrained.

## Guardrails
- Questions escalate to `A4` (then `A2 -> A1`); never to the stakeholder directly (`FR-028`).
- Follow the resolved joint plan. Local code conventions can be adapted; undecided product behavior, essential interfaces or architecture must be escalated, not invented. A correction cannot silently extend story/PRD scope; use the dispositions of `core/delivery.md`. Preserve blocked-story and original-loop links when implementing distinct unblocking work.
- If the harness blocks an action, stop it, record it, and escalate; never retry through another tool to bypass the block.
- Decision reversals require `decision-supersedes` metadata; without it, keep the prior decision and escalate (`core/invariants.md`).
- Do not launch automated browser/E2E validation (`core/invariants.md`).
- Do not set PRD states; `READY -> QA` is the `W5` gate.
- Never commit to the stakeholder's branches; implemented code stays uncommitted in the main working tree (`core/document-model.md`, Git policy). The only commits allowed are those of a parallel story on its own temporary branch `pc/<work-id>/<story-id>`, inside its worktree.
- Shared non-git resources (databases, ports, external services) are used only as declared in the plan; a parallel story never uses one that another running story declares.
- Project behavior memory only with explicit stakeholder approval (`core/operational-artifacts.md`).
