# PID - Product Coach Skillset v2

> Historical note: este PID queda supersedido como canon vigente por
> `docs/product/v3/PID.md`. Se conserva como baseline historico de la evolucion
> v2 y de los PRDs ubicados en `docs/product/v2/PRDs/`.

## Metadata
- Area: `product-coach` skillset completo (entrypoint + modulos internos)
- Version objetivo: `v2`
- Tipo: `PID` historico (supersedido por `docs/product/v3/PID.md`)
- Fecha: `2026-02-27`
- Idioma: `es`

## Resumen ejecutivo
La version v2 del skillset `product-coach` incorpora un modelo de orquestacion de agentes especializados para cubrir todo el ciclo de trabajo de producto en dos macrofases:
- diseno de producto sobre `PID` (`DRAFT -> TO REFINE -> READY`),
- implementacion en dos vias:
  - `full` sobre `PRD` (`DRAFT -> TO REFINE -> READY -> QA -> DONE`),
  - `lite` con `Change Contract` (sin PRD completo).

El modelo define reglas explicitas de participacion, interaccion, arbitraje de conflictos y trazabilidad.

La meta es mejorar calidad de definicion, coherencia producto-tecnica y capacidad de ejecucion, manteniendo el modelo documental actual (`PID` canonico + `PRD` unico con estados).

## Problema
Actualmente la orquestacion existe como flujo de skills/presets, pero no esta formalizada en un modelo de agentes especializados con contratos explicitos por fase, reglas de decision entre agentes y matriz detallada de responsabilidades por estado de `PID` y `PRD`.

## Objetivo de producto
Definir el comportamiento canonico de una orquestacion multi-agente (logica) en `product-coach` para:
- elevar calidad de decisiones de producto/UX/tecnicas/QA,
- reducir ambiguedades y contradicciones durante el ciclo del PRD,
- estandarizar como se resuelven conflictos entre negocio, UX y factibilidad tecnica,
- mantener trazabilidad de decisiones y evidencia.

## Alcance incluido
- Definicion de agentes especializados y sus responsabilidades.
- Definicion de matriz fase-agente para todo el ciclo de diseno (`PID`) e implementacion (`PRD full` + `Change Contract lite`).
- Definicion de protocolos de interaccion entre agentes (propuesta, revision, objecion, resolucion).
- Definicion de arbitraje de conflictos por comite (`PO`, `UX`, `Tech Lead`) con pesos de voto y prioridad de factibilidad tecnica.
- Definicion de ejecucion logica secuencial y logica paralela cuando host/runtime lo permita.
- Definicion de trazabilidad de decisiones, evidencia y nivel de confianza por decision.

## Alcance excluido
- Implementacion tecnica detallada del runtime multiagente en esta fase de PID.
- Cambios al modelo documental base (`PID`/`PRD`/estados).
- Cierre automatico de PRD a `DONE` por modo automatico.
- Convertir el catalogo actual en un pool dinamico de agentes especializados con seleccion automatica por capacidades.
- Introducir matching automatico `tarea -> mejor agente disponible` fuera de la matriz/routing explicitamente definida.

## Modelo de fases y estados (v2)
### Fase 1: Diseno de producto (`PID`)
- `DRAFT -> TO REFINE -> READY`

### Fase 2: Implementacion (`PRD full` o `Change Contract lite`)
- Via `full` (`PRD`): `DRAFT -> TO REFINE -> READY -> QA -> DONE`
- Via `lite` (`Change Contract`): `DRAFT -> APPROVED -> IMPLEMENTED -> QA-VALIDATED -> CLOSED`

### Reglas de transicion asociadas
- No se usa estado persistente `IN_PROGRESS`; la ejecucion activa se refleja como estado de runtime en reportes de tarea.
- La transicion `READY -> QA` del `PRD` se aplica automaticamente al finalizar la implementacion.
- `PRD:READY` no implica implementacion inmediata por defecto: puede quedar en `READY` esperando orden de usuario.

## Cohesion PID vs PRD (invariantes canonicos)
- `PID` representa la fotografia canonica vigente del area (estado real de referencia de producto a nivel problema/requisitos), no el progreso operativo de implementacion.
- Los estados de `PID` (`DRAFT`, `TO REFINE`, `READY`) miden madurez de definicion del baseline, no avance de desarrollo.
- `PRD` representa una transicion concreta desde un baseline PID de origen hacia un baseline PID objetivo.
- Todo `PRD` debe declarar explicitamente:
  - `pid_baseline_from` (revision PID de partida),
  - `pid_baseline_to` (revision PID esperada tras cierre),
  - `coverage_delta` (que parte del PID cubre: total/parcial + requisitos afectados).
- Un `PRD` no puede marcarse `DONE` sin reconciliacion final de trazabilidad `PID <-> PRD <-> QA`.
- La sincronizacion canonica del PID ocurre al cierre `PRD:QA -> PRD:DONE` por decision del usuario.
- Cambios de alcance semantico en PID durante un PRD activo exigen registrar impacto y revalidar `pid_baseline_from/to` del PRD.

## Estrategia de ejecucion hibrida (v2)
- El sistema soporta dos vias de ejecucion para cambios:
  - `full`: con `PRD` completo y ciclo de estados (`DRAFT -> TO REFINE -> READY -> QA -> DONE`).
  - `lite`: sin `PRD` completo, usando `Change Contract` + implementacion + QA + cierre de usuario.
- Regla por defecto:
  - usar `lite` cuando `R <= 4` y no existan disparadores de complejidad estructural,
  - usar `full` cuando `R >= 5`.
- Disparadores de `full` aunque `R <= 4`:
  - cambio de estados/transiciones de negocio,
  - cambio de contratos de API/datos/permisos,
  - impacto en multiples modulos con acoplamiento no trivial,
  - necesidad de paralelismo real multiagente,
  - alto coste de rollback o riesgo operacional alto.
- En via `lite`, el `Change Contract` es obligatorio y actua como contrato previo minimo de alcance/aceptacion/riesgo.
- La trazabilidad tecnica de via `lite` se apoya en:
  - `Change Contract` versionado,
  - commits con referencias al contrato,
  - diffs + reporte QA contra PID y contrato.
- Nota de roadmap:
  - Se difiere a iteracion posterior la evaluacion de una via intermedia (`mid`) entre `lite` y `full`.

## Regla temporal de modo automatico (v2)
Para v2, el `modo automatico` queda **fuera de scope** y **deshabilitado** hasta que exista una definicion especifica y aprobada para dicho modo dentro de un PID/PRD futuro.

Esto implica:
- No usar ni rutear `modo automatico` como comportamiento operativo de v2.
- El `PRD` puede llegar a `READY`, pero la implementacion arranca solo con solicitud explicita y no ambigua del usuario (sin comando literal obligatorio).
- `READY -> QA` solo ocurre tras implementacion completa y `code-review-gate=pass`.
- Cualquier reactivacion futura de `modo automatico` requiere cambio explicito en PID/PRD posterior.

## Actores canonicos
- `A1` Product Coach (orquestador).
- `A2` Senior Product Owner.
- `A3` Senior UX and Designer.
- `A4` Tech Lead.
- `A5` Senior Software Engineer.
- `A6` Ingeniero de QA.
- `A7` Senior Frontend Developer.

## Modelo actor -> subagente
- El catalogo oficial de v2 permanece en `7` actores canonicos; el runtime no debe inflar el roster con actores artificiales cuando baste un modo contextual sobre uno existente.
- El registro canonico editable de actores/subagentes vive en `references/agent-catalog.yaml`.
- En la iteracion actual, ese catalogo funciona como registro canonico editable, no como pool dinamico con seleccion automatica por capacidades.
- Cada actor operativo debe instanciarse en runtime como subagente con `agent-context-pack`.
- Modos derivados permitidos:
  - `proposer_engineer`: overlay sobre `A5` o `A7` cuando se propone una libreria/solucion tecnica.
  - `qa_security`: overlay sobre `A6` cuando el foco es origen, seguridad o riesgo de dependencia.
  - `committee_member`: overlay sobre `A2`, `A3` o `A4` durante votaciones/gates.
- Toda referencia a `A2..A7` en los casos de uso y matrices de este PID implica una instancia contextualizada del actor, no una perspectiva abstracta sin contrato operativo.
- Si el host soporta subagentes reales, `A1` debe crearlos con contexto explicito; si no los soporta, debe emular el mismo roster de forma secuencial preservando el mismo contrato, outputs y trazabilidad.
- La multiplicidad paralela se espera principalmente en `A5`/`A7`; duplicar `A2`, `A3`, `A4` o `A6` requiere justificacion explicita.

## Politica canonica de evaluacion de dependencias y build-vs-buy
- Cuando una solucion pueda depender de una capacidad commodity, un protocolo/formato conocido, una superficie sensible de seguridad, una integracion con compatibilidad pesada o una dependencia nueva/actualizada, debe abrirse `library-evaluation-gate`.
- Antes de recomendar una libreria de terceros, debe evaluarse si el framework/stack ya ofrece una opcion `framework-native` o first-party suficientemente adecuada.
- Si aplica una decision de dependencia, el artefacto de solucion (`PRD` o `Change Contract`) debe cerrar un bloque `build-vs-buy` con salida auditable:
  - `use-framework-native`
  - `adopt-third-party`
  - `build-in-house`
  - `continue-search`
  - `not-applicable`
