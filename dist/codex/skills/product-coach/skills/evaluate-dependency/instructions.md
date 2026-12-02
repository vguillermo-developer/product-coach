---
name: evaluate-dependency
description: Run the dependency evaluation gate in W4 when a solution may introduce or update a third-party code dependency, and record a closed decision.
kind: skill
status: migrated
used_by: [A4, proposer_engineer, qa_security]
loads: [core/schemas/vote.v1.yaml]
migrated_from:
  - references/policies/runtime-gates.md#dependency-build-vs-buy-gate
  - internal-skills/definir-prd/references/pid-prd-standard.md#build-vs-buy-minimum
  - internal-skills/definir-prd/SKILL.md
  - internal-skills/implementar-prd/SKILL.md
  - references/agent-catalog.yaml#overlays.proposer_engineer
  - references/agent-catalog.yaml#overlays.qa_security
---

# Evaluate Dependency

## Purpose
Decide, with primary evidence, whether a capability uses a framework-native option, a third-party package, or in-house code.
This is the `dependency-evaluation-gate`: an internal step of `W4` (and of `W8.2` for increments) owned by `A4` (`FR-012`). Any solution that may add or update a third-party code dependency needs a closed evaluation before implementation (`core/invariants.md` "Dependencies").

## When to open the gate
- Only for third-party code dependencies, when the work points to a commodity capability, a known protocol or format, a security-sensitive surface, a compatibility-heavy integration, an edge-case-heavy implementation, or a likely dependency decision.
- Skipping is allowed for domain-specific or differentiating capabilities, with a recorded justification (`decision=not-applicable`).
- In `W8` (Increment), a new or updated dependency is allowed: the gate runs in Simplified readiness (`W8.2`) with the same participants, before the stakeholder OK.

## Participants
- `A4` owns the gate and the final decision.
- `proposer_engineer` (overlay over `A5`/`A7`): proposes and justifies candidates. Focus: tradeoff, candidate viability, implementation cost, integration risk. Must check: framework-native option first, official sources, compatibility, maintenance burden. Must not recommend from popularity alone. Outputs: `candidate_rationale`, `dependency_evaluation_input`, `proposer_vote_rationale`.
- `qa_security` (overlay over `A6`): reviews security and trust. Focus: dependency security, origin trust, vulnerability posture, visible license risk. Must check: official source consistency, known vulnerabilities, release-channel stability, visible license constraints. Must not approve unmitigated dependency risk. Outputs: `security_review_summary`, `qa_security_vote_rationale`.
- Both overlays escalate to `A4`.

## Procedure
1. Evaluate framework-native or first-party options of the current framework/runtime before any third-party candidate.
2. Collect primary evidence: official documentation, official repository, official registry or package page, visible maintainer and release information. Community signal is secondary evidence only.
3. Reject prerelease or development versions, suspicious origin, clearly insufficient documentation, active unmitigated vulnerabilities, and visibly incompatible licenses, unless the stakeholder explicitly overrides the risk (collected by `A1` through the escalation chain).
4. Record one closed decision: `use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search`, or `not-applicable`.
5. `adopt-third-party` requires a unanimous `committee_vote` (`vote.v1`) of `proposer_engineer`, `A4`, and `qa_security` (`unanimity_result=pass`) and a stable-version path.
6. Attach the block to the `W4` plan; it is referenced by the stories that add the dependency and added to the PRD per `core/document-model.md`.

## Outputs
`dependency_evaluation` block with at least:
- `dependency_evaluation_gate` (opened | skipped, with justification), `decision`;
- `framework_target_ref`, `runtime_target_ref`, `version_compatibility_assessment`;
- per candidate: `candidate_name`, `official_source_ref`, `official_repository_ref` and `official_registry_ref` when available, `latest_stable_version_ref` when applicable, `documentation_assessment`, `community_signal` (secondary), `license_assessment` when visible, `origin_trust_assessment`, `discard_reason` when rejected;
- `security_review_summary`;
- the rationale matching the decision: `framework_rationale`, `adoption_rationale`, `build_rationale`, or `search_next_step`;
- `committee_vote` when `decision=adopt-third-party`.

## Guardrails
- No positive adoption based on popularity alone.
- Do not leave the decision implicit; a reversal follows `decision-supersedes` (`core/invariants.md`).
- Analysis only (`plan` mode); no code changes.
