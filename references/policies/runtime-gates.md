# Runtime Gates Policy

## Interactive Mode
- Runtime mode for the current stable release is `interactive` only.
- `automatic` mode is out of scope and must not be activated or routed.
- If user requests `automatic`, block activation and indicate that it requires a dedicated future PID/PRD.

## Anti-Hallucination
- Work in evidence-first mode.
- Do not classify or route without concrete evidence from docs/code/context.
- Do not infer critical unknowns silently.
- If classification/routing confidence is below `0.8`, ask clarifying questions first.
- If no clarification is required, state why the available evidence made the decision safe.

## Visual Slice
- Detect `visual_slice` whenever the change affects any user-visible surface or user interaction.
- Split mixed changes into `visual_slice` and `non_visual_slice`.
- Route every `visual_slice` through `internal-skills/analizar-ui-ux/SKILL.md` before PRD, Change Contract, or implementation handoff.
- Require `post-implementation-review` from `analizar-ui-ux` before QA for every implemented `visual_slice`.
- `UX` cannot be `n/a` for a `visual_slice`.
- Treat post-implementation review as a visual-readiness gate, not as implicit authorization for automated browser/E2E testing.

## Automated Browser/E2E Validation
- Do not launch Playwright or equivalent automated browser/E2E validation by default.
- Ask the user before automated browser/E2E validation unless explicit approval is already recorded.
- If the user declines automated browser/E2E validation, keep QA on the agreed non-E2E path and record `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner`.

## Dependency / Build-Vs-Buy Gate
- Open `library-evaluation-gate` when the task points to a commodity capability, known protocol/format, security-sensitive surface, compatibility-heavy integration, edge-case-heavy implementation, or likely third-party dependency decision.
- Before looking at third-party candidates, evaluate whether the current framework/runtime already provides a sufficient framework-native or first-party option.
- Allowed decisions: `use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search`, `not-applicable`.
- Prefer primary evidence: official documentation, official repository, official registry/package page, visible maintainer/release information.
- Community signal is secondary only.
- Reject prerelease/development adoption paths, suspicious origin, insufficient documentation, active unmitigated security issues, or visible incompatible license constraints unless the user explicitly overrides the risk.
- Positive `adopt-third-party` requires unanimous `committee_vote` from `proposer_engineer`, `Tech Lead`, and `QA-Security Engineer`.
