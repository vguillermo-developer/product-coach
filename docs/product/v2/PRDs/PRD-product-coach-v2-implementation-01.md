# PRD - Product Coach v2 Implementation (01)

## Metadata
- id: `PRD-product-coach-v2-implementation-01`
- slug: `product-coach-v2-implementation`
- sequence: `01`
- estado: `DONE`
- owner: `product-coach`
- fecha: `2026-02-28`
- pid_baseline_from: `docs/product/v2/PID.md@2026-02-27`
- pid_baseline_to: `docs/product/v2/PID.md@2026-03-03`
- coverage_delta: `total` (aplica a todo el skillset de `product-coach`)

## Resumen
Implementar en el comportamiento real del skillset `product-coach` el modelo v2 definido en el PID:
- separacion semantica `PID` (baseline canonico) vs `PRD` (transicion),
- estrategia hibrida `lite/full`:
  - `lite` con `Change Contract` para cambios de bajo riesgo,
  - `full` con `PRD` completo para cambios complejos/estructurales,
- matriz de interaccion por fase,
- comite de readiness con unanimidad,
- planner mode dual-layer interoperable,
- uso de `.productcoach` para artefactos operativos y limpieza por `PRD:DONE`,
- QA orientado a cobertura de requisitos PID,
- cierre `DONE` solo por decision explicita de usuario.

## Objetivo de cambio
Que el skill no solo documente estas reglas, sino que las aplique consistentemente al clasificar, planificar, implementar, validar y cerrar cambios.

## Alcance incluido
- Actualizacion de `SKILL.md` (entrypoint) para reflejar reglas operativas v2 completas.
- Actualizacion de referencias de orquestacion y presets para que la ejecucion respete:
  - semantica de estado,
  - gates de comite/planner/QA/cierre,
  - trazabilidad PID->PRD->QA,
  - limpieza `.productcoach` al cierre.
- Incorporacion del flujo `Change Contract` como alternativa a PRD completo en cambios `lite`.
- Eliminacion operativa de `modo automatico` en runtime v2 (`SKILL.md`, playbook y presets).
- Instrumentacion de telemetria de tokens por fase/item con reporte de sobrecoste.
- Definicion de contratos operativos reutilizables (handoff/planner/qa/cleanup) en referencias.
- Validacion en escenarios de flujo:
  - `interactive` con via `lite`,
  - `interactive` con via `full`.

## Alcance excluido
- Cambios de tipo de documento (`PID` y `PRD` se mantienen).
- Cambios de estados canónicos del PRD.
- Evolucion/habilitacion de `modo automatico` (fuera de scope de v2).
- Introduccion de una via intermedia (`mid`) entre `lite` y `full` (diferida a iteracion posterior).
- Automatizaciones externas al skill (CI/CD, bots externos, etc.).

## Estado actual (gap)
- No hay gaps abiertos: implementacion aplicada y QA completada en `pass`.

## Casos de uso cubiertos
- `UC-001..UC-008` del PID v2 (cobertura objetivo: `covered` al cerrar este PRD).

## Requisitos del PRD (implementables)

### Bloque A - Cohesion PID vs PRD
- `PR-001` El skill debe tratar `PID-state` como madurez de baseline y `PRD-state` como ciclo de cambio.
- `PR-002` Todo flujo PRD debe exigir `pid_baseline_from`, `pid_baseline_to`, `coverage_delta`.
- `PR-003` No permitir cierre a `DONE` sin reconciliacion `PID <-> PRD <-> QA`.

