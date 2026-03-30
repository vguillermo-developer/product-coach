# PRD - Product Coach Agent Orchestration (01)

## Metadata
- id: `PRD-product-coach-agent-orchestration-01`
- slug: `product-coach-agent-orchestration`
- sequence: `01`
- estado: `DONE`
- owner: `product-coach`
- fecha: `2026-03-17`
- pid_baseline_from: `docs/product/v2/PID.md@2026-03-03`
- pid_baseline_to: `docs/product/v2/PID.md@2026-03-29`
- coverage_delta: `total` (afecta al modelo de orquestacion completo del skill)

## Resumen
Trasladar el modelo actual basado en actores abstractos a un modelo operativo basado en subagentes contextualizados, manteniendo el roster canonico y haciendo explicitos:
- el mapeo `actor -> agent-profile`,
- el `agent-context-pack` de cada instancia,
- los overlays situacionales (sin inflar el catalogo canonico),
- el `spawn_plan` por fase,
- la estrategia de consolidacion y fallback cuando el host no soporte subagentes reales.

Nota de alcance:
- Esta iteracion cierra el modelo de subagentes contextualizados.
- La conversion del catalogo en pool flexible de agentes especializados con matching automatico por capacidades queda fuera de scope y se difiere a una iteracion posterior.

## Objetivo de cambio
Que Product Coach deje de tratar `PO`, `UX`, `Tech Lead`, `SWE`, `Frontend` y `QA` como meras voces narrativas y los opere como subagentes con foco, limites, output esperado y reglas de colaboracion claramente definidas.

## Gap actual
- El PID ya define actores y handoffs, pero no convierte ese modelo en perfiles de subagente reutilizables.
- El runtime (`SKILL.md`, playbook y presets) describe roles combinados, pero no exige `agent-context-pack`, `spawn_plan` ni overlays.
- Existen papeles operativos usados por el proceso (`proposer_engineer`, `QA-Security Engineer`) que no estaban resueltos como overlays sobre actores canonicos.

## Alcance incluido
- Definir el modelo canonico de orquestacion por subagentes en referencias reutilizables.
- Crear un catalogo editable de actores/subagentes como fuente de verdad consultable y extensible.
- Actualizar el PID para distinguir actores canonicos de modos/overlays situacionales.
- Actualizar el runtime del skill para exigir `agent_roster`, `agent_context_pack`, `spawn_strategy`, `parallelism_mode` y reglas de consolidacion.
- Alinear los modulos internos con el roster de subagentes que deben activar o simular.

## Alcance excluido
- Cambiar el numero de actores canonicos del skill salvo evidencia futura en otro PRD.
- Introducir automatizacion completa/autonoma (`automatic` sigue fuera de scope).
- Cambiar el modelo documental canonico `PID`/`PRD`.
- Convertir todos los hosts en entornos con paralelismo real; el fallback secuencial sigue siendo valido.
- Convertir el catalogo actual en un pool dinamico de agentes especializados seleccionables por capacidades.
- Introducir reparto automatico `tarea -> mejor ingeniero/agente` fuera del roster y routing explicitamente definidos.

## Requisitos del PRD (implementables)

### Bloque A - Catalogo actorial ejecutable
- `PR-001` Debe existir un registro canonico `actor -> agent-profile` para `A1..A7`.
- `PR-002` El modelo debe distinguir entre actores canonicos y overlays situacionales.
- `PR-003` `proposer_engineer` debe modelarse como overlay sobre `A5` o `A7`.
- `PR-004` `qa_security` debe modelarse como overlay sobre `A6`.
- `PR-005` El runtime no debe inflar el roster con actores nuevos cuando baste un overlay contextual.

### Bloque B - Contrato de contexto y spawn
- `PR-006` Toda instancia operativa debe usar `agent-context-pack`.
- `PR-007` El `agent-context-pack` debe incluir identidad del actor, foco, derechos de decision, checks obligatorios, limites, inputs, outputs esperados, reglas de handoff y restricciones de paralelismo.
- `PR-008` `A1` debe construir un `spawn_plan` por fase con roster requerido/opcional, modo de ejecucion y estrategia de consolidacion.
- `PR-009` Todo output multiagente debe dejar traza de `agent_context_id`, `spawn_reason`, `parallel_group` y `base_actor_id` cuando aplique.
- `PR-010` Si el host no soporta subagentes reales, el mismo `spawn_plan` debe poder ejecutarse en modo secuencial sin perder semantica.