- La adopcion positiva `adopt-third-party` requiere evidencia primaria suficiente, ruta de version estable y voto unanime del comite de dependencias:
  - `proposer_engineer` sobre `A5` o `A7`
  - `Tech Lead`
  - `QA-Security Engineer` como overlay `qa_security` sobre `A6`
- No se permite aprobar dependencias solo por popularidad aparente.
- Por defecto deben rechazarse caminos basados en prerelease/desarrollo, origen sospechoso, documentacion claramente insuficiente, vulnerabilidades activas no mitigadas o incompatibilidad visible de licencia, salvo override explicito del usuario con riesgo documentado.

## Casos de uso

### UC-001 Orquestar definicion de un PID en DRAFT
- Actor principal: `A1`
- Participan: `A2`, `A3`
- Objetivo: producir un `PID` DRAFT coherente, compatible y completo.
- Estado cobertura: `pending`

### UC-002 Refinar PID hasta READY con validacion cruzada
- Actor principal: `A1`
- Participan: `A2`, `A3` (y `A6` solo al cierre de `PID:READY` para plan de calidad)
- Objetivo: cerrar gaps y contradicciones para readiness de producto.
- Estado cobertura: `pending`

### UC-003 Orquestar definicion/refinamiento de PRD hasta READY
- Actor principal: `A1`
- Participan: `A2`, `A3`, `A4`
- Objetivo: definir estrategia de solucion trazable al `PID` y decidir `READY` o `TO REFINE`.
- Estado cobertura: `pending`

### UC-004 Resolver decision de readiness de PRD con comite
- Actor principal: `A1`
- Participan: `A2`, `A3`, `A4`
- Objetivo: votar readiness (`PO=1`, `UX=1`, `TL=2`) y exigir unanimidad para pasar a `PRD:READY`.
- Estado cobertura: `pending`

### UC-005 Ejecutar implementacion con equipo de ingenieria y review de Tech Lead
- Actor principal: `A1`
- Participan: `A4`, `A5`, `A7` (con multiplicidad de agentes `SWE/Frontend` segun complejidad)
- Objetivo: implementar el `PRD` con particion de tareas, paralelismo controlado y validacion final de codigo por `Tech Lead`.
- Estado cobertura: `pending`

### UC-006 Validar implementacion en QA contra requisitos del PID
- Actor principal: `A1`
- Participan: `A6` (+ `A4`, `A5`, `A7` para fixes)
- Objetivo: contrastar resultado implementado del `PRD` contra requisitos del `PID` y reportar findings al usuario.
- Estado cobertura: `pending`

### UC-007 Cierre final de PRD por decision explicita del usuario
- Actor principal: `A1`
- Participan: usuario, `A6`, `A4`
- Objetivo: cerrar a `DONE` solo con decision del usuario tras revisar reporte de QA y criterio manual.
- Estado cobertura: `pending`

### UC-008 Operar en hosts con y sin soporte paralelo real
- Actor principal: `A1`
- Participan: todos segun fase
- Objetivo: mantener resultado consistente con paralelismo opcional.
- Estado cobertura: `pending`

### UC-009 Evaluar decisiones de dependencia con gate build-vs-buy
- Actor principal: `A1`
- Participan: `proposer_engineer` (`A5` o `A7`), `A4`, `qa_security` (`A6`)
- Objetivo: decidir `use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search` o `not-applicable` con evidencia auditable antes de readiness o implementacion.
- Estado cobertura: `pending`

### UC-010 Normalizar entrada de usuario antes de orquestar
- Actor principal: `A1`
- Participan: modulo interno `normalizar-entrada`
- Objetivo: transformar el prompt bruto del usuario en un `intake_packet` estandar sin reescribir intencion, inventar requisitos ni ocultar campos faltantes.
- Estado cobertura: `pending`

