# PRD - Product Coach Third-Party Library Evaluation (01)

## Metadata
- id: `PRD-product-coach-third-party-library-evaluation-01`
- slug: `product-coach-third-party-library-evaluation`
- sequence: `01`
- estado: `DONE`
- owner: `product-coach`
- fecha: `2026-03-09`
- pid_baseline_from: `docs/product/v2/PID.md@2026-02-27`
- pid_baseline_to: `docs/product/v2/PID.md@2026-03-17`
- coverage_delta: `parcial` (estrategia de solucion y evaluacion de dependencias de terceros durante definicion/refinamiento de PRD y Change Contract)

## Resumen
Incorporar en `product-coach` una politica explicita de `build-vs-buy` con filtro de confianza para que, durante el estudio de soluciones funcionales, se busquen y evaluen librerias de terceros viables antes de proponer implementaciones propias para funcionalidades habituales.

La politica debe aprovechar librerias maduras cuando aporten valor claro, pero bloquear recomendaciones basadas en opciones poco probadas, versiones inestables o proyectos de origen dudoso.

## Objetivo de cambio
Que el skill:
- evalue primero si existe una libreria de terceros adecuada cuando el problema corresponda a una capacidad comun o recurrente,
- valide su viabilidad con evidencia suficiente antes de recomendar adopcion,
- descarte opciones inmaduras, inseguras o con confianza insuficiente,
- mantenga la implementacion propia como alternativa valida cuando no exista una libreria que pase el filtro.

## Resultado esperado
- Resultado de negocio: reducir implementaciones propias evitables y disminuir la probabilidad de introducir dependencias de baja confianza.
- Resultado para el sistema: toda estrategia de solucion aplicable deja evidencia `build-vs-buy` suficiente para justificar adopcion de libreria o implementacion propia.
- Resultado para el usuario: la recomendacion final llega con rationale mas robusto y con riesgos de dependencia explicitados antes de implementar.

## Contexto
El runtime v2 ya obliga a estudiar estrategia de solucion durante la definicion/refinamiento del cambio, pero no explicita un criterio `build-vs-buy-first` con guardrails de confianza para dependencias de terceros.

Eso deja dos fallos posibles:
- ir demasiado rapido a implementacion propia para capacidades que ya existen de forma robusta en el ecosistema,
- introducir dependencias de baja calidad o procedencia dudosa por no aplicar un filtro minimo de viabilidad.

## Alcance incluido
- Definir una regla de evaluacion previa de librerias de terceros en el estudio de soluciones funcionales.
- Definir criterios minimos de viabilidad para aceptar o descartar una libreria candidata.
- Exigir trazabilidad de la decision `usar libreria` vs `implementar internamente`.
- Endurecer el gate de readiness cuando una estrategia dependa de una libreria de terceros.
- Preparar los cambios futuros de runtime para que `SKILL.md`, playbook, presets y modulos internos apliquen la politica.

## Alcance excluido
- Instalar dependencias localmente en esta iteracion.
- Cambiar el modelo canonico `PID`/`PRD`/`Change Contract`.
- Forzar el uso de librerias de terceros cuando no exista una opcion que pase el filtro.
- Ejecutar en esta iteracion cambios de runtime fuera de `docs/product/v2/**` y `.productcoach/**`.
- Automatizar escaneo de seguridad o instalacion de paquetes como parte de este PRD de definicion.

## Restricciones y no objetivos
- La evaluacion debe priorizar evidencia verificable antes que intuicion o popularidad superficial.
- Debe evitarse la adopcion por defecto de versiones `alpha`, `beta`, `rc`, `next` o equivalentes de desarrollo.
- No se debe asumir que una libreria es viable solo por existir; la recomendacion requiere documentacion y senales de confianza suficientes.
- Si la licencia de la libreria es visible y resulta incompatible con las restricciones del proyecto o de uso esperado, la opcion debe descartarse.

## Casos de no aplicacion
- Si la capacidad a resolver es altamente especifica del dominio, diferenciadora del producto o requiere control fino no razonable con una libreria externa, se puede omitir la busqueda de librerias de terceros.
- Si existen restricciones fuertes de seguridad, licencia, rendimiento o operacion que invalidan el uso de terceros, la estrategia puede preferir implementacion propia desde el inicio.
- En ambos casos, la omision del analisis de librerias debe quedar justificada en el artefacto de solucion.