### Bloque B - Gobernanza de definicion de producto
- `PR-004` En `PID:DRAFT` y `PID:TO REFINE` solo participan `PO` y `UX`.
- `PR-005` En `PID:READY`, `QA` solo crea `pid-quality-baseline-plan`.
- `PR-006` En `PRD:TO REFINE -> READY`, comite `PO+UX+TL` con unanimidad como regla por defecto.
- `PR-007` Si hay voto negativo: mantener rol coherente (`PO` negocio, `UX` experiencia, `TL` factibilidad), abrir pregunta al usuario y mantener `TO REFINE` en esa iteracion.
- `PR-022` Debe registrarse `vote_iteration_count` con umbral `MAX_VOTE_ITERATIONS=3`.
- `PR-023` Si en la tercera iteracion no hay unanimidad, se debe presentar al usuario `dissent-summary` y consecuencias.
- `PR-024` Si usuario acepta consecuencias (`user-risk-override=accept`), se puede continuar sin unanimidad y el riesgo queda registrado.
- `PR-025` Debe aplicarse `scope-freeze-by-iteration`: tras dos expansiones de alcance no criticas en el mismo PRD, derivar a nuevo PRD.
- `PR-026` Debe aplicarse `decision-supersedes`: una reversion de decision requiere evidencia nueva y registro de impacto.

### Bloque C - Planner mode interoperable
- `PR-008` Planner dual-layer:
  - `global` (Tech Lead, obligatorio),
  - `local` (SWE/Frontend por slice, obligatorio si paralelo/handoff o `R >= 5`).
- `PR-009` Contrato de planner host-agnostico con estados `pending/in_progress/completed`.
- `PR-010` Reportar `planner_transport` (`native-planner` o `text-fallback`) y razon de fallback.
- `PR-011` Gate: no `READY -> QA` sin reconciliacion de planner global y locales obligatorios.

### Bloque D - Implementacion, QA y cierre
- `PR-012` En implementacion, TL debe producir `task-graph-plan` y gobernar `replan gate`.
- `PR-013` `code-review-gate` obligatorio por TL antes de `QA`.
- `PR-014` `QA` debe validar cobertura contra PID (`pid-quality-baseline-plan`) y emitir informe a usuario.
- `PR-015` `DONE` solo con decision explicita de usuario.
- `PR-027` En paralelismo, si hay colisiones repetidas sobre mismo hotspot, debe activarse ownership unico temporal y fusion secuencial controlada.
- `PR-028` Debe limitarse el bucle de peticion de evidencia con `MAX_EVIDENCE_ROUNDS=2`; al superar umbral, escalar decision de riesgo al usuario.

### Bloque E - Estrategia hibrida (`lite`/`full`) y git-traceability
- `PR-029` El runtime debe seleccionar via `lite` o `full` por `R` y disparadores de complejidad.
- `PR-030` Debe forzarse via `full` aunque `R <= 4` si existe cualquier disparador estructural (`states/transitions`, `API/data/permissions`, acoplamiento alto, paralelismo real, rollback costoso).
- `PR-031` En via `lite`, debe emitirse `Change Contract` con plantilla canonica antes de implementar.
- `PR-032` En via `lite`, los commits deben incluir referencia a `change_contract_id` y `pid_baseline_ref`.
- `PR-033` En via `lite`, QA debe validar contra `PID + Change Contract` y cierre debe incluir reconciliacion de cobertura.
- `PR-034` El runtime v2 debe remover/ignorar rutas de `modo automatico`; toda ejecucion de v2 es `interactive` hasta nuevo PRD especifico.

### Bloque F - Artefactos operativos `.productcoach`
- `PR-016` Todo artefacto operativo se guarda por `prd-id` en:
  - `.productcoach/decision-logs/<prd-id>/`
  - `.productcoach/exchanges/<prd-id>/`
  - `.productcoach/tmp/<prd-id>/`
- `PR-017` Al pasar a `DONE`, limpiar artefactos por `prd-id` y emitir `cleanup-report`.