### Bloque C - Orquestacion por fase
- `PR-011` Intake/request hardening debe operar como sintesis de lentes `PO/UX/TL`, aunque no haya handoff externo aun.
- `PR-012` `PID` debe ejecutarse con `PO + UX`, incorporando `QA` solo al cierre de `PID:READY`.
- `PR-013` `PRD` debe ejecutarse con `PO + UX + TL`, permitiendo analisis paralelo y consolidacion secuencial.
- `PR-014` Implementacion debe exigir `Tech Lead` primero y despues uno o varios agentes `SWE/Frontend` con ownership disjunto.
- `PR-015` `QA` debe mantener ownership de validacion y solo activar `TL/SWE/Frontend` cuando abra fix loop.

### Bloque D - Alineacion del runtime
- `PR-016` `SKILL.md`, `references/orchestration-playbook.md` y `references/prompt-presets.md` deben hablar explicitamente en terminos de subagentes contextualizados.
- `PR-017` Los modulos internos deben declarar el roster de subagentes que representan o coordinan.
- `PR-018` La salida de triage y handoff debe incluir `agent_roster`, `spawn_strategy`, `parallelism_mode`, `consolidation_owner` y `consolidation_rule`.
- `PR-019` La iteracion actual no debe introducir matching automatico por capacidades ni un pool flexible de especialistas fuera del roster explicitamente seleccionado por fase/routing.

## Criterios de aceptacion
- `AC-001` Existe una referencia unica reutilizable con el modelo `actor -> subagente`.
- `AC-002` El PID ya no deja ambiguo si `proposer_engineer` y `QA-Security Engineer` son actores nuevos o overlays.
- `AC-003` El PID exige `agent-context-pack` y `spawn_plan`.
- `AC-004` `SKILL.md` lee la nueva referencia de orquestacion de agentes antes de actuar.
- `AC-005` El playbook incluye politica de activacion de subagentes y fallback sin subagentes reales.
- `AC-006` Los prompt presets fuerzan `agent_roster`, `spawn_strategy` y `consolidation_rule`.
- `AC-007` `request-hardening` deja claro que usa lentes/subagentes internos `PO/UX/TL`.
- `AC-008` `ui-ux-review` deja claro que opera con `UX + Frontend` y escalado a `Tech Lead`.
- `AC-009` `pid-maintain`, `prd-create-draft`, `prd-refine`, `prd-ready-gate`, `prd-implement-ready-standard`, `change-contract-implement-lite` y `prd-qa-fix` declaran su roster de subagentes.
- `AC-010` Se documenta la regla de multiplicidad principal en `SWE/Frontend` y la restriccion de no duplicar otros actores sin razon explicita.
- `AC-011` La decision final de cada fase permanece consolidada en un unico artefacto trazable.
- `AC-012` El fallback secuencial preserva los mismos gates y contratos.
- `AC-013` Queda documentado que el catalogo actual es un registro canonico editable y no un pool dinamico de seleccion automatica.

## Compatibilidad y transicion
- No cambia el modelo documental canonico (`PID` sigue siendo baseline; `PRD` sigue siendo delta historico).
- No cambia el roster canonico de actores; cambia su ejecucion en runtime.
- Se resuelve una inconsistencia previa: papeles situacionales de dependencia ya no parecen actores nuevos.
- La transicion es compatible con hosts sin paralelismo real gracias al fallback secuencial contextualizado.
- La evolucion a pool flexible de especialistas queda deferida y requerira PRD especifico para no erosionar determinismo y ownership.

## Cambios en codigo/documentacion (localizacion esperada)
- `docs/product/v2/PID.md`
- `references/agent-orchestration-model.md`
- `references/agent-catalog.yaml`
- `references/agent-catalog.md`
- `SKILL.md`
- `references/orchestration-playbook.md`
- `references/prompt-presets.md`
- `internal-skills/analizar-ui-ux/SKILL.md`
- `internal-skills/definir-pid/SKILL.md`
- `internal-skills/definir-prd/SKILL.md`
- `internal-skills/refinar-pid-prd/SKILL.md`
- `internal-skills/implementar-prd/SKILL.md`