## Regla de proporcionalidad por flujo
- En `lite`, la evidencia `build-vs-buy` debe ser suficiente para tomar una decision auditable sin forzar una comparativa exhaustiva del ecosistema.
- En `full`, la estrategia debe ampliar la comparativa cuando existan varias opciones razonables o cuando la dependencia propuesta tenga impacto estructural sobre el cambio.
- En ambos flujos, la ausencia de evidencia minima invalida la recomendacion positiva de una libreria, aunque el nivel de detalle esperado sea distinto.

## Gateway de entrada al proceso de librerias
- El analisis de librerias debe abrirse cuando la tarea apunta a una capacidad commodity, estandar, protocolo conocido, superficie de seguridad sensible o area donde normalmente existan soluciones maduras en el ecosistema.
- El analisis tambien debe abrirse cuando la implementacion ad hoc exija gestionar compatibilidad de versiones, edge cases abundantes, mantenimiento recurrente o endurecimiento de seguridad no trivial.
- El gateway puede cerrarse cuando el trabajo sea logica de negocio muy especifica, glue code pequeno y local, o una adaptacion trivial cuyo coste y riesgo sean claramente menores que introducir una dependencia.
- Antes de abrir busqueda de terceros, debe comprobarse si el framework o stack ya ofrece una solucion first-party o nativa suficientemente adecuada.

## Proceso por niveles
- `Nivel 0 - Trigger`: decidir si la tarea obliga a abrir el analisis de librerias.
- `Nivel 1 - Seguridad y procedencia`: revisar vulnerabilidades conocidas, origen, mantenedores, licencia visible y señales de confianza.
- `Nivel 2 - Compatibilidad`: revisar framework objetivo, runtime, peer dependencies, versionado y riesgo de actualizaciones.
- `Nivel 3 - Tradeoff funcional`: comparar cobertura, sofisticacion, carga cognitiva, mantenimiento y coste frente a `framework-native` o `build-in-house`.
- `Nivel 4 - Decision de comite`: consolidar voto y dejar una decision final trazable.

## Comite de evaluacion de librerias
- Participantes minimos:
  - `proposer_engineer`: `Senior Software Engineer` o `Senior Frontend Developer`, segun quien detecte la necesidad o proponga la libreria.
  - `Tech Lead`: responsable de vision global, compatibilidad y decision tecnica consolidada.
  - `QA-Security Engineer`: evolucion del rol de `QA` con responsabilidad explicita sobre robustez, seguridad y riesgo de dependencias externas.
- Regla de decision propuesta:
  - la adopcion positiva de una libreria requiere unanimidad del comite,
  - un `fail` de seguridad o compatibilidad en `QA-Security Engineer` o `Tech Lead` bloquea la adopcion,
  - si no hay unanimidad, la salida por defecto es `continue-search` o `build-in-house`, no adopcion.

## Casos de uso impactados
- `UC-TPL-001` Evaluar alternativas de terceros para una funcionalidad comun antes de proponer implementacion propia.
- `UC-TPL-002` Descartar librerias candidatas por documentacion pobre, baja madurez, origen dudoso o version inestable.
- `UC-TPL-003` Justificar implementacion propia cuando ninguna libreria supere el filtro de viabilidad.
- `UC-TPL-004` Validar en `PRD:READY` que una dependencia de terceros recomendada tiene evidencia suficiente para avanzar.
- `UC-TPL-005` Activar o no el gateway de librerias segun el tipo de tarea, el stack y el coste/riesgo de implementacion propia.
- `UC-TPL-006` Resolver la decision final mediante comite tecnico con foco en funcionalidad, compatibilidad y seguridad.

## Requisitos del PRD (implementables)

### Bloque A - Evaluacion previa obligatoria
- `TPL-001` Durante el estudio de soluciones funcionales, el skill debe evaluar si existe al menos una libreria de terceros viable antes de recomendar implementacion propia para funcionalidades comunes, estandarizadas o recurrentes.
- `TPL-002` La evaluacion de candidatos debe basarse preferentemente en fuentes primarias y verificables: documentacion oficial, repositorio oficial, registry oficial y senales publicas de mantenimiento/adopcion cuando esten disponibles.
- `TPL-024` Antes de buscar terceros, el skill debe pasar por un `library-evaluation-gate` que determine si la tarea amerita abrir este proceso o si corresponde resolverla con `framework-native`, `build-in-house` o sin libreria.
- `TPL-025` El `library-evaluation-gate` debe abrirse como minimo cuando exista complejidad no trivial de seguridad, protocolo, compatibilidad, mantenimiento recurrente o evidencia de que el ecosistema suele resolver esa capacidad mediante librerias maduras.
- `TPL-026` Si el framework o stack ya ofrece una solucion first-party o nativa suficiente, esa opcion debe evaluarse antes de recomendar una libreria de terceros.