### Bloque G - Guardrail para trabajo autorreferencial
- `PR-018` Debe existir contrato operativo explicito para trabajo autorreferencial (`product-coach` definiendo `product-coach`) con `phase_lock=definition` por defecto.
- `PR-019` Con `phase_lock=definition`, solo se permite editar `docs/product/v2/**` y `.productcoach/**`; el runtime (`SKILL.md`, `references/**`, `internal-skills/**`) queda bloqueado.
- `PR-020` El desbloqueo a fase de implementacion requiere `PRD:READY` + evidencia de comite (`vote_record`, `unanimity_result=pass`) + solicitud explicita y no ambigua de usuario (sin comando literal obligatorio).
- `PR-021` Los comandos generales (`adelante`, `vamos`) no pueden cambiar fase por si solos.

### Bloque H - Telemetria de tokens y control de coste
- `PR-035` Debe existir log de tokens por item en `.productcoach/metrics/<work-id>/token-usage-log.csv`.
- `PR-036` Debe registrarse `usage_source` (`native`/`estimated`) y `estimation_method` por entrada.
- `PR-037` Debe existir mecanismo operativo (script/herramienta) para registrar y resumir consumo por fase y total.
- `PR-038` Debe dispararse alerta de sobrecoste cuando el consumo supere en `>20%` el presupuesto de la via activa.
- `PR-039` Debe aplicarse la tabla de decision automatica (`D1..D9`) para seleccionar `lite` vs `full`.
- `PR-040` Debe emitirse evidencia de decision automatica por item (`selected_flow`, `decision_rule_id`, `E_lite`, `E_full`, `delta_pct`).
- `PR-041` Debe persistirse memoria global de costes en `~/.codex/skills/product-coach/.metrics/` (o path configurado).
- `PR-042` En `PID:READY` debe actualizarse automaticamente la tabla final `Tabla de Coste de Tokens` del PID.
- `PR-043` En `PRD:DONE` deben actualizarse automaticamente `Tabla de Coste de Tokens` y `Coste de Implementacion (Tokens)` del PRD.
- `PR-044` Debe mantenerse indice local `work-index.csv` e indice global `global-work-summary.csv` para consulta rapida sin parsing de docs.

## Criterios de aceptación
- `AC-001` `SKILL.md` y referencias internas no contienen contradicciones con PID v2.
- `AC-002` Existe regla explícita de unanimidad + pregunta bloqueante por voto negativo.
- `AC-003` Existe política dual-layer de planner con gate de reconciliación previo a `QA`.
- `AC-004` Existe política explícita de `planner_transport`.
- `AC-005` Existe política explícita de `.productcoach` por `prd-id` + purge en `DONE`.
- `AC-006` Se puede recorrer un escenario completo de ejemplo (`PRD:DRAFT -> ... -> QA -> DONE`) sin ambigüedad.
- `AC-007` Existe contrato operativo autorreferencial versionado en `.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md`.
- `AC-008` En fase de definicion, no se aplican cambios en runtime sin cumplir condiciones de desbloqueo.
- `AC-009` Existe mecanismo anti-bucle de votacion: maximo 3 iteraciones + salida por decision informada del usuario.
- `AC-010` Si hay override de usuario sin unanimidad, queda evidencia de riesgo aceptado y trazabilidad de excepcion.
- `AC-011` Existe control de `scope creep`: maximo 2 expansiones no criticas por PRD antes de derivacion.
- `AC-012` Existe control de reversion de decisiones: todo cambio requiere `supersedes` + evidencia nueva.
- `AC-013` Existe control de colisiones en hotspots paralelos con ownership unico temporal.
- `AC-014` Existe limite de peticiones de evidencia con salida escalada al usuario.
- `AC-015` Existe seleccion operativa de via `lite/full` con reglas verificables.
- `AC-016` Existe plantilla de `Change Contract` en `.productcoach/change-contracts/`.
- `AC-017` Existe trazabilidad commit->contrato->PID en via `lite`.
- `AC-018` No quedan rutas activas de `modo automatico` en runtime v2.
- `AC-019` Existe log de tokens por item y fase en `.productcoach/metrics/`.
- `AC-020` Existe desglose verificable de consumo `native` vs `estimated`.
- `AC-021` Existe script utilizable para `record` y `summary` de tokens.
- `AC-022` Existe trigger documentado de sobrecoste por umbral `>20%` del presupuesto.
- `AC-023` Existe tabla de decision automatica implementable con reglas `D1..D9`.
- `AC-024` Cada item ejecutado deja traza de `decision_rule_id` y comparativa `E_lite` vs `E_full`.
- `AC-025` Existe memoria global de coste operativa y poblada por eventos/summaries.
- `AC-026` Cierre `PID:READY`/`PRD:DONE` deja tablas de coste actualizadas en el documento objetivo.
- `AC-027` Existe consulta rapida por indices local/global sin leer documentos completos.

