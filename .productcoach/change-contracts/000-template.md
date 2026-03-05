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

## Trazabilidad git
- `expected_commit_pattern`:
  - `CC:<change_contract_id>`
  - `PID:<pid_baseline_ref>`
- `planned_files`:

## QA plan
- `pid_requirements_to_validate`:
- `test_cases`:
- `evidence_expected`:

## Decision log
- `user_approval`: `pending | approved | rejected`
- `approval_notes`:
- `qa_result`: `pending | pass | fail`
- `close_decision`: `pending | close | reopen`