### Bloque B - Filtro de viabilidad de librerias
- `TPL-003` Toda libreria candidata debe evaluarse, como minimo, por: cobertura funcional, calidad/robustez de documentacion, estabilidad de version, mantenimiento visible, senales de comunidad/adopcion, compatibilidad de licencia cuando la informacion este visible, y confianza del origen.
- `TPL-004` El skill no debe recomendar como opcion principal una libreria cuya opcion razonable de adopcion este solo en version de desarrollo o prerelease, salvo override explicito del usuario con riesgo documentado.
- `TPL-005` El skill no debe recomendar librerias con origen sospechoso, repositorio no verificable, mantenedor opaco o senales insuficientes de confianza.
- `TPL-006` El skill no debe recomendar librerias poco probadas o sin evidencia razonable de uso/comunidad para el caso de uso propuesto.
- `TPL-007` Si existe evidencia de vulnerabilidades activas no mitigadas, abandono evidente o documentacion claramente insuficiente, la libreria debe descartarse o marcarse como no viable.
- `TPL-015` La senal de comunidad/adopcion debe tratarse como evidencia secundaria: puede reforzar una recomendacion, pero no reemplaza documentacion robusta, version estable ni origen confiable.
- `TPL-016` La evaluacion de origen confiable debe comprobar, cuando sea posible, coherencia entre documentacion oficial, paquete publicado, repositorio oficial y mantenedores visibles.
- `TPL-020` Si la licencia es visible y no es compatible con las restricciones conocidas del proyecto o caso de uso, la libreria debe descartarse como no viable.
- `TPL-027` La evaluacion de compatibilidad debe cubrir, como minimo: version del framework objetivo, runtime objetivo, peer dependencies relevantes, politica de versionado de la libreria y riesgo de upgrade o lock-in.
- `TPL-028` La revision de seguridad debe tener prioridad sobre el beneficio funcional: si la libreria aumenta la superficie de vulnerabilidad o fragilidad por encima del beneficio esperado, debe descartarse.

### Bloque C - Decision y trazabilidad
- `TPL-008` Cuando una libreria pase el filtro, la estrategia de solucion debe registrar por que se prefiere frente a implementacion propia.
- `TPL-009` Cuando ninguna libreria pase el filtro, el PRD o Change Contract debe justificar la implementacion propia con las alternativas descartadas y los motivos de descarte.
- `TPL-010` El artefacto de solucion debe incluir una seccion `build-vs-buy` o equivalente con, como minimo: `framework_target_ref`, `runtime_target_ref`, `version_compatibility_assessment`, `candidate_name`, `official_source_ref`, `latest_stable_version_ref` cuando aplique, `documentation_assessment`, `community_signal`, `license_assessment` cuando aplique, `origin_trust_assessment`, `security_review_summary`, `decision`, `discard_reason` y riesgos residuales.
- `TPL-014` Cuando la busqueda de librerias no aplique, el artefacto de solucion debe registrar explicitamente por que el caso se considera especifico, diferenciador o incompatible con una dependencia de terceros.
- `TPL-017` En `lite`, la seccion `build-vs-buy` debe exigir como minimo: opcion recomendada o descarte, fuente oficial principal, evidencia de estabilidad y rationale resumido; no requiere benchmark amplio si no hay multiples candidatos razonables.
- `TPL-018` En `full`, la seccion `build-vs-buy` debe incluir tradeoffs comparativos entre candidatos razonables cuando la decision de dependencia tenga impacto relevante en arquitectura, riesgo operativo o esfuerzo de implementacion.
- `TPL-021` El campo `decision` del analisis `build-vs-buy` debe usar una salida cerrada y auditable: `use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search` o `not-applicable`.
- `TPL-022` Cuando la decision sea `adopt-third-party`, el artefacto debe incluir `adoption_rationale`; cuando sea `use-framework-native`, debe incluir `framework_rationale`; cuando sea `build-in-house`, debe incluir `build_rationale`; cuando sea `continue-search`, debe incluir `search_next_step`.
- `TPL-029` La decision final debe registrar `committee_vote` con rationale por rol (`proposer_engineer`, `Tech Lead`, `QA-Security Engineer`).
- `TPL-030` La adopcion positiva de una libreria solo es valida si `committee_vote.unanimity_result=pass`.