## Compatibilidad y transición
- No se rompe compatibilidad documental con el modelo vigente (`PID` canónico + `PRD` único).
- La transición es de endurecimiento de reglas operativas; no requiere migrar tipos de archivo.
- La evolucion de `modo automatico` queda fuera de scope de v2.

## Cambios en código/documentación (localización esperada)
- `SKILL.md`
- `references/orchestration-playbook.md`
- `references/prompt-presets.md`
- `internal-skills/definir-pid/SKILL.md` (si requiere alineación de guardrails)
- `internal-skills/definir-prd/SKILL.md` (si requiere metadatos `pid_baseline_*`)
- `internal-skills/refinar-pid-prd/SKILL.md`
- `internal-skills/implementar-prd/SKILL.md`
- `.productcoach/README.md` y guías asociadas
- `.productcoach/change-contracts/README.md`
- `.productcoach/change-contracts/000-template.md`
- `.productcoach/metrics/README.md`
- `.productcoach/metrics/token-usage-log.template.csv`
- `.productcoach/metrics/flow-decision.template.json`
- `.productcoach/metrics/work-index.template.csv`
- `.productcoach/metrics/global-work-summary.template.csv`
- `.productcoach/tools/token_meter.py`

## Riesgos del cambio
- Sobrecarga de proceso si se aplica planner local cuando no toca.
- Divergencia entre semántica descrita y prompts/presets reales.
- Falsa sensación de cierre si el reporte QA no mapea explícitamente a requisitos PID.
- Estancamiento por iteraciones repetidas entre agentes en votacion/replan/QA.
- Refinamiento infinito por expansion recurrente de alcance no critico.
- Reversiones de decision entre agentes sin evidencia nueva.
- Colisiones recurrentes en hotspots tecnicos durante paralelismo.
- Peticiones recursivas de evidencia sin convergencia.
- Clasificacion incorrecta de via (`lite` cuando debia ser `full`).
- Perdida de trazabilidad en via `lite` por commits sin referencias de contrato.
- Medicion de tokens incompleta cuando el runtime no expone `usage` nativo.
- Metricas poco fiables por mezclar estimaciones y datos nativos sin desglose.
- Seleccion de flujo inconsistente entre agentes sin regla de decision unica.
- Deriva de historico por fallos de escritura en memoria global.
- Cierre documental sin refresco de tablas de coste.

## Mitigaciones
- Aplicar umbral `R` para escalar planner local.
- Añadir checklist de coherencia cruzada entre `SKILL.md` y referencias.
- Forzar plantilla de `qa-findings-report` con mapping de cobertura PID.
- Aplicar limites anti-bucle (`MAX_VOTE_ITERATIONS`, `MAX_REPLAN_CYCLES`, `MAX_QA_FIX_CYCLES`, `MAX_ACK_REJECTIONS`, `MAX_QUESTION_ROUNDS`) con salida escalada a usuario.
- Aplicar `MAX_SCOPE_EXPANSIONS=2` y abrir nuevo PRD para alcance no critico adicional.
- Exigir `decision-supersedes` para toda reversion de decision.
- Activar ownership unico temporal en `MAX_HOTSPOT_COLLISIONS=2`.
- Aplicar `MAX_EVIDENCE_ROUNDS=2` y escalar a usuario al superar umbral.
- Aplicar gate de seleccion de via `lite/full` con disparadores de override.
- Bloquear cierre de via `lite` si falta trazabilidad `change_contract_id` en commits.
- Registrar `usage_source` por entrada y separar reporte `native` vs `estimated`.
- Definir umbrales de presupuesto por via y alerta de sobrecoste `>20%`.
- Enrutar siempre mediante tabla `D1..D9` y persistir `decision_rule_id` por item.
- Mantener escritura dual local/global con fallback y reconciliacion por `work_id`.
- Bloquear cierre si faltan tablas de coste actualizadas en doc objetivo.