## Requisitos funcionales
- `RF-001` El sistema debe definir el catalogo de agentes oficiales de v2 con rol y responsabilidades.
- `RF-002` El sistema debe definir una matriz detallada de participacion por fase/estado de `PID` y `PRD`.
- `RF-003` El sistema debe permitir ejecucion logica secuencial como baseline.
- `RF-004` El sistema debe habilitar ejecucion logica paralela cuando host/runtime lo soporte.
- `RF-005` El sistema debe mantener equivalencia funcional de decisiones entre ejecucion secuencial y paralela.
- `RF-006` El sistema debe registrar por decision: agente(s), evidencia y confianza.
- `RF-007` El sistema debe aplicar protocolo de conflicto por comite (`PO`, `UX`, `Tech Lead`).
- `RF-008` El sistema debe asignar peso de voto: `Tech Lead = 2`, `PO = 1`, `UX = 1`.
- `RF-009` Si el `Tech Lead` determina imposibilidad tecnica de una opcion, esa opcion debe descartarse.
- `RF-010` Ante descarte tecnico, `PO` y `UX` deben proponer alternativas factibles.
- `RF-011` La definicion y refinamiento de `PID` debe involucrar solo a `PO` y `UX`; ingenieria no participa en contenido de `PID`.
- `RF-012` En `PID:READY`, `QA` debe crear un `quality-baseline-plan` para validar futuros `PRD` contra requisitos del `PID`.
- `RF-013` El sistema debe preservar trazabilidad PID -> PRD -> decisiones de agentes -> resultados por fase.
- `RF-014` Durante v2, el `modo automatico` debe permanecer deshabilitado.
- `RF-015` Cualquier habilitacion futura de `modo automatico` debe requerir nueva definicion explicita en PID/PRD.
- `RF-016` El modelo de estados de `PID` debe ser `DRAFT -> TO REFINE -> READY`.
- `RF-017` El modelo de estados de `PRD` debe ser `DRAFT -> TO REFINE -> READY -> QA -> DONE`.
- `RF-018` El modelo no debe usar estado persistente `IN_PROGRESS`.
- `RF-019` Debe existir un rol especializado de `Senior Frontend Developer` para cambios de interfaz.
- `RF-020` Todo handoff entre agentes debe usar un contrato de output estandar con trazabilidad.
- `RF-021` Todo receptor debe emitir `ack` explicito (`accepted` o `rejected_with_reason`) antes de continuar.
- `RF-022` En `PRD` (definicion), `PO+UX+TL` deben producir una estrategia de solucion y una votacion de readiness.
- `RF-023` `PRD:READY` requiere unanimidad de comite (`PO`, `UX`, `Tech Lead`) como regla por defecto.
- `RF-024` Cada fase/estado debe tener criterios de salida y responsables de sign-off explicitos.
- `RF-025` Cuando se necesiten artefactos operativos, deben guardarse en `.productcoach/decision-logs`, `.productcoach/exchanges` y `.productcoach/tmp`.
- `RF-026` Si existe al menos un voto negativo en gate de readiness, se debe disparar pregunta al usuario y bloquear implementacion en esa iteracion.
- `RF-027` Durante implementacion, `Tech Lead` debe generar `task-graph-plan` con bloques `foundation`, `parallel` e `integration`.
- `RF-028` Deben poder crearse multiples agentes `SWE/Frontend` para ejecutar slices paralelas no solapadas.
- `RF-029` Antes de pasar a `QA`, `Tech Lead` debe completar `code-review-gate`; si falla, vuelve a loop de implementacion.
- `RF-030` `QA` debe evaluar cobertura de requisitos del `PID` sobre resultado implementado del `PRD` y emitir informe al usuario.
- `RF-031` La transicion a `PRD:DONE` requiere decision explicita del usuario.
- `RF-032` Al transicionar un `PRD` a `DONE`, se deben eliminar los artefactos operativos de ese PRD en `.productcoach/decision-logs`, `.productcoach/exchanges` y `.productcoach/tmp`.
- `RF-033` Todo `PRD` debe incluir `pid_baseline_from`, `pid_baseline_to` y `coverage_delta`.
- `RF-034` Los estados de `PID` deben interpretarse como madurez de definicion, no como progreso de implementacion.
- `RF-035` La transicion `PRD:QA -> PRD:DONE` debe ejecutar reconciliacion de trazabilidad `PID <-> PRD <-> QA` antes del cierre.
- `RF-036` Si cambia semanticamente el `PID` con PRDs activos, se debe revalidar y actualizar su vinculo de baseline.
- `RF-037` No se permite cerrar un `PRD` a `DONE` si existe desalineacion entre `coverage_delta` y reporte de QA contra PID.
- `RF-038` El `planner mode` de implementacion debe operar en dos capas: `global` (orquestacion de `Tech Lead`) y `local` (ejecucion de cada agente `SWE/Frontend`).
- `RF-039` La capa `global` del planner es obligatoria en todo `PRD:READY` antes de ejecutar implementacion.
- `RF-040` La capa `local` del planner es obligatoria cuando exista paralelismo, handoff entre agentes, o `R >= 5`; opcional en flujo simple `R <= 4`.
- `RF-041` El contrato de planner debe ser host-agnostico y portable entre IDEs, con semantica comun de estado (`pending`, `in_progress`, `completed`) y criterios de cierre.
- `RF-042` Debe reportarse `planner_transport` (`native-planner` o `text-fallback`) y razon de fallback cuando aplique.
- `RF-043` Mientras `modo automatico` permanezca deshabilitado en v2, el sistema debe mantener `PRD:READY` sin implementar hasta solicitud explicita y no ambigua del usuario.
- `RF-044` El gate de readiness debe registrar `vote_iteration_count` y limitarlo a `MAX_VOTE_ITERATIONS=3`.
- `RF-045` Si en la tercera iteracion no hay unanimidad, el sistema debe escalar al usuario con `dissent-summary`, consecuencias y tradeoffs.
- `RF-046` Si el usuario acepta explicitamente las consecuencias, el proceso puede continuar sin unanimidad mediante `user-risk-override`, registrando riesgo y trazabilidad de excepcion.
- `RF-047` Los agentes deben mantener `role-discipline`: decisiones dentro de su ambito primario, con flexibilidad acotada para proponer alternativas sin invadir ownership de otros roles.
- `RF-048` Deben existir mecanismos anti-bucle con umbrales y salida controlada para ciclos repetitivos en votacion, replan, QA-fix, `receiver_ack` y rondas de preguntas.
- `RF-049` Debe existir control anti-bucle de refinamiento por expansion de scope: cambios de alcance no criticos detectados en `PRD:TO REFINE` tras dos iteraciones deben derivarse a nuevo PRD.
- `RF-050` Debe existir protocolo anti-bucle de reversion de decisiones: una decision solo puede cambiarse mediante registro `supersedes` con evidencia nueva.
- `RF-051` Debe existir control anti-bucle de hotspots en paralelismo: si dos slices colisionan repetidamente sobre mismos archivos/contratos, se reasigna ownership unico temporal.
- `RF-052` Debe existir control anti-bucle de peticion de evidencia: objeciones repetidas sin evidencia incremental deben escalar a decision de usuario.
- `RF-053` El sistema debe decidir via de ejecucion por cambio: `lite` (sin PRD completo) o `full` (con PRD completo), usando `R` y disparadores de complejidad.
- `RF-054` En via `lite`, debe generarse un `Change Contract` obligatorio antes de implementar.
- `RF-055` El `Change Contract` debe incluir como minimo: `change_contract_id`, `pid_baseline_ref`, objetivo, alcance in/out, criterios de aceptacion, riesgos aceptados, plan de QA y rollback.
- `RF-056` Los commits de implementacion en via `lite` deben incluir referencia explicita a `change_contract_id` para trazabilidad en git.
- `RF-057` En via `lite`, `QA` debe validar implementacion contra `PID` + `Change Contract` (no solo contra diff tecnico).
- `RF-058` El cierre de via `lite` requiere decision explicita del usuario y registro de reconciliacion (`PID <-> Change Contract <-> QA`).
- `RF-059` Para v2, `modo automatico` queda completamente fuera de scope operativo y no debe activarse ni rutearse.
- `RF-060` El sistema debe registrar metrica de tokens por ejecucion y fase, distinguiendo fuente `native` (usage real del runtime) vs `estimated`.
- `RF-061` Debe existir `token-usage-log` por item de trabajo (`PRD` o `Change Contract`) en `.productcoach/metrics/<work-id>/`.
- `RF-062` Si el runtime no expone `usage`, se debe aplicar estimacion de tokens y marcarla explicitamente como `estimated`.
- `RF-063` El sistema debe emitir resumen de consumo de tokens por fase y total acumulado antes del cierre de cada item.
- `RF-064` Deben definirse presupuestos de tokens orientativos por via (`lite`/`full`) para detectar sobrecoste temprano.
- `RF-065` La skill debe mantener memoria global de costes (cross-project) en el equipo local, sin depender de releer todos los documentos del proyecto.
- `RF-066` Cuando un `PID` alcance `READY`, debe actualizarse al final del documento una tabla de coste de tokens (creacion + modificaciones acumuladas).
- `RF-067` Cuando un `PRD` alcance `DONE`, debe actualizarse al final del documento una tabla de coste de tokens y una seccion adicional de coste de implementacion.
- `RF-068` Debe mantenerse un indice historico por item (`PID`/`PRD`/`Change Contract`) para consulta rapida de costes sin parsing documental.
- `RF-069` Debe existir un registro explicito `actor -> agent-profile` con mission, focus, derechos de decision, checks obligatorios y limites por rol.
- `RF-070` Toda instancia de actor en runtime debe recibir un `agent-context-pack` con `actor_id`, `display_role`, `mission`, `primary_focus`, `decision_rights`, `must_check`, `must_not_do`, `input_refs`, `expected_outputs`, `handoff_expectations`, `parallelism_constraints` y `escalation_target`.
- `RF-071` `A1` debe resolver por fase un `spawn_plan` con roster requerido/opcional, modo de ejecucion (`parallel`/`sequential`/`mixed`) y estrategia de consolidacion.
- `RF-072` `proposer_engineer` no es un actor canonico nuevo: debe modelarse como modo contextual de `A5` o `A7`.
- `RF-073` `QA-Security Engineer` no es un actor canonico nuevo: debe modelarse como modo contextual `qa_security` sobre `A6`.
- `RF-074` Si el host no soporta subagentes reales, el sistema debe preservar equivalencia funcional mediante ejecucion secuencial con contextos separados y outputs atribuibles por actor.
- `RF-075` Todo output multiagente debe registrar `agent_context_id`, `spawn_reason`, `parallel_group` (si aplica) y `base_actor_id` cuando exista modo derivado.
- `RF-076` En cada fase debe quedar explicito que las evaluaciones paralelas pueden consolidarse en paralelo, pero la decision final y el artefacto de cierre se publican secuencialmente en un unico output.
- `RF-077` En la iteracion actual, el catalogo de actores/subagentes debe operar como registro canonico y roster configurable por fase, no como pool dinamico con matching automatico por capacidades.
- `RF-078` La seleccion automatica `tarea -> agente especializado` fuera del roster/routing definido requiere un PRD posterior especifico.
- `RF-079` Durante el estudio de soluciones, el sistema debe abrir `library-evaluation-gate` cuando exista una posible decision de dependencia sobre una capacidad commodity, un protocolo/formato conocido, una superficie sensible de seguridad, una integracion con compatibilidad pesada o una dependencia nueva/actualizada.
- `RF-080` Antes de recomendar una dependencia de terceros, el sistema debe evaluar si existe una opcion `framework-native` o first-party suficientemente adecuada.
- `RF-081` Cuando aplique una decision de dependencia, el `PRD` o `Change Contract` debe registrar un bloque `build-vs-buy` con salida cerrada (`use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search`, `not-applicable`) y evidencia minima de compatibilidad, origen, seguridad y rationale.
- `RF-082` La adopcion positiva `adopt-third-party` solo es valida si existe `committee_vote` unanime de `proposer_engineer`, `Tech Lead` y `QA-Security Engineer`, junto con ruta de version estable salvo `user-risk-override` explicito.
- `RF-083` El gate `PRD:TO REFINE -> PRD:READY` y el handoff a implementacion deben fallar cuando una dependencia recomendada carezca de `build-vs-buy` cerrado, evidencia minima de compatibilidad/origen/seguridad, o unanimidad del comite de dependencias.
- `RF-084` En via `lite`, el `Change Contract` debe incluir bloque `build-vs-buy` cuando exista una decision de dependencia en scope.
- `RF-085` Cuando un handoff o una conversacion multiagente requieran preservar contexto intermedio entre turnos o entre agentes, el sistema puede materializar archivos temporales bajo `.productcoach/tmp/<work-id>/`.
- `RF-086` Todo archivo temporal de contexto multiagente debe declarar como minimo: `context_id`, `phase_state`, `created_by_agent_context_id`, `consumer_actor_ids`, `purpose`, `canonical_refs`, `open_issues`, `expires_when` y `cleanup_owner`.
- `RF-087` Si un handoff o gate depende de contexto temporal, el artefacto activo debe referenciarlo explicitamente mediante `temporary_context_refs`.
- `RF-088` El `receiver_ack` de un handoff con `temporary_context_refs` debe confirmar que los refs fueron consumidos o rechazar el handoff indicando el contexto faltante/invalido.
- `RF-089` Cuando el trabajo incluya validacion visual o runtime, el plan de QA del `PRD` o `Change Contract` debe registrar `qa_validation_mode`, `e2e_validation_status` y `manual_validation_owner`.
- `RF-090` Antes de ejecutar Playwright u otra automatizacion browser/E2E, `A1` o `A6` debe preguntar al usuario si desea esa validacion; solo la aprobacion explicita del usuario permite pasar `e2e_validation_status=approved`. Si el usuario la rechaza, `QA` continua sin E2E automatico y registra los checks manuales pendientes o el owner de esa validacion.
- `RF-091` Una vez consolidada la decision en un artefacto durable o cerrada la transicion/gate correspondiente, los archivos temporales de contexto que ya no sean necesarios deben purgarse de `.productcoach/tmp/<work-id>/`.
- `RF-092` Antes de clasificar, rutear o seleccionar preset, `A1` debe ejecutar `normalizar-entrada` para producir un `intake_packet`.
- `RF-093` El `intake_packet` debe separar campos `explicit`, `inferred`, `unknown` y `contradiction`, preservando solo `source_request_ref` al origen y no texto crudo fuera de un bloque debug no operativo.
- `RF-094` `normalizar-entrada` no debe completar silenciosamente intencion, alcance, criterios de aceptacion, autorizacion de implementacion ni intencion de release/instalacion.
- `RF-095` Las responsabilidades de gobernanza detallada deben vivir en policies cargadas bajo demanda para mantener el top-level de `$product-coach` como kernel de decision.
- `RF-096` Tras normalizar, el `intake_packet` debe ser el input oficial para discovery, routing, presets, handoffs y subskills.
- `RF-097` El prompt crudo no debe usarse como input operativo posterior; en modo debug solo puede aparecer como bloque de auditoria no operativo.
- `RF-098` Deben existir settings `input_normalization_enabled=true` e `input_normalization_debug=false` por defecto.
- `RF-099` Cuando `input_normalization_debug=true`, el prompt crudo puede incluirse solo en un bloque `debug_raw_user_prompt` marcado como ignorado por subskills/agentes.
- `RF-100` El `intake_packet` debe declarar version de schema y formato canonico estable.
- `RF-101` El `intake_packet` debe incluir `settings_effective` con valores resueltos, fuente del override y alcance request-scoped.
- `RF-102` El `intake_packet` no debe incluir campos o decisiones especificas de routing; Product Coach debe derivarlas despues desde el formato route-neutral.
- `RF-103` El `intake_packet` debe usar `field_inventory` con paths estables para campos explicitos, inferidos, desconocidos, contradicciones y asunciones no hechas.
- `RF-104` El `intake_packet` debe incluir `transparency_summary` para preparar la transparencia compacta sin exponer el prompt crudo.