### Bloque D - Gates y ejecucion posterior
- `TPL-011` El gate `PRD:TO REFINE -> PRD:READY` debe fallar si la estrategia recomienda una libreria de terceros sin evidencia minima sobre documentacion, estabilidad, comunidad y origen.
- `TPL-012` Si una libreria de terceros es la opcion recomendada, la implementacion futura debe fijar una version estable y evitar ramas/versiones de desarrollo por defecto.
- `TPL-013` La politica debe aplicarse tanto a flujo `full` (`PRD`) como a flujo `lite` (`Change Contract`) cuando el estudio de solucion incluya dependencias de terceros.
- `TPL-019` El gate de readiness debe fallar si la recomendacion positiva de una libreria se apoya solo en popularidad aparente, sin evidencia primaria suficiente.
- `TPL-023` El gate de readiness debe fallar si el artefacto `build-vs-buy` no deja una decision cerrada y trazable o si la adopcion positiva omite rationale/licencia cuando aplique.
- `TPL-031` El gate de readiness debe fallar si falta la evaluacion de compatibilidad entre libreria, framework, runtime y versiones relevantes.
- `TPL-032` El gate de readiness debe fallar si la adopcion positiva no incluye voto unanime del comite o si `QA-Security Engineer` reporta riesgo critico no mitigado.

## Criterios de aceptacion
- `AC-TPL-001` Ante una funcionalidad comun, la salida de solucion documenta evaluacion de librerias de terceros antes de cerrar recomendacion de implementacion propia.
- `AC-TPL-002` Toda recomendacion positiva de libreria incluye evidencia minima de documentacion robusta, version estable, comunidad/mantenimiento y origen confiable.
- `AC-TPL-003` Una libreria disponible solo en prerelease o desarrollo queda descartada por defecto.
- `AC-TPL-004` Una libreria con origen dudoso o confianza insuficiente queda descartada por defecto.
- `AC-TPL-005` Si ninguna libreria supera el filtro, la documentacion recomienda implementacion propia con rationale de descarte.
- `AC-TPL-006` El gate de readiness bloquea PRDs con recomendacion de dependencia sin evidencia minima.
- `AC-TPL-007` La futura implementacion del runtime queda localizada sin requerir instalacion local en esta iteracion de definicion.
- `AC-TPL-008` Cuando el analisis `build-vs-buy` se omite por no aplicacion, el documento deja justificacion explicita y verificable.
- `AC-TPL-009` En `lite`, la evidencia exigida es proporcional y no obliga comparativa exhaustiva si no existen multiples candidatos razonables.
- `AC-TPL-010` Una libreria no puede aprobarse solo por popularidad o senal comunitaria si falla documentacion, estabilidad u origen confiable.
- `AC-TPL-011` Si la licencia visible es incompatible con las restricciones conocidas, la libreria queda descartada.
- `AC-TPL-012` El resultado del analisis `build-vs-buy` deja una decision cerrada (`use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search` o `not-applicable`) con rationale acorde.
- `AC-TPL-013` Antes de recomendar una libreria de terceros, existe evaluacion explicita de compatibilidad con framework, runtime y versiones relevantes.
- `AC-TPL-014` La adopcion positiva de una libreria deja `committee_vote` unanime entre `proposer_engineer`, `Tech Lead` y `QA-Security Engineer`.
- `AC-TPL-015` Si el framework ofrece solucion first-party suficiente, esa opcion se considera antes de recomendar terceros.

## Referencias y trazabilidad
- PID relacionado: `docs/product/v2/PID.md`
- PRD relacionado: `docs/product/v2/PRDs/PRD-product-coach-v2-implementation-01.md` (`DONE`; no modificable para cambio real de alcance)
- PRD relacionado: `docs/product/v2/PRDs/PRD-product-coach-automatic-mode-01.md` (`DRAFT`; sin solape directo de alcance)
- Afecta especialmente a la fase definida en `UC-003` del PID (`definir estrategia de solucion trazable al PID`).

## Cambios a requisitos del PID
- requisito: `RF-079` (nuevo)
  - texto/criterio anterior: `no existe trigger canonico para abrir evaluacion de dependencias durante el estudio de soluciones`
  - texto/criterio nuevo: `Durante el estudio de soluciones, el sistema debe abrir library-evaluation-gate cuando exista una posible decision de dependencia sobre una capacidad commodity, un protocolo/formato conocido, una superficie sensible de seguridad, una integracion con compatibilidad pesada o una dependencia nueva/actualizada`
  - motivo: `hacer obligatorio y trazable el disparo del analisis build-vs-buy cuando realmente aplica`
- requisito: `RF-080` (nuevo)
  - texto/criterio anterior: `no existe prioridad canonica para evaluar framework-native o first-party antes de terceros`
  - texto/criterio nuevo: `Antes de recomendar una dependencia de terceros, el sistema debe evaluar si existe una opcion framework-native o first-party suficientemente adecuada`
  - motivo: `evitar adopciones innecesarias y reforzar una secuencia de decision consistente`