## QA plan del PRD
- Validación documental:
  - consistencia de reglas entre archivos.
  - presencia de gates obligatorios.
- Validación de flujo:
  - caso con unanimidad (debe avanzar),
  - caso con voto negativo (debe bloquear y preguntar),
  - caso tercera votacion sin unanimidad (debe presentar consecuencias al usuario),
  - caso `user-risk-override=accept` (debe continuar con riesgo registrado),
  - caso `R<=4` sin disparadores (debe enrutar a via `lite`),
  - caso `R<=4` con disparador estructural (debe forzar via `full`),
  - caso via `lite` con commit sin `change_contract_id` (debe bloquear cierre),
  - caso con medicion nativa disponible (debe registrar `usage_source=native`),
  - caso sin medicion nativa (debe registrar `usage_source=estimated` + metodo),
  - caso de sobrecoste >20% (debe disparar decision de continuidad/simplificacion),
  - caso de seleccion de flujo por coste esperado (debe emitir `decision_rule_id` y `E_lite/E_full`),
  - caso de finalize en `PID:READY` (debe actualizar tabla de tokens del PID),
  - caso de finalize en `PRD:DONE` (debe actualizar tabla de tokens + coste de implementacion),
  - caso con `R<=4` (planner local opcional),
  - caso con `R>=5` (planner local obligatorio),
  - caso de tercera expansion no critica de alcance (debe abrir nuevo PRD),
  - caso de tercera colision en hotspot (debe bloquear paralelismo en hotspot y asignar owner unico),
  - caso de tercera ronda de evidencia sin novedad (debe escalar decision al usuario),
  - caso `DONE` (debe requerir decisión de usuario y cleanup).

## Ejecucion de implementacion (2026-03-03)
- flow seleccionado: `full`
- decision evidence:
  - `R=8`
  - trigger estructural: cambios de ruteo y gobernanza runtime en multiples modulos
  - evidencia persistida: `.productcoach/metrics/PRD-product-coach-v2-implementation-01/flow-decision.json`
- planner:
  - `global`: aplicado (`Tech Lead`)
  - `local`: aplicado por slices de documentacion runtime
  - `planner_transport`: `text-fallback` (no planner nativo del host para este repositorio)
- artefactos operativos:
  - decision unlock: `.productcoach/decision-logs/PRD-product-coach-v2-implementation-01/2026-03-03-runtime-implementation-unlock.md`
- cambios implementados:
  - `SKILL.md`
  - `references/orchestration-playbook.md`
  - `references/prompt-presets.md`
  - `internal-skills/implementar-prd/SKILL.md`
  - `internal-skills/definir-prd/SKILL.md`
  - `internal-skills/definir-pid/references/pid-prd-standard.md`
  - `internal-skills/definir-prd/references/pid-prd-standard.md`
  - `internal-skills/implementar-prd/references/pid-prd-standard.md`
  - `.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md`
- compatibility/transition assessment:
  - `compatibility_impact`: `high` (cambio de contrato operativo del skill)
  - `transition_required`: `yes`
  - `before -> after`: `runtime con automatic mode operativo -> runtime v2 interactive-only + lite/full + gates reforzados`
  - riesgos de regresion: `desalineacion residual en prompts externos no versionados`
  - mitigaciones: `coherence sweep por rg + QA checklist de cobertura PID`