## Readiness gate
- `PO`: `pass` | rationale: `el cambio aclara ownership y evita confundir actores con papeles temporales, reduciendo ambiguedad de producto`
- `UX`: `pass` | rationale: `la separacion entre foco UX y ejecucion Frontend queda mas nitida y reusable en visual slices`
- `Tech Lead`: `pass` | rationale: `el modelo de spawn/consolidacion hace implementable el paralelismo real sin perder contratos ni gates`
- weighted_result: `pass` (`4/4`; `PO=1`, `UX=1`, `TL=2`)
- unanimity_result: `pass`
- vote_iteration_count: `1`
- readiness_decision: `READY`

## Ejecucion de implementacion (2026-03-17)
- Se añade la referencia `references/agent-orchestration-model.md` como fuente unica del modelo de subagentes.
- Se añade `references/agent-catalog.yaml` como catalogo canonico editable y `references/agent-catalog.md` como guia de consulta/extensión.
- Se actualiza `PID.md` para fijar actores canonicos, overlays, `agent-context-pack` y `spawn_plan`.
- Se actualiza el runtime documental (`SKILL.md`, playbook y presets) para exigir roster y reglas de consolidacion.
- Se alinean modulos internos para explicitar el roster de subagentes que representan.

## Ajustes de QA / hardening aplicados (2026-03-29)
- Se endurece el contrato de handoff multiagente para transportar `agent_context_id`, `spawn_reason`, `parallel_group`, `temporary_context_refs` y `cleanup_condition`.
- Se formaliza la persistencia temporal de contexto en `.productcoach/tmp/<work-id>/handoff-context/` y `.productcoach/tmp/<work-id>/committee-context/`, con purga obligatoria tras consolidacion.
- Se corrige el cierre `PRD:QA -> PRD:DONE` para que el camino principal use `A1 + A6`, dejando `PO/UX` como sync documental opcional del PID solo cuando aplique.
- Se completa la coherencia entre handoff, QA y cierre exigiendo `qa_validation_mode`, `e2e_validation_status` y `manual_validation_owner` en artefactos y salidas minimas.
- Se convierte la validacion browser/E2E en opt-in: Playwright o equivalente solo puede ejecutarse con aprobacion explicita del usuario.
- Se elimina el bypass `required-by-risk` para E2E, de modo que no quede una excepcion abierta que vuelva a introducir automatizacion implicita.
- Se mantiene fuera de scope la evolucion del catalogo a pool flexible de especialistas con matching automatico por capacidades.

## QA plan del PRD
- Verificar coherencia cruzada entre `PID`, nueva referencia de agentes, `SKILL.md`, playbook y presets.
- Verificar que cada preset/modulo declare o herede un roster de subagentes consistente con el PID.
- Verificar que el fallback sin subagentes reales siga cubierto de forma explicita.
- Verificar que no se hayan creado actores canonicos nuevos sin necesidad.
- Verificar que ningun documento actual sugiera matching automatico por capacidades o pool flexible dentro del scope vigente.
- Verificar que el contexto temporal multiagente quede referenciado y purgable sin convertirse en fuente canonica paralela.
- Verificar que QA y cierre preserven `qa_validation_mode`, `e2e_validation_status` y `manual_validation_owner`.
- Verificar que Playwright/E2E no pueda ejecutarse sin aprobacion explicita del usuario.

## Resultado de QA (2026-03-29)
- Hallazgos corregidos en esta fase:
  - alineacion del contrato multiagente entre entrypoint, playbook, presets y modulos internos,
  - cierre del roster/documentary sync en `PRD:QA -> PRD:DONE`,
  - endurecimiento del handoff/comite con contexto temporal trazable y purgable,
  - conversion de browser/E2E a paso opt-in con ownership explicito de validacion manual.
- Riesgo residual:
  - pendiente ejecutar un dry-run completo de un caso real `implementacion -> QA -> DONE` con `E2E=declined`; no es bloqueo documental para aparcar la rama.