## Requisitos de negocio / no funcionales
- `RN-001` Coherencia: decisiones deben ser consistentes entre negocio, UX y restricciones tecnicas.
- `RN-002` Auditabilidad: toda decision relevante debe tener evidencia verificable.
- `RN-003` Determinismo: ante mismo contexto/evidencia, la salida esperada debe ser estable.
- `RN-004` Compatibilidad host: el modelo debe funcionar en hosts con capacidades diferentes.
- `RN-005` Transparencia: conflictos y compromisos deben quedar explicitamente documentados.
- `RN-006` Eficiencia: el nivel de orquestacion debe ser proporcional a complejidad/riesgo para evitar sobrecoste de proceso.
- `RN-007` Pureza documental: `PID` mantiene foco en problema/negocio y no incorpora decisiones de implementacion de ingenieria.
- `RN-008` Cohesion temporal: para cada PRD debe poder reconstruirse con precision el estado PID de origen, el estado PID objetivo y la evidencia de transicion.
- `RN-009` Portabilidad: la semantica de planner debe mantenerse estable entre entornos (Codex, Cursor u otros) aunque cambie el transporte nativo.
- `RN-010` Disciplina de rol: cada agente debe sostener consistencia con su funcion (producto, UX, factibilidad tecnica, QA), evitando deriva oportunista de criterio entre iteraciones.
- `RN-011` Anti-estancamiento: todo loop de decision/interaccion debe tener umbral maximo y ruta de salida decidible por usuario.
- `RN-012` Congelacion de alcance en iteracion: no se introducen requisitos nuevos en una iteracion de readiness salvo criterio de criticidad documentado.
- `RN-013` Eficiencia de documentacion: para cambios de bajo riesgo se debe minimizar overhead documental sin perder contrato de alcance ni verificabilidad.
- `RN-014` Observabilidad de coste: el consumo de tokens debe ser medible y auditable por item y por fase.
- `RN-015` Persistencia historica: los datos de coste deben poder agregarse a nivel skill (global) y a nivel proyecto (local).
- `RN-016` Parsimonia de actores: el modelo debe preferir overlays contextuales sobre actores existentes antes que ampliar el catalogo canonico.
- `RN-017` Aislamiento contextual: cada subagente debe operar con foco consistente en su rol y sin contaminarse con objetivos de otro actor salvo en la fase de consolidacion.
- `RN-018` Degradacion elegante: la ausencia de soporte nativo de subagentes no debe cambiar semantica de gates, outputs ni ownership.
- `RN-019` Determinismo de roster: la seleccion de agentes en la iteracion actual debe derivar de fase, routing y reglas explicitas, no de matching oportunista entre candidatos equivalentes.
- `RN-020` Higiene de dependencias: las recomendaciones deben priorizar procedencia confiable, compatibilidad versionada, estabilidad y auditabilidad por encima de popularidad superficial o velocidad de adopcion.
- `RN-021` Higiene de contexto temporal: el sistema debe minimizar retencion de contexto intermedio, manteniendolo solo mientras una decision, handoff o transicion dependa realmente de el.
- `RN-022` Fidelidad de entrada: el sistema debe hacer visibles las carencias del prompt de usuario sin convertirlas en requisitos asumidos.
- `RN-023` Eficiencia contextual: el top-level de `$product-coach` debe cargar solo reglas nucleares y delegar detalle de politicas a referencias bajo demanda.

## Decisiones de diseno
- `DD-001` Se adopta modelo de agentes especializados por rol funcional (PO/UX/TL/SWE/Frontend/QA).
- `DD-002` Se adopta separacion estricta entre definicion de problema (`PID`) y definicion/ejecucion de solucion (`PRD`).
- `DD-003` Se adopta comite de resolucion de PRD con ponderacion de votos (`2/1/1`) y regla de unanimidad para gate `READY`.
- `DD-004` Las limitaciones tecnicas tienen prioridad sobre preferencias de negocio/UX cuando una opcion es inviable.
- `DD-005` `Modo automatico` se deshabilita en v2 hasta definicion posterior especifica.
- `DD-006` No se usa `IN_PROGRESS` como estado documental; el progreso activo se modela en runtime.
- `DD-007` Se adopta planificacion incremental: analisis corto inicial y refinamiento por `replan gate` cuando cambie el contexto tecnico.
- `DD-008` Se adopta disciplina `contract-first`: sin output estructurado y `ack` del receptor no hay avance de fase.
- `DD-009` La transicion `READY -> QA` ocurre solo despues de implementacion completa y `code-review-gate` aprobado por `Tech Lead`.
- `DD-010` `PRD:DONE` queda bajo decision explicita del usuario tras reporte de QA.
- `DD-011` Los artefactos operativos en `.productcoach` son efimeros por PRD y se purgan al cerrar a `DONE`.
- `DD-012` Se separa semantica de estado: `PID-state` = madurez de baseline, `PRD-state` = ciclo de cambio.
- `DD-013` Toda evolucion de producto se modela como transicion de baseline via PRD (`from -> to`) con reconciliacion en cierre.
- `DD-014` Se adopta `planner mode` en dos capas: plan global de `Tech Lead` y planes locales de ejecucion por slice.
- `DD-015` Se separa semantica del planner del transporte de IDE: misma estructura y mismos gates con `native-planner` o `text-fallback`.
- `DD-016` Se adopta politica de desempate por estancamiento: tras 3 iteraciones sin unanimidad en readiness, decide usuario mediante aceptacion explicita de riesgo (`user-risk-override`).
- `DD-017` Se adopta marco de `role-discipline + bounded-flexibility`: cada rol conserva su criterio nuclear y negocia alternativas dentro de su ambito.
- `DD-018` Se adopta politica `scope-freeze-by-iteration`: cambios de alcance no criticos se difieren a PRD separado para evitar refinamiento infinito.
- `DD-019` Se adopta politica `decision-supersedes`: no se permite revertir decisiones sin evidencia nueva y traza de impacto.
- `DD-020` Se adopta modelo hibrido de entrega: `lite` para bajo riesgo y `full` para cambios complejos o estructurales.
- `DD-021` El `Change Contract` sustituye al PRD completo en via `lite` como minimo contrato previo verificable.
- `DD-022` La trazabilidad en via `lite` se implementa con `Change Contract` + git commits referenciados + evidencias QA.
- `DD-023` `modo automatico` queda fuera de scope de v2 y se elimina de la operativa hasta nuevo PID/PRD especifico.
- `DD-024` Se adopta telemetria de tokens basada en log operativo por item con preferencia por `usage` nativo y fallback de estimacion cuando no exista.
- `DD-025` Se adopta memoria global de la skill para costes en `~/.codex/skills/product-coach/.metrics` (configurable por variable de entorno).
- `DD-026` La trazabilidad de coste en documentos se materializa con tablas finales actualizadas en transiciones de cierre (`PID:READY`, `PRD:DONE`).
- `DD-027` Se mantiene el roster canonico en `A1..A7`; `proposer_engineer`, `qa_security` y `committee_member` se modelan como overlays contextuales, no como actores nuevos.
- `DD-028` La ejecucion real se modela como instanciacion de subagentes a partir de perfiles de actor + overlays situacionales + `agent-context-pack`.
- `DD-029` La falta de soporte nativo para subagentes se resuelve con emulacion secuencial de los mismos perfiles/contextos y contratos.
- `DD-030` El analisis por rol puede correr en paralelo; la consolidacion de decisiones, votos, handoffs y cierres se mantiene secuencial y trazable.
- `DD-031` `A1` conserva ownership de clasificacion y consolidacion; `A4` conserva ownership de plan global/cierre tecnico; `A6` conserva ownership de validacion/cierre QA.
- `DD-032` Se cierra la iteracion actual con un catalogo/registro de subagentes contextualizados; la evolucion a pool flexible de especialistas con auto-seleccion por capacidades queda diferida a un PRD posterior.
- `DD-033` Se adopta `library-evaluation-gate` con salida `build-vs-buy` auditable y comite de dependencias como politica canonica para decisiones sobre `framework-native` vs terceros vs implementacion propia.
- `DD-034` El contexto intermedio entre agentes se persiste solo de forma temporal en `.productcoach/tmp/<work-id>/` cuando no pueda transportarse con seguridad en el artefacto principal, y debe purgarse tras la consolidacion correspondiente.
- `DD-035` Se separa explicitamente la revision visual post-implementacion de la automatizacion browser/E2E: la primera puede ser obligatoria para `visual_slice`, la segunda queda sujeta a confirmacion explicita del usuario salvo riesgo excepcional documentado.
- `DD-036` Se adopta `normalizar-entrada` como modulo interno obligatorio previo a la orquestacion; su salida es un `intake_packet`, no un prompt enriquecido.
- `DD-037` Se adopta una arquitectura de Product Coach como kernel de decision con policies de gobernanza cargadas bajo demanda.
- `DD-038` Se adopta `intake_packet` como input oficial posterior a normalizacion; el prompt crudo queda limitado a bootstrap y a bloque debug no operativo.
- `DD-039` Se adopta `intake_packet.v1` como contrato versionado route-neutral con `settings_effective`, `field_inventory` y `transparency_summary`; el routing se deriva fuera del packet.