- estado de ejecucion por tarea:
  - `current_task`: `runtime-policy-alignment`
  - `boundary`: `solo archivos del skillset y contratos operativos`
  - `deferred_items`: `evaluacion de via mid (fuera de scope v2)`
  - `cross_task_exceptions`: `none`
  - `reconciliation_notes`: `sin consumo accidental de scope fuera de v2`

## Revision de coherencia PID -> PRD (2026-03-03)
- Resultado general: `coherente, implementacion runtime aplicada y lista para validacion QA`.
- Hallazgos cerrados:
  - El PID define separacion canonica `PID-state` vs `PRD-state` y el PRD lo refleja en `PR-001..PR-003`.
  - El PID exige comite con unanimidad para `PRD:READY` y el PRD lo refleja en `PR-006`, `PR-007` y `Readiness gate`.
  - El PID exige `planner` dual-layer y score `R`; el PRD lo refleja en `PR-008..PR-012`.
  - El PID exige QA contra baseline PID y cierre `DONE` por decision de usuario; el PRD lo refleja en `PR-014`, `PR-015`.
  - El PID exige ciclo de artefactos `.productcoach`; el PRD lo refleja en `PR-016`, `PR-017`.
  - El PID define estrategia hibrida (`lite/full`) y el PRD lo refleja en `PR-029..PR-033`.
- Gaps pendientes (fase QA):
  - Ejecutar validacion QA final contra cobertura PID (`AC-001..AC-027`) antes de proponer `DONE`.

## Readiness gate (plantilla operativa)
- gate_target: `PRD:TO REFINE -> PRD:READY`
- gate_status: `pass`
- gate_closed_at: `2026-03-03`
- vote_iteration_count: `1`
- max_vote_iterations: `3`
- preconditions:
  - requisitos PRD completos: `pass`
  - criterios de aceptación verificables: `pass`
  - riesgos y mitigaciones documentados: `pass`
  - guardrail autorreferencial activo (`phase_lock=definition` hasta orden de implementación): `pass`
- vote_record:
  - `PO`: `pass` | rationale: `el alcance y criterios de aceptacion cubren el objetivo de negocio y mantienen trazabilidad PID->PRD`
  - `UX`: `pass` | rationale: `la matriz de interaccion y disciplina de roles preservan calidad de definicion y decisiones centradas en usuario`
  - `Tech Lead`: `pass` | rationale: `la estrategia hibrida, el planner dual-layer y los guardrails anti-bucle son implementables sin romper el modelo canonico`
- weighted_result: `pass` (`4/4`; `PO=1`, `UX=1`, `TL=2`)
- unanimity_result: `pass`
- readiness_decision: `READY`
- dissent_summary: `none`
- user_risk_override: `not_required`
- rule_on_negative_vote:
  - iteraciones 1-2: mantener estado en `TO REFINE`, registrar `unanimity_result=fail`, abrir pregunta bloqueante al usuario
  - iteracion 3 sin unanimidad: presentar `dissent_summary` + consecuencias, solicitar `user_risk_override`
  - si `user_risk_override=accept`: registrar riesgo y permitir avance a `READY` por excepcion
  - si `user_risk_override=reject`: mantener `TO REFINE`
- next_action_to_close_gate:
  - gate cerrado en iteracion 1 con unanimidad
  - desbloqueo ejecutado con solicitud explicita de implementacion y evidencia registrada