- requisito: `RF-081` (nuevo)
  - texto/criterio anterior: `no existe un bloque build-vs-buy canonico con salida cerrada y evidencia minima`
  - texto/criterio nuevo: `Cuando aplique una decision de dependencia, el PRD o Change Contract debe registrar un bloque build-vs-buy con salida cerrada (use-framework-native, adopt-third-party, build-in-house, continue-search, not-applicable) y evidencia minima de compatibilidad, origen, seguridad y rationale`
  - motivo: `hacer auditable y comparable la decision entre dependencia externa, opcion nativa o implementacion propia`
- requisito: `RF-082` (nuevo)
  - texto/criterio anterior: `no existe requisito canonico de unanimidad y version estable para adopcion positiva de terceros`
  - texto/criterio nuevo: `La adopcion positiva adopt-third-party solo es valida si existe committee_vote unanime de proposer_engineer, Tech Lead y QA-Security Engineer, junto con ruta de version estable salvo user-risk-override explicito`
  - motivo: `bloquear aprobaciones fragiles y anclar seguridad, compatibilidad y ownership tecnico`
- requisito: `RF-083` (nuevo)
  - texto/criterio anterior: `los gates de readiness e implementacion no obligan de forma canonica a fallar ante evidencia build-vs-buy insuficiente`
  - texto/criterio nuevo: `El gate PRD:TO REFINE -> PRD:READY y el handoff a implementacion deben fallar cuando una dependencia recomendada carezca de build-vs-buy cerrado, evidencia minima de compatibilidad/origen/seguridad, o unanimidad del comite de dependencias`
  - motivo: `evitar que el runtime ejecute o apruebe recomendaciones de dependencia no justificadas`
- requisito: `RF-084` (nuevo)
  - texto/criterio anterior: `la via lite no exige de forma canonica build-vs-buy cuando la decision de dependencia entra en scope`
  - texto/criterio nuevo: `En via lite, el Change Contract debe incluir bloque build-vs-buy cuando exista una decision de dependencia en scope`
  - motivo: `mantener coherencia entre las vias lite y full`
- requisito: `RN-020` (nuevo)
  - texto/criterio anterior: `no existe principio no funcional canonico de higiene de dependencias`
  - texto/criterio nuevo: `Las recomendaciones deben priorizar procedencia confiable, compatibilidad versionada, estabilidad y auditabilidad por encima de popularidad superficial o velocidad de adopcion`
  - motivo: `alinear calidad tecnica y gestion de riesgo en la fuente canonica`
- requisito: `DD-033` (nuevo)
  - texto/criterio anterior: `no existe decision de diseno canonica sobre library-evaluation-gate y build-vs-buy`
  - texto/criterio nuevo: `Se adopta library-evaluation-gate con salida build-vs-buy auditable y comite de dependencias como politica canonica para decisiones sobre framework-native vs terceros vs implementacion propia`
  - motivo: `convertir la heuristica de evaluacion de dependencias en decision de diseno estable del PID`

## Compatibilidad y transicion
- No rompe compatibilidad con el modelo documental vigente (`PID` canonico + `PRD` unico + `Change Contract`).
- Introduce una regla mas estricta dentro del estudio de solucion, no un cambio de estados.
- Requiere ajustar prompts, playbook y modulos internos para que la politica sea operativa y verificable.
- Puede aumentar ligeramente el coste de analisis por cambio, a cambio de reducir riesgo de dependencias debiles o implementaciones propias innecesarias.

## Cambios en codigo/documentacion (localizacion esperada)
- `SKILL.md`
- `references/orchestration-playbook.md`
- `references/prompt-presets.md`
- `internal-skills/definir-prd/SKILL.md`
- `internal-skills/refinar-pid-prd/SKILL.md`
- `internal-skills/implementar-prd/SKILL.md`
- `internal-skills/definir-prd/references/pid-prd-standard.md`
- `internal-skills/implementar-prd/references/pid-prd-standard.md`
- `internal-skills/refinar-pid-prd/references/refinement-playbook.md`

## Dependencias
- Disponibilidad de fuentes primarias de las librerias candidatas cuando el runtime implemente esta politica.
- Alineacion del gate de readiness para exigir evidencia build-vs-buy cuando aplique.
- Futuro ajuste del runtime para reflejar la nueva regla en definicion, refinamiento e implementacion.