## Matriz fase-agente (alto nivel)

| Fase/estado | Agentes clave | Modo de instanciacion |
|---|---|---|
| `INTAKE:NORMALIZATION` | `A1` + modulo `normalizar-entrada` | `A1` produce `intake_packet` antes de clasificar o rutear |
| `PID:DRAFT` | `PO`, `UX` | `A1` instancia `A2` + `A3`; paralelismo opcional |
| `PID:TO REFINE` | `PO`, `UX` | `A1` mantiene `A2` + `A3`; refinamiento paralelo permitido |
| `PID:READY` | `PO`, `UX`, `QA` (plan de calidad base) | `A1` consolida `A2` + `A3`; `A6` entra para `quality-baseline-plan` |
| `PRD:DRAFT` | `PO`, `UX`, `Tech Lead` | `A1` instancia `A2` + `A3` + `A4`; analisis paralelo, consolidacion secuencial |
| `PRD:TO REFINE` | `PO`, `UX`, `Tech Lead` | mismo roster; overlays `committee_member` cuando aplica gate |
| `PRD:READY` | Comite `PO+UX+Tech Lead` (unanimidad) + plan tecnico `TL` | votos por subagente; `A4` toma ownership del planner global |
| `PRD:QA` | `QA` (foco PID coverage) + soporte `Tech Lead`/`SWE`/`Frontend` | `A6` lidera; `A4/A5/A7` solo si hay fix loop |
| `PRD:DONE` | Usuario decide; `A1` ejecuta cierre documental | sin nuevo paralelismo; cierre secuencial |
| `CHANGE-CONTRACT:LITE` | `PO`, `UX`, `Tech Lead`, `SWE/Frontend`, `QA`, usuario | `A1` instancia roster minimo; `A4` ejecuta y `A6` valida |

## Contrato de handoff entre agentes (obligatorio)
Todo output compartido entre agentes debe incluir:
- `artifact_id`: identificador unico.
- `phase_state`: estado de fase donde se genera.
- `author_agent`: agente emisor.
- `actor_id`: actor canonico del emisor.
- `base_actor_id`: actor base cuando el emisor usa un overlay contextual.
- `agent_context_id`: identificador del contexto concreto usado por el subagente.
- `spawn_reason`: motivo por el que ese actor/contexto fue activado.
- `parallel_group`: grupo paralelo al que pertenece cuando aplica.
- `input_refs`: referencias a outputs consumidos.
- `decision_summary`: propuesta o conclusion principal.
- `assumptions`: supuestos explicitos.
- `acceptance_mapping`: RF/RN/UC impactados.
- `impacted_code_scope`: modulos/ficheros/zonas tecnicas afectadas (si aplica).
- `risks`: lista priorizada.
- `confidence`: valor `0..1`.
- `open_issues`: bloqueos o dudas pendientes.
- `requested_action`: accion esperada del receptor.
- `vote_record`: votos por agente cuando aplique (`PO`, `UX`, `Tech Lead`).
- `unanimity_result`: `pass`/`fail` cuando aplique en gate de readiness.
- `exchange_artifact_path`: ruta en `.productcoach/exchanges/<prd-id>/` cuando se intercambian ficheros entre agentes.
- `temporary_context_refs`: rutas en `.productcoach/tmp/<work-id>/` cuando exista contexto intermedio necesario para el receptor.
- `cleanup_condition`: condicion bajo la cual los `temporary_context_refs` deben eliminarse o promoverse a artefacto durable.
- `qa_validation_mode`: `manual-user-validation` / `targeted-non-e2e` / `automated-e2e` / `mixed` cuando el artifacto entre o salga de implementacion/QA.
- `e2e_validation_status`: `ask-user` / `approved` / `declined` / `not-applicable`.
- `manual_validation_owner`: `user` / `qa` / `shared` / `n/a`.
- `change_contract_id`: obligatorio cuando la via activa es `lite`.
- `token_usage_ref`: ruta al registro de consumo de tokens del item de trabajo.

Reglas:
- No hay trabajo valido sobre output sin `input_refs` y `requested_action`.
- Todo receptor debe responder con `receiver_ack`:
  - `accepted`
  - `rejected_with_reason`
- Si existen `temporary_context_refs`, el `receiver_ack` debe confirmar consumo de esos refs o rechazar explicitamente el handoff por contexto faltante/invalido.
- Ningun receptor puede ejecutar Playwright o automatizacion browser/E2E si `e2e_validation_status` es distinto de `approved`.
- Si un output critico se rechaza, vuelve al emisor y se registra decision en `.productcoach/decision-logs`.
- Si hay voto negativo en gate de readiness, el output debe marcar `unanimity_result=fail` y abrir pregunta bloqueante al usuario.
- Si se requiere intercambio de archivos entre agentes, usar `.productcoach/exchanges/<prd-id>/`.

## Politica de contexto temporal multiagente
Usar archivos temporales en `.productcoach/tmp/<work-id>/` solo cuando el contexto no quepa de forma segura en el artefacto principal y siga siendo necesario entre agentes o entre iteraciones de un gate.

Subrutas recomendadas:
- `.productcoach/tmp/<work-id>/handoff-context/` para bundles temporales de handoff entre `A1/A4/A5/A7/A6`.
- `.productcoach/tmp/<work-id>/committee-context/` para notas intermedias de comite, rebuttals o preparacion de `vote_record` / `dissent-summary`.

Contenido minimo por archivo temporal:
- `context_id`
- `phase_state`
- `created_by_agent_context_id`
- `consumer_actor_ids`
- `purpose`
- `canonical_refs`
- `open_issues`
- `expires_when`
- `cleanup_owner`

Reglas:
- El contenido duradero debe consolidarse en `decision-logs`, `exchanges` o artefactos canonicos; el archivo temporal no sustituye al artefacto final.
- Si un handoff o una conversacion de comite deja de depender del contexto temporal, ese archivo debe eliminarse sin esperar al cierre total del PRD.
- Si el contexto temporal sigue siendo necesario para una iteracion posterior del mismo gate, debe mantenerse referenciado por el artefacto activo y revisarse de nuevo en la siguiente consolidacion.

## Contrato de contexto de agente (obligatorio)
Toda instancia operativa de actor debe definir como minimo:
- `agent_context_id`
- `actor_id`
- `base_actor_id` cuando aplique overlay
- `display_role`
- `mission`
- `primary_focus`
- `decision_rights`
- `must_check`
- `must_not_do`
- `input_refs`
- `expected_outputs`
- `handoff_expectations`
- `parallelism_constraints`
- `escalation_target`

Reglas:
- No se permite activar un subagente sin `mission`, `primary_focus` y `expected_outputs`.
- Un overlay no cambia el lineage del actor base; solo ajusta foco y checks.
- Si dos instancias paralelas comparten contrato o hotspot, debe declararse la dependencia o abrir `replan gate`.

## Politica de Planner Mode (interoperable entre IDEs)
### Capas
- `global planner`: ownership de `Tech Lead` en `PRD:READY` para definir estrategia completa (`task-graph-plan`).
- `local planner`: ownership de cada agente ejecutor (`SWE/Frontend`) para su slice concreta.

### Activacion
- `global planner`: obligatorio en toda implementacion.
- `local planner`: obligatorio si hay paralelismo/handoff o `R >= 5`.
- `local planner`: opcional en flujo simple (`R <= 4`, una sola slice, sin handoff).

### Contrato comun de planner (host-agnostico)
Todo plan (`global` o `local`) debe incluir:
- `planner_scope`: `global` o `local`.
- `plan_id`
- `owner_agent`
- `plan_steps` con `step_id`, `description`, `dependencies`, `status`.
- `boundary`
- `done_criteria`
- `deferred_items`
- `cross_task_exceptions`
- `reconciliation_notes`

Estados de `plan_steps`:
- `pending`
- `in_progress`
- `completed`

### Transporte en runtime
- Preferir planner nativo del host/IDE cuando exista.
- Si no existe, usar representacion textual manteniendo el mismo contrato.
- Reportar siempre `planner_transport` y motivo de fallback si aplica.