## Politica anti-bucle (operativa)
- `MAX_VOTE_ITERATIONS=3`: tercer fallo de unanimidad escala a decision informada del usuario.
- `MAX_REPLAN_CYCLES=3`: al tercer `replan` sobre mismo contrato, congelar contrato temporal y escalar.
- `MAX_QA_FIX_CYCLES=3`: al tercer ciclo sobre mismo finding, decidir con usuario (seguir, recortar scope o nuevo PRD).
- `MAX_ACK_REJECTIONS=2`: tras dos rechazos del mismo `artifact_id`, mediacion `A1`; si persiste, decide usuario.
- `MAX_QUESTION_ROUNDS=4`: si no aumenta confianza, forzar decision de usuario entre opciones cerradas.
- `MAX_SCOPE_EXPANSIONS=2`: tercera expansion no critica de alcance se deriva a nuevo PRD.
- `MAX_DECISION_REVERSALS=2`: tercera reversion sin evidencia nueva escala a usuario y bloquea nueva reversion en la iteracion.
- `MAX_HOTSPOT_COLLISIONS=2`: tercera colision activa owner unico temporal y merge secuencial.
- `MAX_EVIDENCE_ROUNDS=2`: tercera ronda sin evidencia incremental obliga decision de usuario.
- `MAX_POST_READY_AC_CHANGES=1`: segundo cambio de criterio tras `READY` se difiere a PRD adicional.
- Regla de disciplina de rol:
  - cada agente debe mantener su criterio nuclear por rol,
  - puede proponer alternativas fuera de su area solo como recomendacion, sin invadir ownership final de otro rol.

## Cierre esperado
- Estado objetivo al final de implementación: `QA` (alcanzado el `2026-03-03`).
- Cierre a `DONE`: completado el `2026-03-03` por decision explicita de usuario tras QA `pass`.

## Transicion de estado
- `from`: `READY`
- `to`: `QA`
- `date`: `2026-03-03`
- `reason`: `implementacion runtime completada para el alcance del PRD v2`
- `code-review-gate`: `pass` (coherence sweep + alineacion de contratos runtime)

## QA Report (2026-03-03)
- `qa_result`: `pass` (re-QA tras fixes)
- `ac_summary`: `27 pass / 0 fail`
- `report_path`: `purged_on_done` (resumen persistido en este PRD)
- `resolved_findings`:
  - `AC-012`: `decision-supersedes` operacionalizado en runtime y plantillas de decision-log.
  - `AC-025`: indice global poblado (`_global-fallback/global-work-summary.csv`) para el work-item.
  - `AC-027`: consulta rapida disponible en indice local y global fallback.
- `qa_recommendation`: `ready-to-close` (ejecutado: cierre a `DONE`).

## Transicion de estado
- `from`: `QA`
- `to`: `DONE`
- `date`: `2026-03-03`
- `reason`: `QA pass (27/27 AC) + decision explicita del usuario para cierre`
- `pid_prd_qa_reconciliation`: `pass`
- `user_close_decision`: `approved`

## Cleanup Report
- `cleanup_executed_at`: `2026-03-03`
- `purged_paths`:
  - `.productcoach/decision-logs/PRD-product-coach-v2-implementation-01/`
  - `.productcoach/exchanges/PRD-product-coach-v2-implementation-01/`
  - `.productcoach/tmp/PRD-product-coach-v2-implementation-01/` (`not_found`)
- `kept_paths`:
  - `.productcoach/metrics/PRD-product-coach-v2-implementation-01/` (historico de coste)

## Tabla de Coste de Tokens
- `work_id`: `PRD-product-coach-v2-implementation-01`
- `generated_at_utc`: `2026-03-03T18:26:23Z`

| timestamp_utc | phase | flow | model | usage_source | prompt_tokens | completion_tokens | total_tokens | notes |
|---|---|---|---|---|---:|---:|---:|---|
| 2026-03-03T18:21:31Z | qa-fix-pass-1 | full | gpt-5 | estimated | 420 | 180 | 600 | qa-fix batch for AC-012 AC-025 AC-027 |
| **TOTAL** |  |  |  |  | **420** | **180** | **600** | native=0, estimated=600 |
## Coste de Implementacion (Tokens)
| definition_tokens | implementation_tokens | total_tokens | implementation_ratio |
|---:|---:|---:|---:|
| 0 | 600 | 600 | 100.00% |