## Riesgos del cambio
- Convertir la regla en una busqueda superficial de popularidad y no en una evaluacion real de viabilidad.
- Introducir dependencia innecesaria por sesgo a `buy` aunque la libreria no encaje bien.
- Aumentar tiempo de definicion en cambios donde no aplica buscar librerias.
- Basar decisiones en senales desactualizadas o no oficiales.

## Mitigaciones
- Exigir fuentes primarias y evidencia minima antes de recomendar una libreria.
- Mantener implementacion propia como fallback explicito si no hay candidato viable.
- Aplicar la regla solo cuando la funcionalidad sea comun, estandarizada o recurrente.
- Forzar rationale de descarte para evitar adopcion o rechazo arbitrario.

## QA plan del PRD
- Validacion documental:
  - existe regla explicita de evaluacion build-vs-buy antes de implementacion propia,
  - existe filtro minimo de viabilidad para librerias de terceros,
  - existe trazabilidad de alternativas y rationale de descarte,
  - existe criterio claro para cuando el analisis de librerias no aplica,
  - existe regla de proporcionalidad diferenciada para `lite` y `full`,
  - existe bloqueo explicito contra decisiones basadas solo en popularidad,
  - existe salida cerrada y auditable para la decision,
  - existe regla de descarte por licencia incompatible cuando la informacion es visible,
  - existe gateway explicito para decidir cuando abrir el proceso,
  - existe comite tecnico con rol de `QA-Security Engineer`,
  - existe regla de compatibilidad de versiones con framework/runtime,
  - existe requirement de unanimidad para adopcion positiva.
- Validacion de flujo:
  - caso con libreria madura y bien documentada: debe poder recomendarse,
  - caso con libreria solo prerelease: debe descartarse por defecto,
  - caso con origen dudoso: debe descartarse por defecto,
  - caso con documentacion pobre y baja adopcion: debe descartarse,
  - caso sin candidatos viables: debe recomendar implementacion propia con rationale,
  - caso de capacidad altamente especifica: debe poder omitirse la busqueda de librerias con justificacion explicita,
  - caso con solucion first-party suficiente: debe priorizarse `use-framework-native`,
  - caso `lite` con dependencia propuesta: debe exigir evidencia minima verificable, pero no benchmark exhaustivo,
  - caso `full` con varias opciones razonables: debe exigir comparativa de tradeoffs,
  - caso con senal comunitaria alta pero documentacion pobre: debe descartarse,
  - caso con licencia visible incompatible: debe descartarse,
  - caso con incompatibilidad de versiones con framework/runtime: debe descartarse o salir como `continue-search`,
  - caso con veto de `QA-Security Engineer` por vulnerabilidad critica: debe bloquear adopcion,
  - caso con decision positiva sin `adoption_rationale`: debe bloquear readiness,
  - caso `READY` sin evidencia minima: debe bloquear readiness.

## Refinamiento aplicado (2026-03-11)
- operacion: `refine`
- cambios cerrados en esta iteracion:
  - explicitar resultado esperado de negocio/sistema/usuario,
  - delimitar casos validos de no aplicacion para evitar sobreuso de librerias,
  - endurecer el esquema minimo de evidencia en la seccion `build-vs-buy`
- riesgos residuales para `READY`:
  - falta ejecutar gate de comite (`PO`, `UX`, `Tech Lead`)
- estado sugerido tras este refinamiento: `TO REFINE`

## Refinamiento adicional aplicado (2026-03-11)
- operacion: `refine`
- cambios cerrados en esta iteracion:
  - definir proporcionalidad de evidencia entre `lite` y `full`,
  - convertir `community_signal` en evidencia secundaria y no en sustituto de fuentes primarias,
  - bloquear explicitamente decisiones basadas solo en popularidad
- impacto esperado:
  - menor riesgo de sobrecargar `lite` con analisis excesivo,
  - menor riesgo de aprobar dependencias por fama y no por viabilidad real
- estado sugerido tras este refinamiento: `TO REFINE`

## Refinamiento adicional aplicado (2026-03-11, salida y licencia)
- operacion: `refine`
- cambios cerrados en esta iteracion:
  - incorporar licencia visible como criterio de descarte cuando sea incompatible,
  - cerrar la salida del analisis `build-vs-buy` con estados auditables,
  - exigir rationale acorde al tipo de decision tomada
- impacto esperado:
  - menos ambiguedad en runtime y QA sobre como registrar la decision final,
  - menos riesgo de recomendar dependencias inviables por licencia
- estado sugerido tras este refinamiento: `TO REFINE`