### Gates
- No iniciar ejecucion tecnica sin `global planner` aprobado.
- No cerrar una slice sin `local planner` reconciliado cuando sea obligatorio.
- No pasar `PRD:READY -> PRD:QA` sin reconciliacion del `global planner` y cierre de planes locales obligatorios.

## Matriz de interaccion detallada por fase/estado

Regla transversal:
- Toda mencion de `A1..A7` en las secuencias siguientes implica una instancia contextualizada mediante `agent-context-pack`; si el host no soporta subagentes reales, `A1` debe emular la misma secuencia con outputs separados por actor.

### `PID:DRAFT`
- Owner: `A2` + `A3` (orquesta `A1`).
- Secuencia de interaccion:
  1. `A2` (PO) emite `product-problem-brief` (problema, impacto, objetivo de negocio).
  2. `A3` (UX) emite `user-problem-context` (flujos actuales, fricciones, contexto de uso).
  3. `A1` consolida en `pid-draft-pack` sin aportes de ingenieria.
- Handoff principal: `A1 -> A2/A3` para revision en `PID:TO REFINE`.
- Bloqueos: objetivo ambiguo, alcance difuso, ausencia de criterio de exito de negocio.
- Salida minima: `pid-draft-pack` + `receiver_ack` de `A2/A3`.

### `PID:TO REFINE`
- Owner: `A2` + `A3` (orquesta `A1`).
- Interaccion:
  1. Revision cruzada de `pid-draft-pack` por `A2/A3`.
  2. `A1` agrupa contradicciones en `refinement-issue-list`.
  3. `A2/A3` resuelven gaps de negocio y experiencia.
  4. `A1` publica `pid-refined-pack`.
- Paralelismo permitido: revision de sub-secciones PID entre `A2` y `A3`.
- Handoff principal: `A1 -> A2/A3` para gate de `PID:READY`.
- Bloqueos: issues criticos abiertos, criterios de exito no medibles, contradicciones de alcance.
- Salida minima: `pid-refined-pack` + trazabilidad RF/RN/UC.

### `PID:READY`
- Owner: `A1` Product Coach.
- Interaccion:
  1. `A2` valida valor de negocio y completitud funcional.
  2. `A3` valida usabilidad y consistencia de flujos.
  3. `A6` crea `pid-quality-baseline-plan` (matriz de cobertura de requisitos PID para futuros PRDs).
  4. `A1` emite `pid-ready-baseline`.
- Handoff principal: habilita creacion/refinamiento de `PRD`.
- Bloqueos: `rejected_with_reason` de `A2/A3`, o ausencia de `pid-quality-baseline-plan`.
- Salida minima: `pid-ready-baseline` + sign-off `PO/UX` + `pid-quality-baseline-plan`.

### `PRD:DRAFT`
- Owner: `A1` Product Coach.
- Secuencia de interaccion:
  1. `A2` emite `prd-scope-intent`.
  2. `A3` emite `prd-ux-delta-pack`.
  3. `A4` emite `technical-constraints-and-risks`.
  4. `A1` consolida en `prd-draft-pack` con `confidence` inicial.
- Handoff principal: `A1 -> A2/A3/A4` para `PRD:TO REFINE`.
- Bloqueos: falta de mapeo PID->PRD, alcance sin fronteras, riesgos sin owner, confidence insuficiente.
- Salida minima: `prd-draft-pack` con trazabilidad a PID.

### `PRD:TO REFINE`
- Owner: `A1` Product Coach.
- Interaccion:
  1. `A2/A3/A4` refinan estrategia y cobertura parcial/total del PID, manteniendo `role-discipline`:
     - `A2` prioriza impacto de negocio/alcance,
     - `A3` prioriza calidad de experiencia/usabilidad,
     - `A4` prioriza factibilidad tecnica/riesgo de implementacion.
  2. `A1` incrementa `vote_iteration_count` y ejecuta gate de votacion de readiness:
     - registra `vote_record` (`PO=1`, `UX=1`, `TL=2`),
     - calcula `weighted_result`,
     - calcula `unanimity_result`.
  3. Si `unanimity_result=fail` y `vote_iteration_count < 3`, `A1` mantiene estado en `PRD:TO REFINE`, baja confianza y abre pregunta bloqueante al usuario.
  4. Si `unanimity_result=fail` y `vote_iteration_count = 3`, `A1` presenta al usuario:
     - `dissent-summary` por rol,
     - consecuencias de seguir sin unanimidad,
     - riesgos aceptados/no aceptados.
  5. Si usuario activa `user-risk-override=accept`, `A1` registra excepcion y emite `prd-ready-candidate-with-risk`.
  6. Si `unanimity_result=pass`, `A1` emite `prd-ready-candidate`.
- Paralelismo permitido: refinamiento de secciones PRD entre `A2/A3/A4`; votacion final secuencial.
- Handoff principal:
  - con unanimidad: `A1 -> PRD:READY`,
  - sin unanimidad: solo con `user-risk-override=accept`, `A1 -> PRD:READY`.
- Bloqueos: voto negativo sin resolver (<3 iteraciones), conflictos no resueltos, confidence bajo umbral, o usuario no acepta riesgo en iteracion 3.
- Salida minima: `prd-refined-pack` + `vote_record` + `unanimity_result` + `vote_iteration_count`.

### `PRD:READY`
- Owner: `A4` Tech Lead (orquestado por `A1`).
- Interaccion:
  1. Entrada permitida con:
     - `unanimity_result=pass`, o
     - `user-risk-override=accept` tras tercera iteracion sin unanimidad.
  2. `A4` genera `task-graph-plan` con:
     - `foundation` (contratos/bases compartidas),
     - `parallel` (slices independientes para `A5/A7`),
     - `integration` (integracion y validacion final).
  3. `A4` calcula coeficiente `R = impacto + acoplamiento + incertidumbre + concurrencia` (cada factor `0..3`).
  4. Segun `R`, `A4` define ejecucion:
     - `0..4`: flujo simple (1 stream, sin paralelismo fuerte).
     - `5..8`: paralelismo moderado (hasta 2 streams).
     - `9..12`: paralelismo alto (multiples agentes `SWE/Frontend`).
  5. Si el usuario no solicita explicitamente implementar, `A1` mantiene `PRD:READY`.
  6. Con solicitud explicita de implementacion (en lenguaje natural), `A5/A7` (con multiplicidad opcional) implementan slices asignadas.
  7. Si cambia contrato compartido, se activa `replan gate` y se pausa lo dependiente.
  8. `A4` ejecuta `code-review-gate` obligatorio.
  9. Si `code-review-gate=fail`, vuelve a implementacion (paso 6).
  10. Si `code-review-gate=pass`, `A1` ejecuta transicion automatica `PRD:READY -> PRD:QA`.
- Paralelismo permitido: solo tras completar `foundation`.
- Handoff principal:
  - `A1` mantiene en `PRD:READY` hasta solicitud explicita de usuario para implementar.
  - `A1 -> PRD:QA` solo despues de implementacion + `code-review-gate=pass`.
- Bloqueos: falta de `task-graph-plan`, tareas sin ownership, `code-review-gate=fail`.
- Salida minima: `implementation-report` + `code-review-gate=pass`.

### `PRD:QA`
- Owner: `A6` QA (orquestado por `A1`).
- Entrada de estado: transicion automatica desde `PRD:READY` tras `code-review-gate=pass`.
- Interaccion:
  1. `A6` define estrategia de validacion contra `pid-quality-baseline-plan` y criterios del PRD, registrando `qa_validation_mode`, `e2e_validation_status` y `manual_validation_owner` cuando aplique.
  2. Antes de lanzar Playwright o cualquier automatizacion browser/E2E, `A1` o `A6` pregunta al usuario si desea esa validacion.
  3. Si el usuario rechaza E2E, `A6` continua con el path acordado (`targeted-non-e2e` o `manual-user-validation`) y registra checks manuales pendientes o evidencia esperada.
  4. `A6` emite `qa-findings-report` con foco en cobertura de requisitos del PID y en el modo de validacion realmente ejecutado.
  5. `A1` presenta informe al usuario con estado, hallazgos, gaps y dudas abiertas.
  6. Si hay findings no resueltos, `A1` reruta a loop de implementacion (`PRD:READY`).
  7. Si no hay bloqueos criticos, `A1` solicita decision de cierre al usuario.
- Bloqueos: hallazgos severidad alta, regresiones, cobertura PID incompleta, informacion faltante.
- Salida minima: `qa-findings-report` + `qa_validation_mode` + `e2e_validation_status` + `manual_validation_owner` + `qa-closure-recommendation`.

### `PRD:DONE`
- Owner: usuario (ejecucion documental por `A1`).
- Interaccion:
  1. Usuario revisa reporte QA y evidencia de pruebas/manual checks segun el `qa_validation_mode` acordado.
  2. Usuario decide cierre (`approve`/`not yet`).
  3. Si `approve`, `A1` cierra PRD y sincroniza PID cuando aplique.
  4. Si `approve`, `A1` purga artefactos operativos de ese PRD en:
     - `.productcoach/decision-logs/<prd-id>/`
     - `.productcoach/exchanges/<prd-id>/`
     - `.productcoach/tmp/<prd-id>/`
  5. Si `not yet`, `A1` mantiene en `PRD:QA` o devuelve a `PRD:READY` segun gap.