- Recomendacion de cierre QA:
  - sin hallazgos documentales abiertos en esta iteracion,
  - mantener estado `QA` hasta retomar el trabajo y decidir cierre explicito.

## Cierre QA y decision de usuario (2026-04-10)
- `agent_roster`: `A1 + A6`
- `agent_context_pack_summary`:
  - `A1`: consolidacion del cierre, verificacion de trazabilidad `PID <-> PRD <-> QA` y decision final de estado
  - `A6`: validacion de cobertura QA sobre contratos de handoff, comite, contexto temporal y politica E2E opt-in
- `spawn_strategy`: `logical-sequential-fallback`
- `parallelism_mode`: `sequential`
- `consolidation_owner`: `A1`
- `consolidation_rule`: `cerrar solo si el dry-run documental del camino implementacion -> QA -> DONE no deja gaps abiertos`
- `qa_validation_mode`: `targeted-non-e2e`
- `e2e_validation_status`: `declined`
- `manual_validation_owner`: `user`
- `closure_verification`: `pass`
- `final_state_decision`: `DONE`
- `pid_changes_required`: `none`
- `pid_changes_applied`: `already-synced-in-pid-baseline-to`
- evidencia de cierre:
  - el dry-run del camino `implementacion -> QA -> DONE` con `E2E=declined` confirma que `A1/A6` preguntan antes de Playwright, preservan `qa_validation_mode`, `e2e_validation_status` y `manual_validation_owner`, y no fuerzan automatizacion browser/E2E.
  - la ruta de cierre principal queda documentada con core `A1 + A6`, dejando `A2 + A3` solo para sync documental opcional cuando aplique.
  - no quedan hallazgos documentales abiertos sobre handoff multiagente, comite ni persistencia temporal en `.productcoach/tmp/`.
- decision de usuario:
  - cierre aprobado al retomar la iteracion y continuar con `adelante` sobre el plan de cierre.
- `cleanup-report`:
  - `.productcoach/decision-logs/PRD-product-coach-agent-orchestration-01/`: `not-found`
  - `.productcoach/exchanges/PRD-product-coach-agent-orchestration-01/`: `not-found`
  - `.productcoach/tmp/PRD-product-coach-agent-orchestration-01/`: `not-found`
  - no hay artefactos operativos de este `prd-id` pendientes de purga.

## Trabajo diferido
- Pool flexible de agentes especializados / sub-skills seleccionables por capacidad.
- Matching automatico `task -> best-fit agent` dentro de un bench de ingenieros especializados.
- Activacion parcial de subagentes no-core segun scoring de tarea, tags o capacidades.
- Este trabajo requerira PRD posterior para definir:
  - criterios de seleccion,
  - determinismo,
  - ownership,
  - limites de paralelismo,
  - y fallback cuando existan varios candidatos equivalentes.

## Transicion de estado
- Estado previo: `READY`
- Evidencia de implementacion: actualizacion de PID + runtime documental + modulos internos en el mismo cambio.
- Estado intermedio: `QA`
- Motivo del paso a `QA`: implementacion documental completada; pendiente validacion de coherencia final y eventuales ajustes de QA.
- Estado final: `DONE`
- Motivo del cierre: dry-run documental de cierre completado sin gaps abiertos y con politica `E2E=declined` validada en el flujo.

## Tabla de Coste de Tokens
- `work_id`: `PRD-product-coach-agent-orchestration-01`
- `generated_at_utc`: `2026-04-10T12:45:26Z`

| timestamp_utc | phase | flow | model | usage_source | prompt_tokens | completion_tokens | total_tokens | notes |
|---|---|---|---|---|---:|---:|---:|---|
| 2026-04-10T12:45:14Z | qa-close-dry-run | full | gpt-5 | estimated | 0 | 0 | 0 | closeout backfill; historical token log unavailable |
| **TOTAL** |  |  |  |  | **0** | **0** | **0** | native=0, estimated=0 |

## Coste de Implementacion (Tokens)
| definition_tokens | implementation_tokens | total_tokens | implementation_ratio |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0.00% |
