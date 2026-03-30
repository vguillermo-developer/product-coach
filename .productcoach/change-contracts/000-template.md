# Change Contract Template (`lite`)

## Metadata
- `change_contract_id`: `CC-YYYY-MM-DD-<slug>-01`
- `status`: `DRAFT | APPROVED | IMPLEMENTED | QA-VALIDATED | CLOSED`
- `owner`: `product-coach`
- `fecha`: `YYYY-MM-DD`
- `pid_baseline_ref`: `path/to/PID.md@revision`
- `execution_mode`: `lite`
- `complexity_score_R`: `0..4`
- `full_trigger_check`: `none | <trigger-list>`
- `brief_completeness_score`: `0.00..1.00` (`>=0.85` required for approval)
- `scope_freeze_status`: `draft | frozen`
- `scope_expansion_count`: `0..2` (`2` reached -> evaluate `full` escalation)
- `missing_core_fields`: `[]`
- `dependency_scope`: `none | evaluate | adopt | update-existing`

## Contexto y objetivo
- `problem_statement`:
- `business_outcome_expected`:
- `user_outcome_expected`:
- `constraints_non_goals`:

## Alcance
- `in_scope`:
- `out_of_scope`:
- `affected_areas`:
- `ux_impact_assessment`: `yes | no | unknown`

## Criterios de aceptacion
- `AC-01`:
- `AC-02`:
- `AC-03`:

## Validacion triada (`lite`)
- `po_review`: `pending | approve | reject`
- `po_notes`:
- `ux_review`: `pending | approve | reject | n/a`
- `ux_notes`:
- `tech_lead_review`: `pending | approve | reject`
- `tech_lead_notes`:
- `review_iteration_count`: `0..3`
- `triad_gate_result`: `pending | approved | needs-refine`

## Riesgos y tradeoffs
- `accepted_risks`:
- `tradeoffs`:
- `rollback_plan`:

## Plan tecnico minimo
- `task_list`:
- `dependencies`:
- `code_review_owner`: `Tech Lead`

## Build-vs-buy (cuando aplique)
- `library_evaluation_gate`: `not-applicable | opened | closed`
- `gateway_rationale`:
- `framework_target_ref`:
- `runtime_target_ref`:
- `framework_native_option`:
- `version_compatibility_assessment`:
- `candidate_name`:
- `official_source_ref`:
- `official_repository_ref`:
- `official_registry_ref`:
- `latest_stable_version_ref`:
- `documentation_assessment`:
- `community_signal`:
- `license_assessment`:
- `origin_trust_assessment`:
- `security_review_summary`:
- `decision`: `use-framework-native | adopt-third-party | build-in-house | continue-search | not-applicable`
- `framework_rationale`:
- `adoption_rationale`:
- `build_rationale`:
- `search_next_step`:
- `discard_reason`:
- `residual_risks`:
- `committee_vote`:
  - `proposer_engineer_role`:
  - `proposer_engineer_vote`: `pass | fail | n/a`
  - `proposer_engineer_rationale`:
  - `tech_lead_vote`: `pass | fail | n/a`
  - `tech_lead_rationale`:
  - `qa_security_engineer_vote`: `pass | fail | n/a`
  - `qa_security_engineer_rationale`:
  - `unanimity_result`: `pass | fail | n/a`

## Trazabilidad git
- `expected_commit_pattern`:
  - `CC:<change_contract_id>`
  - `PID:<pid_baseline_ref>`
- `planned_files`:

## QA plan
- `qa_validation_mode`: `manual-user-validation | targeted-non-e2e | automated-e2e | mixed`
- `e2e_validation_status`: `ask-user | approved | declined | not-applicable`
- `manual_validation_owner`: `user | qa | shared | n/a`
- `manual_validation_notes`:
- `pid_requirements_to_validate`:
- `test_cases`:
- `manual_checks_pending`:
- `evidence_expected`:

## Decision log
- `user_approval`: `pending | approved | rejected`
- `approval_notes`:
- `qa_result`: `pending | pass | fail`
- `close_decision`: `pending | close | reopen`