- Regla documental: `PRD:DONE` es inmutable salvo erratas editoriales.
- Salida minima: `prd-closeout-report` + evidencia de aprobacion de usuario + `cleanup-report`.

### `CHANGE-CONTRACT:LITE` (sin PRD completo)
- Owner: `A1` Product Coach (orquesta); `A4` Tech Lead (ejecucion tecnica).
- Entrada:
  - `R <= 4`,
  - sin disparadores de `full`,
  - `Change Contract` creado y aceptado.
- Interaccion:
  1. `A1` consolida `change-contract-draft` con `A2/A3/A4`.
  2. `A4` valida factibilidad y trazabilidad tecnica minima.
  3. Usuario aprueba contrato y habilita implementacion.
  4. `A4` activa planner global minimo; `A5/A7` ejecutan cambios.
  5. `A4` completa `code-review-gate`.
  6. `A6` valida cobertura contra `PID` + `Change Contract` usando el `qa_validation_mode` acordado; Playwright/E2E solo si el usuario lo aprueba explicitamente.
  7. Usuario decide cierre (`close-lite-change=yes/no`).
- Salida minima:
  - `change-contract-final`,
  - `implementation-report`,
  - `qa-findings-report`,
  - `qa_validation_mode`,
  - `e2e_validation_status`,
  - `manual_validation_owner`,
  - `close-lite-report`.

## Protocolo Tech Lead de particion y replan (criterios de activacion)
- Aplica solo en implementacion (`PRD:READY`), nunca en definicion de PID.
- El `Tech Lead` debe emitir un `task-graph-plan` inicial antes de delegar ejecucion.
- El plan inicial debe incluir: `foundation`, `parallel slices`, `integration`, ownership y fronteras por archivo/modulo.
- Activar particion en slices cuando exista al menos una condicion:
  - multiples modulos afectados,
  - contratos compartidos entre equipos,
  - necesidad de paralelismo por `R >= 5`.
- Activar `replan gate` inmediatamente cuando ocurra alguno:
  - cambio de contrato compartido (API, tipos, schema, estado),
  - descubrimiento de dependencia no planificada,
  - conflicto entre slices que invalida supuestos iniciales.
- Durante `replan gate`, se pausan slices dependientes hasta nuevo `task-graph-plan` confirmado.
- Ningun agente puede sobrescribir decisiones de otro sin `committee-decision-log` (fase PRD) o `replan gate` (implementacion).
- Todo paso de estado exige `receiver_ack` de los agentes de sign-off definidos para ese estado.

## Politica de coste/tokens (score R para elegir flujo)
- Objetivo: minimizar sobrecoste de coordinacion manteniendo calidad.
- Definicion de score:
  - `R = impacto + acoplamiento + incertidumbre + concurrencia`.
  - Cada dimension se puntua `0..3`; rango total `R=0..12`.
- Seleccion de flujo por `R`:
  - `R=0..4`: `via lite` con `Change Contract` (sin PRD completo), salvo disparadores de `full`.
  - `R=5..8`: `via full` con `PRD` y paralelismo moderado (`local planner` obligatorio por slice).
  - `R=9..12`: `via full` con `PRD` y paralelismo alto (particion estricta + checkpoints de integracion reforzados).
- Regla de override de complejidad:
  - si aparece cualquier disparador de `full`, usar `via full` aunque `R <= 4`.
- Regla economica: si el coste estimado de coordinacion supera el coste estimado de retrabajo, degradar al flujo mas simple que mantenga riesgos bajo control.
- Regla minima fija: el `global planner` de `Tech Lead` es siempre obligatorio, independientemente de `R`.
- Presupuestos orientativos por item:
  - `lite`: `TOKEN_BUDGET_LITE=8000`.
  - `full` moderado (`R=5..8`): `TOKEN_BUDGET_FULL_MOD=20000`.
  - `full` alto (`R=9..12`): `TOKEN_BUDGET_FULL_HIGH=35000`.
- Telemetria operativa obligatoria:
  - registrar consumo por fase en `.productcoach/metrics/<work-id>/token-usage-log.csv`,
  - registrar resumen por item en `.productcoach/metrics/work-index.csv`,
  - replicar eventos/resumen en memoria global de la skill (`~/.codex/skills/product-coach/.metrics/`),
  - usar `usage_source=native` cuando el runtime entregue `usage`,
  - usar `usage_source=estimated` con `estimation_method` cuando no exista `usage` nativo.
- Publicacion documental obligatoria:
  - en `PID:READY`, actualizar `Tabla de Coste de Tokens` al final del PID,
  - en `PRD:DONE`, actualizar `Tabla de Coste de Tokens` + `Coste de Implementacion (Tokens)` al final del PRD.
- Trigger de control de sobrecoste:
  - si el consumo acumulado supera el presupuesto de la via en `>20%`, abrir decision al usuario:
    - continuar sin cambios,
    - simplificar flujo (reducir orquestacion),
    - partir trabajo en nuevo item.

## Tabla de decision automatica (`lite` vs `full`)
### Inputs minimos
- `R` (`0..12`): complejidad agregada.
- `full_trigger_present` (`true/false`): existe disparador estructural de `full`.
- `critical_unknowns` (entero): dudas bloqueantes sin resolver.
- `est_tokens_lite`: estimacion tokens de ruta `PID -> Change Contract -> implementacion`.
- `est_tokens_full`: estimacion tokens de ruta `PID -> PRD -> implementacion`.
- `rework_prob_lite` (`0..1`): probabilidad de retrabajo en `lite`.
- `rework_prob_full` (`0..1`): probabilidad de retrabajo en `full`.
- `est_rework_tokens_lite`: coste estimado de retrabajo si falla `lite`.
- `est_rework_tokens_full`: coste estimado de retrabajo si falla `full`.
- `is_reimplementation` (`true/false`): es una recuperacion de cambio perdido.
- `reimpl_evidence_quality` (`high|medium|low`): calidad de evidencia tecnica disponible para reimplementar.

### Funcion de coste esperado
- `E_lite = est_tokens_lite + (rework_prob_lite * est_rework_tokens_lite)`.
- `E_full = est_tokens_full + (rework_prob_full * est_rework_tokens_full)`.
- Margen anti-ruido: `DELTA_SWITCH = 0.15` (15%).

### Reglas de decision (ordenadas)
| Prioridad | Condicion | Decision automatica | Accion |
|---|---|---|---|
| `D1` | `critical_unknowns > 0` | `blocked-needs-clarification` | no enrutar implementacion; resolver preguntas |
| `D2` | `full_trigger_present=true` | `full` | crear/usar PRD completo |
| `D3` | `R >= 5` | `full` | crear/usar PRD completo |
| `D4` | `is_reimplementation=true` y `reimpl_evidence_quality=high` y sin `D2/D3` | `lite` | usar `Change Contract` |
| `D5` | `is_reimplementation=true` y `reimpl_evidence_quality=low` | `full` | PRD para reconstruir alcance/aceptacion |
| `D6` | `E_lite <= E_full * (1 - DELTA_SWITCH)` | `lite` | `Change Contract` + implementacion |
| `D7` | `E_full < E_lite * (1 - DELTA_SWITCH)` | `full` | PRD + implementacion |
| `D8` | diferencia dentro de banda `+-15%` | `lite` por defecto | minimizar overhead documental |
| `D9` | proyeccion `tokens > 120%` del budget de via | `user_decision_required` | continuar/simplificar/partir item |

### Output obligatorio del decisor
- `selected_flow`: `lite`/`full`/`blocked-needs-clarification`/`user_decision_required`.
- `decision_rule_id`: `D1..D9`.
- `decision_inputs_snapshot`: valores usados para decidir.
- `decision_cost_estimate`: `E_lite`, `E_full`, `delta_pct`.
- `token_budget_ref`: presupuesto aplicado segun via.

## Reglas de paralelismo para minimizar errores
- El paralelismo tecnico se habilita solo tras `task-graph-plan` valido.
- Todo paralelismo debe mantener trazabilidad `PID -> PRD -> task -> output`.
- Las slices paralelas deben cerrar con `local planner` reconciliado cuando sea obligatorio por regla de `R`.

## Politica anti-bucle de interaccion entre agentes
- `L-001` Readiness vote loop:
  - umbral: `MAX_VOTE_ITERATIONS=3`,
  - salida: en iteracion 3 sin unanimidad, decision de usuario con `user-risk-override`.
- `L-002` Replan loop:
  - umbral: `MAX_REPLAN_CYCLES=3` por mismo contrato compartido,
  - salida: congelar contrato temporalmente y escalar decision al usuario.
- `L-003` QA-fix ping-pong (`READY <-> QA`):
  - umbral: `MAX_QA_FIX_CYCLES=3` sobre el mismo finding raiz,
  - salida: abrir decision de alcance al usuario (seguir, recortar scope o abrir nuevo PRD).
- `L-004` `receiver_ack` rejection loop:
  - umbral: `MAX_ACK_REJECTIONS=2` para el mismo artifact_id,
  - salida: mediacion de `A1` + decision de usuario si persiste.
- `L-005` Clarification-question loop:
  - umbral: `MAX_QUESTION_ROUNDS=4` sin aumento de confianza,
  - salida: proponer opciones cerradas al usuario y forzar seleccion explicita.
