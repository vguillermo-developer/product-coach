---
name: check-pid-freshness
description: Check that a PRD pinned to a PID commit (pid_ref) still applies to the current PID - mechanical and semantic checks with result fresh, rebased, or conflict - before implementation and at closure.
kind: skill
status: ready
owner_prd: PRD-product-coach-increment-01
used_by: [A2]
loads: [core/document-model.md]
---

# Check PID Freshness

## Purpose
A PRD written against the PID records `pid_ref` (`<PID path>@<hash of the last
commit that touched the PID>`) and a `PID changes` table. Before its PID changes
are relied on, the Product Owner (`A2`) confirms that they still apply to the
current PID. The check runs:
- before implementation (`W8.3`) and at closure (`W8.6`) for increment PRDs;
- on the standard path too: the skill is shared, and
  `PRD-product-coach-v4-audit-redirection-01` adopts it for every PRD with
  `pid_ref`.

## Inputs
- The PRD: `pid_ref`, `pid_ref_history`, and the `PID changes` table
  (`| Op | Target | Before | After |`, `core/document-model.md`).
- The PID git history. The PID at `pid_ref` is read with `git show <hash>:<path>`.

## Procedure
1. Run `python3 tools/pid_freshness.py check <prd.md>`. It compares `pid_ref` with
   the last commit that touched the PID and runs the mechanical check against the
   PID at that commit:
   - each `MODIFY`/`REMOVE` of an item with an ID quotes its `before` literally
     (`"..."`), and that text is still present in the PID (whitespace
     normalized); a `before` that is not a literal quote fails
     (`literal_before_required`);
   - each `ADD` target does not exist yet; provisional IDs (`FR-NEW-1`) always
     pass;
   - section-level operations with a summarized `before` are left to the semantic
     check.
2. When the PID changed since `pid_ref` and the mechanical check passes
   (`semantic_check: required`), run the semantic check: read the PID changes made
   after `pid_ref` (`git log -p <pid_ref>..HEAD -- <PID>`) and confirm that no
   `after` contradicts them. Record the rationale. A contradiction is a
   `conflict`.
3. Decide the result:
   - `fresh`: no PID commit since `pid_ref`;
   - `rebased`: the PID changed, and every operation passes both checks. Update
     `pid_ref` to the current PID commit and append the previous ref to
     `pid_ref_history`;
   - `conflict`: any operation fails a check.
4. Write the run to the PRD freshness check record (format below).
5. Report the result to the workflow. A `conflict` stops the step: the PRD
   returns to Definition (`W8.1`), `READY -> DRAFT` before implementation or
   `QA -> DRAFT` at closure (the implemented code is kept).

## Closure support (`W8.6`)
- Record the PID commit used by the closure check. Before the closure commit, if
  the last PID commit changed, run the check again.
- `python3 tools/pid_freshness.py status <prd.md>` reports, per operation, whether
  its `after` is already in the PID working tree (`applied`), still `pending`, or
  `unknown` (summarized text: `A2` decides). Use it to resume an interrupted
  closure without applying an operation twice.

## Freshness check record (in the PRD)
One entry per run:
- `<date>` `<step>` (`W8.3` | `W8.6` | standard-path step): `pid_ref`
  `<hash>`; current PID commit `<hash>`; result `fresh` | `rebased` | `conflict`;
  semantic check rationale when `rebased`; failing operations (index, target,
  reason) when `conflict`.

## Outputs
- Result (`fresh` | `rebased` | `conflict`) and the record entry.
- Updated `pid_ref` and `pid_ref_history` when `rebased`.
- Failing operations, as `rejection_feedback` input, when `conflict`.

## Guardrails
- Never edit the PID in this skill; PID changes are applied by
  `skills/maintain-pid` at closure.
- The tool is deterministic and does not judge meaning; the semantic check is
  `A2`'s judgement and always has a recorded rationale.
- Write only product documentation (`agent` mode, `write_scope=docs`).