## Refinamiento adicional aplicado (2026-03-11, gateway y comite)
- operacion: `refine`
- cambios cerrados en esta iteracion:
  - definir gateway de entrada para decidir cuando abrir la evaluacion de librerias,
  - introducir niveles formales del proceso (`trigger`, seguridad, compatibilidad, tradeoff, comite),
  - incorporar comite tecnico con `QA-Security Engineer` y unanimidad para adopcion positiva,
  - distinguir `use-framework-native` como salida valida frente a terceros o `build-in-house`
- impacto esperado:
  - menor riesgo de meter librerias por inercia o de generar codigo desde cero sin analizar alternativas maduras,
  - menor riesgo de aprobar dependencias incompatibles con el framework o con versionado fragil,
  - decision final mas fuerte y trazable desde seguridad, funcionalidad y compatibilidad
- estado sugerido tras este refinamiento: `TO REFINE`

## Readiness gate (plantilla operativa)
- gate_target: `PRD:TO REFINE -> PRD:READY`
- gate_status: `pass`
- gate_closed_at: `2026-03-11`
- vote_iteration_count: `1`
- max_vote_iterations: `3`
- preconditions:
  - alcance y casos de no aplicacion explicitados: `pass`
  - esquema minimo de evidencia build-vs-buy definido: `pass`
  - compatibilidad con `lite/full` documentada: `pass`
  - proporcionalidad de evidencia `lite/full` definida: `pass`
  - regla anti-popularidad-superficial definida: `pass`
  - salida cerrada del analisis build-vs-buy definida: `pass`
  - regla de licencia visible definida: `pass`
  - gateway de entrada al proceso definido: `pass`
  - evaluacion de compatibilidad framework/runtime definida: `pass`
  - comite tecnico con unanimidad definido: `pass`
  - scope_freeze_status: `frozen` (confirmado por usuario el `2026-03-11`)
  - validacion de comite ejecutada: `pass`
- vote_record:
  - `PO`: `pass` | rationale: `el proceso prioriza una decision de adopcion mas segura, auditable y proporcional sin perder la alternativa de implementar internamente cuando no exista una opcion robusta`
  - `UX`: `pass` | rationale: `aunque no hay visual slice, el proceso reduce friccion cognitiva al explicitar salidas cerradas, criterios de entrada y rationale consistente para cada decision`
  - `Tech Lead`: `pass` | rationale: `el PRD deja gates tecnicos verificables sobre seguridad, compatibilidad de versiones/framework, first-party vs third-party y unanimidad de comite para adopcion positiva`
- weighted_result: `pass` (`4/4`; `PO=1`, `UX=1`, `TL=2`)
- unanimity_result: `pass`
- readiness_decision: `READY`
- blocking_questions: `none`
- required_adjustments_before_ready: `none`
- committee_notes:
  - `PO`: `la politica equilibra build-vs-buy con reduccion de riesgo y evita tanto rehacer codigo innecesariamente como introducir dependencias sin criterio`
  - `UX`: `el proceso es mas pesado, pero el gateway y la proporcionalidad por flujo limitan el sobrecoste cuando el caso es pequeno o el framework ya resuelve el problema`
  - `Tech Lead`: `la combinacion de library-evaluation-gate, QA-Security Engineer y chequeo de compatibilidad reduce los dos fallos mas costosos: dependencia insegura e incompatibilidad estructural`
- next_state_intent:
  - `current_state_after_gate`: `READY`
  - `implementation_status`: `idle-until-explicit-user-request`

## Nota de coexistencia
Este PRD no reabre ni modifica el PRD `DONE` `PRD-product-coach-v2-implementation-01`.
Si se aprueba y se implementa, el runtime debera alinearse mediante un cambio posterior sobre los archivos operativos del skill.

## Ejecucion de implementacion (2026-03-11)
- flow seleccionado: `full`
- decision evidence:
  - `R=6`
  - trigger estructural: cambio de reglas operativas en entrypoint, playbook, presets, modulos internos, referencias y `Change Contract`
  - solicitud explicita de implementacion del usuario: `2026-03-11`
- planner:
  - `global`: aplicado (`Tech Lead`)
  - `local`: aplicado por slices `entrypoint+referencias centrales` y `modulos internos+contract template`
  - `planner_transport`: `text-fallback` (sin planner nativo del host para este repositorio)
- artefactos operativos:
  - decision log: `.productcoach/decision-logs/PRD-product-coach-third-party-library-evaluation-01/2026-03-11-implementation.md`