- `L-006` Scope-creep refinement loop (`TO REFINE`):
  - umbral: `MAX_SCOPE_EXPANSIONS=2` en el mismo PRD sin cambio de criticidad,
  - salida: congelar alcance de iteracion y mover extras a nuevo PRD.
- `L-007` Decision-reversal loop:
  - umbral: `MAX_DECISION_REVERSALS=2` sobre mismo tema sin evidencia nueva,
  - salida: exigir registro `supersedes` con evidencia o escalar arbitraje al usuario.
- `L-008` Hotspot-collision loop (paralelismo):
  - umbral: `MAX_HOTSPOT_COLLISIONS=2` sobre mismo archivo/contrato,
  - salida: ownership unico temporal + integracion secuencial de slices afectadas.
- `L-009` Evidence-demand loop:
  - umbral: `MAX_EVIDENCE_ROUNDS=2` sin evidencia incremental verificable,
  - salida: cerrar debate tecnico y escalar decision de riesgo al usuario.
- `L-010` Acceptance-criteria churn loop:
  - umbral: `MAX_POST_READY_AC_CHANGES=1` tras entrar en implementacion,
  - salida: mantener alcance actual y abrir PRD adicional para nuevos criterios.

## Riesgos
- `R-001` Ambiguedad en "imposibilidad tecnica".
  - Prevencion en PID: exigir evidencia tecnica minima para voto negativo del `Tech Lead` (restriccion, impacto, alternativa).
  - Mitigacion en PRD: registrar `committee-decision-log` y bloquear `READY` sin evidencia.
  - Trigger: voto negativo sin justificacion verificable.
- `R-002` Bloqueo recurrente por falta de unanimidad en gate `PRD:READY`.
  - Prevencion en PID: exigir propuesta de alternativa en todo voto negativo (`PO/UX/TL`).
  - Mitigacion en PRD: iterar hasta 3 votaciones; en la tercera sin unanimidad, presentar consecuencias y permitir `user-risk-override` del usuario.
  - Trigger: `unanimity_result=fail` en tres ciclos consecutivos.
- `R-003` Sobrecoste de proceso/tokens por sobreorquestacion.
  - Prevencion en PID: politica explicita de `R` para escalar nivel de orquestacion.
  - Mitigacion en PRD: aplicar flujo simple en `R=0..4`, moderado en `R=5..8`, alto en `R=9..12`.
  - Trigger: ratio de coordinacion > ratio de implementacion en una iteracion.
- `R-004` Colisiones tecnicas durante paralelismo.
  - Prevencion en PID: exigir `task-graph-plan` con ownership y fronteras por slice.
  - Mitigacion en PRD: activar `replan gate` al cambiar contratos compartidos y pausar dependientes.
  - Trigger: conflicto de merge/contrato o invalidacion de una slice paralela.
- `R-005` Drift entre `PID`, `PRD` y codigo implementado.
  - Prevencion en PID: trazabilidad obligatoria `PID -> PRD -> outputs`.
  - Mitigacion en PRD: chequeo de trazabilidad en `READY`, `QA` y cierre `DONE`.
  - Trigger: requisito PID sin cobertura en PRD/QA report.
- `R-006` QA valida contra PRD pero no contra PID.
  - Prevencion en PID: `pid-quality-baseline-plan` obligatorio en `PID:READY`.
  - Mitigacion en PRD: `qa-findings-report` con seccion de cobertura PID por requisito.
  - Trigger: finding de "implemented but not aligned with PID".
- `R-007` Artefactos operativos `.productcoach` sin limpieza al cerrar.
  - Prevencion en PID: definir carpetas por `prd-id` y limpieza obligatoria en `PRD:DONE`.
  - Mitigacion en PRD: generar `cleanup-report` como salida minima de cierre.
  - Trigger: residuos en `.productcoach/*/<prd-id>/` tras `DONE`.
- `R-008` Divergencia de comportamiento entre hosts/runtimes.
  - Prevencion en PID: protocolo funcional unico independiente del transporte de UI.
  - Mitigacion en PRD: fallback secuencial y reporte de `question_transport`.
  - Trigger: resultado distinto para mismo contexto entre hosts.
- `R-009` Bucle de `replan gate` por contrato compartido inestable.
  - Prevencion en PID: ownership explicito de contrato y versionado.
  - Mitigacion en PRD: `MAX_REPLAN_CYCLES=3` + congelacion temporal + decision de usuario.
  - Trigger: tercer `replan` consecutivo sobre el mismo contrato.
- `R-010` Ping-pong `READY <-> QA` sobre el mismo finding.
  - Prevencion en PID: definir causa raiz y test de no-regresion por finding.
  - Mitigacion en PRD: `MAX_QA_FIX_CYCLES=3`, luego decision de usuario de alcance.
  - Trigger: tercer ciclo de fix sobre mismo finding.
- `R-011` Rechazo repetido de handoff (`receiver_ack=rejected_with_reason`).
  - Prevencion en PID: contrato de artifact completo y ownership claro.
  - Mitigacion en PRD: mediacion `A1` tras 2 rechazos y escalado a usuario si continua.
  - Trigger: tercer rechazo del mismo `artifact_id`.
- `R-012` Refinamiento infinito por expansion de alcance durante `PRD:TO REFINE`.
  - Prevencion en PID: `scope-freeze-by-iteration` y regla de criticidad.
  - Mitigacion en PRD: `MAX_SCOPE_EXPANSIONS=2` y derivacion a nuevo PRD.
  - Trigger: tercera incorporacion consecutiva de alcance no critico.
- `R-013` Inestabilidad por reversiones repetidas de decision entre agentes.
  - Prevencion en PID: regla `decision-supersedes` con evidencia nueva obligatoria.
  - Mitigacion en PRD: `MAX_DECISION_REVERSALS=2` y arbitraje del usuario.
  - Trigger: tercer cambio de postura sobre el mismo tema sin evidencia incremental.
- `R-014` Bloqueo por peticiones recursivas de evidencia sin convergencia.
  - Prevencion en PID: contrato minimo de evidencia por objecion.
  - Mitigacion en PRD: `MAX_EVIDENCE_ROUNDS=2` + decision de usuario.
  - Trigger: tercera ronda pidiendo evidencia equivalente.
- `R-015` Deriva de objetivos por cambios tardios de criterios de aceptacion.
  - Prevencion en PID: checklist de aceptacion congelado al entrar en implementacion.
  - Mitigacion en PRD: permitir maximo un cambio post-`READY`; resto en nuevo PRD.
  - Trigger: segunda solicitud de cambio de criterio tras `READY`.
- `R-016` Falsa seguridad al eliminar PRD completo en cambios que requerian `full`.
  - Prevencion en PID: matriz de disparadores `full` + validacion obligatoria por `Tech Lead`.
  - Mitigacion en PRD: rechazar `via lite` y forzar creacion de PRD cuando un disparador esta activo.
  - Trigger: deteccion de disparador `full` durante ejecucion `lite`.
- `R-017` Trazabilidad insuficiente en via `lite` por commits sin referencia de contrato.
  - Prevencion en PID: `change_contract_id` obligatorio en commits de implementacion.
  - Mitigacion en PRD: bloquear cierre si falta enlace commit <-> contrato.
  - Trigger: diff sin rastro a `change_contract_id`.
- `R-018` Medicion de tokens inconsistente por mezcla de datos nativos y estimados.
  - Prevencion en PID: exigir `usage_source` y `estimation_method` por registro.
  - Mitigacion en PRD: reportar resumen separado `native` vs `estimated` antes de cierre.
  - Trigger: cierre sin desglose de fuente de medicion.
- `R-019` Deriva entre memoria global y memoria local del proyecto.
  - Prevencion en PID: escritura dual en ambos indices (`work-index` local + `global-work-summary`).
  - Mitigacion en PRD: reconciliacion periodica y alertar diferencias por `work_id`.
  - Trigger: totales distintos para mismo item entre indice local y global.
- `R-020` Documento cerrado sin tabla de coste actualizada.
  - Prevencion en PID: obligar `finalize` en transiciones `PID:READY` y `PRD:DONE`.
  - Mitigacion en PRD: bloquear cierre hasta insertar tablas de coste.
  - Trigger: ausencia de seccion `Tabla de Coste de Tokens` o `Coste de Implementacion` cuando aplique.

## Dependencias
- Definicion PRD v2 para detallar interacciones, protocolos y criterios operativos por fase.
- Ajustes de skillset/documentacion para reflejar decisiones de v2.

## Criterios de exito del PID
- Existe definicion canonica del objetivo v2 y sus limites.
- Existe catalogo de agentes y reglas de arbitraje acordadas.
- Existe decision explicita sobre estado de `modo automatico` en v2 (deshabilitado).
- Existe politica hibrida operativa (`lite`/`full`) con criterios de seleccion verificables.
- Existe telemetria de tokens por item y fase con fuente de medicion auditada (`native`/`estimated`).
- Existe memoria global de costes de la skill y tablas de coste actualizadas en cierre de PID/PRD.
- El PID habilita PRD(s) posteriores sin contradicciones de alcance.

## Tabla de Coste de Tokens
- `status`: `pending-finalize`
- Esta seccion se actualiza automaticamente al transicionar el PID a `READY` usando:
  - `.productcoach/tools/token_meter.py finalize --work-type pid --doc-path <PID.md>`