- cambios implementados:
  - `SKILL.md`
  - `references/orchestration-playbook.md`
  - `references/prompt-presets.md`
  - `internal-skills/definir-prd/SKILL.md`
  - `internal-skills/refinar-pid-prd/SKILL.md`
  - `internal-skills/implementar-prd/SKILL.md`
  - `internal-skills/definir-prd/references/pid-prd-standard.md`
  - `internal-skills/implementar-prd/references/pid-prd-standard.md`
  - `internal-skills/refinar-pid-prd/references/refinement-playbook.md`
  - `.productcoach/change-contracts/000-template.md`
- compatibility/transition assessment:
  - `compatibility_impact`: `medium-high` (endurecimiento transversal de como se estudian y aprueban dependencias)
  - `transition_required`: `yes`
  - `before -> after`: `el runtime podia recomendar dependencias sin gate explicito de seguridad/compatibilidad/comite -> el runtime exige library-evaluation-gate, build-vs-buy auditable, prioridad de seguridad y unanimidad del comite para adopcion positiva`
  - regression risks:
    - sobrerrestringir cambios pequenos donde no aplica buscar librerias,
    - dejar inconsistencias entre flujo `full` y `lite`
  - mitigations:
    - gateway explicito con salida `not-applicable` o `use-framework-native`,
    - proporcionalidad documental mantenida entre `PRD` y `Change Contract`,
    - reglas replicadas en entrypoint, playbook, presets, skills y referencias
- state_transition_result:
  - `from`: `READY`
  - `to`: `QA`
  - `reason`: `implementacion documental del runtime completada sin instalacion local`

## Resultado de QA (2026-04-10)
- `agent_roster`: `A1 + A6`
- `agent_context_pack_summary`:
  - `A1`: consolidacion del cierre y comprobacion de trazabilidad entre PID, PRD y runtime documental
  - `A6`: validacion QA de `library-evaluation-gate`, bloque `build-vs-buy`, requisitos de compatibilidad/origen/seguridad y comite de dependencias
- `spawn_strategy`: `logical-sequential-fallback`
- `parallelism_mode`: `sequential`
- `consolidation_owner`: `A1`
- `consolidation_rule`: `cerrar solo si la politica queda propagada sin contradicciones entre PID, entrypoint, playbook, presets, modulos y plantillas`
- `qa_validation_mode`: `targeted-non-e2e`
- `e2e_validation_status`: `not-applicable`
- `manual_validation_owner`: `n/a`
- `qa-findings-report`:
  - sin hallazgos documentales abiertos en `library-evaluation-gate`, `build-vs-buy`, `committee_vote` ni prioridad `framework-native`.
  - el PID canonico y el runtime documental exigen las mismas salidas auditables (`use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search`, `not-applicable`) y la misma regla de unanimidad para adopcion positiva.
  - la via `lite` y la via `full` quedan cubiertas por el mismo contrato de endurecimiento de dependencias.
- `qa-closure-recommendation`: `close-to-done`

## Cierre QA y decision de usuario (2026-04-10)
- `closure_verification`: `pass`
- `final_state_decision`: `DONE`
- `pid_changes_required`: `none`
- `pid_changes_applied`: `already-synced-in-pid-baseline-to`
- decision de usuario:
  - cierre aprobado al retomar el trabajo y continuar con `adelante` sobre el plan de cierre.
- `cleanup-report`:
  - `.productcoach/decision-logs/PRD-product-coach-third-party-library-evaluation-01/`: `purged`
  - `.productcoach/exchanges/PRD-product-coach-third-party-library-evaluation-01/`: `not-found`
  - `.productcoach/tmp/PRD-product-coach-third-party-library-evaluation-01/`: `not-found`
- evidencia de cierre:
  - la politica de dependencias ya esta anclada en `PID`, `SKILL.md`, playbook, presets, modulos internos, estandares embebidos y `Change Contract`.
  - no quedan referencias activas al modelo previo donde `build-vs-buy` fuese opcional o quedase sin salida cerrada.
  - el cleanup operativo de `decision-logs` para este `prd-id` forma parte del cierre.

## Tabla de Coste de Tokens
- `work_id`: `PRD-product-coach-third-party-library-evaluation-01`
- `generated_at_utc`: `2026-04-10T12:46:41Z`

| timestamp_utc | phase | flow | model | usage_source | prompt_tokens | completion_tokens | total_tokens | notes |
|---|---|---|---|---|---:|---:|---:|---|
| 2026-04-10T12:46:41Z | qa-close-doc-review | full | gpt-5 | estimated | 0 | 0 | 0 | closeout backfill; historical token log unavailable |
| **TOTAL** |  |  |  |  | **0** | **0** | **0** | native=0, estimated=0 |

## Coste de Implementacion (Tokens)
| definition_tokens | implementation_tokens | total_tokens | implementation_ratio |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0.00% |
