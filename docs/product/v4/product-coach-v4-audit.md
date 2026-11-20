# Product Coach v4
## Informe de auditoría arquitectónica y recomendaciones de redirección

**Fecha:** 19 de noviembre de 2026  
**Estado:** Propuesta de revisión técnica  
**Destinatario:** Equipo de desarrollo de Product Coach  
**Ámbito:** Arquitectura, agentes, workflows, documentación, contexto, ejecución, portabilidad, observabilidad y evaluación.

---

## 1. Objetivo y alcance de la auditoría

### 1.1. Objetivo de Product Coach

Product Coach es un **framework de procesos para el desarrollo de productos digitales asistido por agentes de IA**, ejecutado sobre harnesses existentes.

Su objetivo principal es reducir progresivamente:

- Las intervenciones humanas necesarias para corregir entregas.
- El retrabajo causado por requisitos mal interpretados o decisiones inconsistentes.
- Las regresiones funcionales y técnicas.
- La pérdida de contexto y de justificación de decisiones conforme crece el producto.
- La divergencia entre intención de producto, requisitos, implementación y comportamiento real.

El propósito no es construir un equipo artificial de ocho agentes, ni convertir el conocimiento personal del propietario en una biblioteca documental.

El framework debe utilizar las mejores prácticas de ingeniería y desarrollo de producto para convertir peticiones en cambios **trazables, verificables, mantenibles y reproducibles en términos de proceso**.

### 1.2. Objetivo de eficiencia operacional

Existe un segundo objetivo, complementario pero independiente:

**Controlar y optimizar el consumo de recursos que introduce el propio framework.**

La documentación, los handoffs, la creación de contextos, los workflows, las revisiones y la orquestación pueden generar un coste de tokens elevado.

Por tanto, Product Coach debe medir su coste operacional y permitir comprobar si una modificación arquitectónica aumenta o reduce dicho coste.

No debe confundirse:

- **Eficacia:** ¿el proceso reduce las correcciones humanas y mejora la calidad?
- **Eficiencia:** ¿cuántos tokens, tiempo y dinero cuesta conseguir el resultado?

La optimización debe considerar ambas dimensiones.

### 1.3. Fuentes examinadas

- `PID - Product Coach Skillset v2`, baseline histórico.
- `PID - Product Coach Skillset v3`, versión publicada 3.0.0.
- `PID - Product Coach Skillset v4`, especificación objetivo.
- `State of the Art en Agentic Software Engineering`, 19/11/2026.
- `Reenfoque de la investigación sobre Product Coach v4`.
- Aclaraciones posteriores del propietario sobre objetivos y observabilidad.

**Límite de la auditoría:** se evalúa principalmente la especificación y su coherencia con patrones de ingeniería. No se ha realizado una auditoría de implementación, benchmarks del código ni pruebas de conformidad de los adaptadores. Las recomendaciones no deben interpretarse como defectos de ejecución demostrados.

---

## 2. Dictamen ejecutivo

### Conclusión general

**La arquitectura conceptual de v4 está bien orientada y no requiere una reconstrucción integral.**

La transición desde el skill monolítico de v3 hacia componentes separados —core, skills, agents, workflows, adapters y observability— es coherente con los patrones actuales de ingeniería agentic.

Son especialmente acertados:

- Los requisitos y criterios de aceptación explícitos.
- La conservación de la intención y evolución funcional mediante PID/PRD.
- La separación entre definición, planificación, implementación y verificación.
- Los handoffs estructurados con feedback accionable.
- Los ciclos de corrección limitados.
- La separación entre revisión de código y validación funcional.
- La delegación de permisos efectivos al harness.
- La estrategia de adaptadores generados.
- La telemetría para identificar costes y puntos de retrabajo.

### Principal riesgo arquitectónico

V4 corre el riesgo de confundir **responsabilidades lógicas** con **ejecuciones obligatorias de agentes independientes**.

Un proceso de ingeniería puede necesitar las responsabilidades de Product Owner, Tech Lead, Developer, Reviewer y QA sin necesitar cinco sesiones, cinco contextos de modelo ni cinco handoffs materiales.

La arquitectura debería preservar esas responsabilidades y activar instancias separadas solamente cuando exista una justificación observable: independencia de evaluación, aislamiento de contexto, permisos distintos, especialización o paralelismo útil.

### Redirección recomendada

Mantener el proceso definido por v4, pero cambiar su implementación hacia:

**Framework de proceso determinista en sus contratos, adaptativo en sus mecanismos de ejecución y evaluable en eficacia y coste.**

El determinismo estricto de los razonamientos de un LLM no puede garantizarse. Sí pueden hacerse verificables las transiciones, las condiciones de entrada y salida, los artefactos, las políticas y las pruebas.

---

## 3. Matriz principal de hallazgos

Prioridades:

- **P0 — Corregir antes de consolidar las implementaciones dependientes.**
- **P1 — Resolver durante la construcción de v4.**
- **P2 — Optimizar después de obtener medidas reales.**

| ID | Prioridad | Área | Dictamen | Acción |
|---|---|---|---|---|
| AUD-01 | P0 | Roles A1–A8 | **CHANGE** | Separar rol lógico de instancia ejecutable de agente |
| AUD-02 | P0 | W8 small changes | **REFINE** | Consolidar `change_brief` como contrato mínimo previo, sin reintroducir Change Contract |
| AUD-03 | P0 | PID/PRD | **CHANGE** | Formalizar baseline vigente, delta propuesto y actualización tras aceptación |
| AUD-04 | P0 | Portabilidad | **CHANGE** | Exigir equivalencia semántica verificable, no ejecución idéntica |
| AUD-05 | P0 | Modes y writes | **CHANGE** | Resolver la frontera entre read-only, escrituras operativas y persistencia |
| AUD-06 | P0 | Observabilidad | **KEEP + EXTEND** | Preservar tokens como dimensión operacional y mejorar fiabilidad de captura |
| AUD-07 | P1 | A8 / QA / gates | **REFINE** | Independencia y controles proporcionales al riesgo |
| AUD-08 | P1 | Git / ejecución | **EXTEND** | Definir aislamiento, integración y recuperación del trabajo paralelo |
| AUD-09 | P1 | Contexto / decisiones | **EXTEND** | Preservar decisiones relevantes al limpiar artefactos temporales |
| AUD-10 | P1 | Seguridad | **EXTEND** | Verificar controles del harness y no depender de restricciones escritas en prompts |
| AUD-11 | P1 | Model tiers | **KEEP EXPERIMENTAL** | Evaluar las asignaciones por agente mediante resultados reales |
| AUD-12 | P1 | Evaluación | **ADD** | Comparar host nativo, v3 y v4 en productos de complejidad creciente |

Estos hallazgos deben traducirse en modificaciones de los PRD existentes de v4 cuando corresponda, evitando crear PRD adicionales para cada observación.

---

## 4. Recomendaciones arquitectónicas y cambios de requisitos

### AUD-01 — Separar responsabilidades de instancias de agente

**Referencias:** `FR-005`, `FR-013`, `FR-014`, `NFR-004`, `NFR-005`; agentes `A1..A8`.

**Situación actual**

V4 define ocho agentes canónicos con misiones, responsabilidades, límites y derechos de decisión.

La especialización conceptual es adecuada, pero una interpretación estricta puede provocar que cada responsabilidad genere una invocación de agente, incluso cuando el coste adicional no está justificado.

**Cambio requerido**

Distinguir tres conceptos:

1. **Role:** responsabilidad y autoridad lógica.
2. **Execution context:** contexto real en el que se cumple esa responsabilidad.
3. **Agent instance:** ejecución independiente con su propio contexto y, cuando exista, sus propias herramientas y modelo.

Los workflows deben exigir responsabilidades y evidencias, no necesariamente una instancia separada por rol.

La materialización de agentes debe depender de:

- Riesgo y complejidad del cambio.
- Necesidad de independencia de evaluación.
- Necesidad de aislamiento contextual.
- Existencia de trabajo paralelo verdaderamente independiente.
- Capacidades del harness.
- Coste adicional estimado o medido.

La ejecución secuencial en un único contexto no debe presentarse como equivalente en independencia a una ejecución con contextos separados.

**Requisito propuesto**

> Un rol canónico define responsabilidades y decisiones obligatorias, pero no implica por sí mismo la creación de una instancia de agente independiente. El runtime seleccionará la estrategia de materialización compatible con el host y registrará el modo utilizado. Los controles cuya eficacia dependa de independencia contextual deberán declarar explícitamente si dicha independencia se ha conseguido.

**Aceptación**

Una misma tarea de bajo riesgo debe poder completar los controles necesarios sin activar automáticamente todo el roster, conservando trazabilidad de responsabilidades.

### AUD-02 — Refinar W8 sin recuperar la burocracia de v3

**Referencias:** `W8.1..W8.5`, `FR-032..FR-035`, `DD-011`.

**Situación actual**

V4 elimina correctamente el Change Contract formal y crea un workflow para cambios pequeños.

Es importante precisar que **W8 ya contempla un `change_brief` antes de implementar**, con intención, criterios de aceptación, evaluación de elegibilidad y autorización del stakeholder.

Por tanto, no existe motivo para introducir otro documento o contrato independiente.

**Cambio requerido**

Consolidar `change_brief` como **contrato mínimo de ejecución**, asegurando que contiene:

- Intención de cambio.
- Alcance y exclusiones relevantes.
- Referencia al baseline funcional, cuando aplique.
- Criterios de aceptación verificables.
- Restricciones y riesgos conocidos.
- Estrategia mínima de validación.
- Autorización de implementación.

El contrato debe poder representarse de forma compacta y temporal.

Los cambios sustanciales posteriores a su aceptación deben registrarse como revisiones de alcance, no incorporarse silenciosamente.

Conservar `W8.5`: la documentación funcional durable se completa después de la entrega aceptada.

**Requisito propuesto**

> Ningún cambio W8 iniciará implementación sin un `change_brief` validado y autorizado. Este artefacto es el contrato mínimo previo y no requiere la creación de un Change Contract o PRD formal. La documentación posterior deberá reconciliar el comportamiento aceptado, la evidencia de validación y el baseline de producto correspondiente.

**Aceptación**

Un cambio pequeño puede realizarse sin PRD previo, pero sus criterios de aceptación se conocen antes de modificar código.

### AUD-03 — Precisar la autoridad y el ciclo de vida de PID/PRD

**Referencias:** `P-04`, `W2`, `W7`, `W8.5`, `FR-023`, `DD-007`.

**Situación actual**

V4 define PID como especificación vigente y PRD como historial de cambios.

Sin embargo, W2 puede actualizar el PID durante la definición, mientras que W7 vuelve a sincronizarlo cuando se acepta la implementación.

Esto puede generar ambigüedad entre el comportamiento actual y el comportamiento propuesto.

**Cambio requerido**

Adoptar las siguientes invariantes:

- **PID vigente:** especificación funcional aceptada actualmente.
- **PRD activo:** cambio pendiente o en curso respecto a un baseline.
- **PRD DONE:** registro histórico de un cambio aceptado.
- **Git:** estado y evolución de la implementación.
- **Tests y evidencia de validación:** comprobación ejecutable del comportamiento.
- **Estándares y decisiones técnicas:** autoridad dentro de su ámbito técnico.

Recuperar explícitamente de v2/v3 la trazabilidad:

- `pid_baseline_from`
- `pid_baseline_to`
- `coverage_delta`

La versión vigente del PID no debe incorporar silenciosamente comportamiento todavía no aceptado como si ya estuviera entregado.

W2 puede elaborar una propuesta de evolución; W7 reconcilia el baseline vigente al aceptar el resultado.

Para W8, mantener el incremento PRD posterior y su vinculación con la versión funcional modificada.

**Aceptación**

En cualquier momento debe ser posible responder:

1. ¿Qué comportamiento está aceptado actualmente?
2. ¿Qué comportamiento se propone cambiar?
3. ¿Por qué se decidió ese cambio?
4. ¿Qué implementación lo materializa?
5. ¿Qué evidencia demuestra que funciona?

### AUD-04 — Portabilidad como equivalencia semántica

**Referencias:** `NFR-001`, `NFR-005`, `NFR-006`, `FR-027`, `FR-042..FR-044`.

**Situación actual**

V4 requiere un comportamiento idéntico entre Copilot CLI, OpenCode y Codex.

La intención es correcta, pero los hosts ofrecen capacidades diferentes y los modelos pueden producir decisiones distintas.

**Cambio requerido**

Separar:

- **Invariantes obligatorios:** contratos, estados válidos, criterios de aceptación y controles mínimos.
- **Transporte:** archivos, skills, instrucciones, APIs y UI nativa del host.
- **Capacidades opcionales:** subagentes reales, paralelismo, modelos por agente, aprobaciones nativas o aislamiento.
- **Degradaciones explícitas:** sustituciones aceptables y garantías que dejan de cumplirse.

No declarar equivalencia funcional absoluta cuando un fallback pierda independencia contextual, permisos específicos o aislamiento real.

**Requisito propuesto**

> Los adaptadores deberán preservar los invariantes y contratos del framework. Las diferencias de ejecución entre harnesses se declararán mediante una matriz de capacidades, pruebas de conformidad y un registro explícito de degradaciones. La igualdad de resultados generativos no es un requisito garantizable.

**Aceptación**

Cada harness debe superar pruebas de contratos y transiciones, y registrar qué garantías no puede ofrecer.

### AUD-05 — Resolver la coherencia entre modos y escrituras

**Referencias:** `FR-036..FR-040`, `NFR-010`, `W3`, `W4`, observabilidad.

**Situación actual**

V4 define `ask` y `plan` como modos read-only, pero algunos pasos asociados necesitan modificar estados, escribir historias técnicas o persistir telemetría.

El diseño permite cambiar de modo para escrituras operativas, aunque la frontera no está completamente formalizada.

Además, `FR-040` exige que ningún evento se pierda aunque una escritura haya sido bloqueada. Sin un mecanismo durable externo no puede garantizarse esa propiedad ante cualquier interrupción.

**Cambio requerido**

Separar operaciones de:

- Razonamiento o análisis.
- Aprobación.
- Persistencia de artefactos.
- Ejecución técnica.
- Captura de telemetría.

Cada operación debe tener capacidades y permisos efectivos explícitos.

Si el harness impide una escritura, debe registrarse la limitación cuando sea posible y exponerse el evento pendiente, sin prometer durabilidad que el entorno no proporciona.

**Aceptación**

Los adaptadores pueden ejecutar W3/W4 y almacenar sus resultados sin violar los contratos read-only ni eludir permisos del host.

### AUD-06 — Mantener y fortalecer la observabilidad de tokens

**Referencias:** `FR-024..FR-026`, `FR-029`, `FR-040`, `FR-045`, `DD-009`, `NFR-007`.

**Dictamen: KEEP + EXTEND, no reemplazar.**

**Intención original**

La telemetría de tokens existe para detectar y controlar el coste introducido por el propio framework:

- Documentación excesiva.
- Handoffs redundantes.
- Agentes innecesarios.
- Revisión repetitiva.
- Contexto duplicado.
- Workflows o gates con un coste desproporcionado.

Este objetivo sigue siendo válido y debe permanecer explícitamente en los requisitos.

**Cambios requeridos**

1. Preservar atribución de tokens por agente, workflow, paso, modelo y harness.
2. Diferenciar tokens de entrada, salida y caché cuando existan datos.
3. Distinguir estrictamente mediciones `native`, `estimated` y `unavailable`.
4. Añadir comparativas de consumo por trabajo aceptado y clase de complejidad.
5. Registrar el consumo de reintentos y correcciones.
6. Calcular ratios de coordinación y verificación sin asumir que esos tokens son desperdicio.
7. Incorporar coste monetario cuando existan precios y datos suficientes.
8. Evitar que el propio mecanismo de observabilidad requiera múltiples llamadas al LLM.

**Fiabilidad de instrumentación**

V4 contempla escrituras JSONL por los agentes y procesamiento determinista posterior.

Ese diseño es ligero, pero las escrituras directas del LLM pueden producir eventos incompletos, duplicados o inconsistentes.

Se recomienda evaluar un registrador determinista mínimo, invocado mediante herramienta o hook cuando el host lo permita, con validación de esquema, identificador de evento y protección ante escrituras concurrentes.

No requiere una plataforma de telemetría remota.

El coste de instrumentación también debe medirse.

### AUD-07 — Review y validación proporcionales al riesgo

**Referencias:** `FR-014..FR-017`, `FR-033`, `W5`, `W6`.

**Situación actual**

A8 realiza revisión por historia y revisión integrada. QA y Product Owner realizan validaciones diferenciadas.

La separación de responsabilidades es adecuada. No obstante, ejecutar siempre todos los controles con la misma intensidad puede generar un coste elevado, especialmente en W8.

**Cambio requerido**

Mantener:

- Responsabilidad de revisión de código.
- Verificación determinista.
- Validación técnica de QA.
- Validación funcional del PO.
- Aceptación del stakeholder.

Pero permitir que su **mecanismo e intensidad** dependan del riesgo.

Propuesta inicial, pendiente de evaluación:

| Control | Cambio local/reversible | Cambio funcional | Cambio crítico |
|---|---|---|---|
| Contrato previo | Compacto | Completo | Completo |
| Plan técnico | Opcional | Requerido | Requerido |
| Tests | Dirigidos | Regresión relevante | Regresión + controles especializados |
| Reviewer independiente | Según riesgo | Recomendado | Requerido |
| Review por historia | Opcional | Según partición | Según riesgo y dependencias |
| Review integrado | Según alcance | Recomendado | Requerido |
| Validación funcional | Criterios concretos | Completa | Completa y reforzada |

Los roles de QA y PO siguen siendo responsables de sus respectivas validaciones aunque no se materialicen siempre como contextos de agentes distintos.

Para interfaces, introducir evidencia visual o E2E cuando corresponda, respetando las autorizaciones vigentes del stakeholder. Se puede estudiar una autorización persistente por proyecto para pruebas seguras, pero no debe activarse sin decisión explícita.

**Aceptación**

El framework conserva sus garantías mínimas y reduce invocaciones redundantes en trabajos sencillos.

### AUD-08 — Definir aislamiento e integración para desarrollo paralelo

**Referencias:** `FR-009`, `FR-013`, `W4`, `W5`.

**Situación actual**

V4 define historias con ownership disjunto y ejecución paralela, pero falta concretar cómo se aíslan los cambios y cómo se integran.

**Cambio requerido**

Añadir una política de ejecución que contemple:

- Una rama/worktree o sandbox por ejecución concurrente que modifique código.
- Ownership explícito de módulos y contratos.
- Identificación de recursos compartidos fuera de Git.
- Política de integración y resolución de conflictos.
- Verificación posterior a integrar.
- Checkpoints recuperables ante interrupciones.

Los worktrees son una opción útil para paralelismo local, pero no son un sandbox de seguridad.

El paralelismo debe habilitarse por independencia real de las tareas y no únicamente por puntuación de complejidad.

**Aceptación**

Dos agentes no pueden modificar simultáneamente un mismo workspace compartido sin una estrategia explícita de coordinación e integración.

### AUD-09 — Preservar contexto y justificación después del cierre

**Referencias:** `P-04`, `FR-022`, `W7`, `W8.5`.

**Situación actual**

La eliminación de historias y artefactos temporales al aceptar un trabajo es una buena medida de higiene documental.

El riesgo consiste en destruir información que explica por qué se eligió una implementación o qué restricciones siguen vigentes.

**Cambio requerido**

Antes del cleanup, verificar que las decisiones con efectos duraderos estén reflejadas en la fuente correspondiente:

- Requisitos y justificación funcional: PRD/PID.
- Restricciones técnicas persistentes: estándares o registros de decisión del proyecto, cuando proceda.
- Cambios implementados: Git.
- Comportamiento verificado: tests y evidencias relevantes.
- Estado de una tarea todavía activa: artefacto de progreso recuperable.

No es necesario conservar todas las conversaciones ni todos los outputs intermedios.

**Aceptación**

Una sesión futura debe poder reconstruir las decisiones relevantes sin depender del contexto conversacional original.

### AUD-10 — Diferenciar disciplina de prompts y controles de seguridad

**Referencias:** `FR-038`, `NFR-010`, `R-010`.

Los valores `required_mode` y `write_scope` expresan intención y responsabilidad, pero no son límites de seguridad.

El equipo debe verificar qué garantías proporciona realmente cada harness para:

- Ejecución de comandos.
- Acceso a archivos y secretos.
- Acceso de red y herramientas externas.
- Operaciones destructivas.
- Integraciones MCP y otros conectores.
- Confirmación de acciones de alto impacto.

**Aceptación**

Ningún control crítico debe depender exclusivamente de que el modelo obedezca una instrucción textual.

---

## 5. Evolución de la observabilidad: eficiencia y eficacia

La observabilidad debe servir para optimizar el framework sin confundir coste reducido con mejor resultado.

### 5.1. Dimensión A: eficiencia operacional

**Prioridad inicial y objetivo original de v4.**

Indicadores recomendados:

| Métrica | Definición |
|---|---|
| `total_tokens` | Consumo total registrado durante el trabajo |
| `tokens_by_workflow` | Distribución entre W0–W8 |
| `tokens_by_actor` | Distribución por rol y ejecución atribuible |
| `coordination_tokens` | Consumo atribuible a routing, planificación, handoffs y coordinación |
| `verification_tokens` | Consumo en review, QA y validación |
| `rework_tokens` | Consumo producido por reintentos y correcciones |
| `tokens_per_accepted_change` | Consumo total hasta la aceptación |
| `monetary_cost` | Coste estimado o real con modelo y precios identificados |
| `observability_overhead` | Recursos consumidos por instrumentación |

Las comparaciones deben distinguir datos medidos, estimados y no disponibles.

Cuando un host no exponga uso por agente o paso, la atribución no debe inventarse. Debe indicarse el nivel de granularidad disponible.

Los tokens de coordinación no deben etiquetarse automáticamente como ineficiencia: pueden evitar un coste superior de retrabajo.

### 5.2. Dimensión B: eficacia del proceso

**Nueva dimensión complementaria, no sustitutiva.**

Indicadores recomendados:

- `human_correction_count`: correcciones solicitadas por el stakeholder sobre resultados entregados.
- `first_pass_acceptance_rate`: entregas aceptadas sin correcciones.
- `rework_cycles`: ciclos de reparación o replanteamiento.
- `regression_count`: regresiones detectadas.
- `escaped_defects`: problemas descubiertos después de superar un control que debía detectarlos.
- `requirement_misinterpretation_count`: correcciones atribuibles a interpretación incorrecta.
- `functional_acceptance_rate`: aceptación funcional verificada.
- `time_to_accepted_result`: duración hasta resultado aceptado.

Se recomienda diferenciar las **aclaraciones legítimas de requisitos** de las **correcciones evitables**.

Una pregunta necesaria durante discovery puede reducir errores posteriores; contabilizar toda aclaración como fallo incentivaría comportamientos incorrectos.

### 5.3. Métrica de eficiencia integral

Propuesta:

**Coste total por cambio aceptado**, segmentado por complejidad y tipo de trabajo.

Debe incluir la ejecución inicial y todos los reintentos necesarios hasta la aceptación, no solamente los tokens de la primera ejecución.

Una mejora que aumenta los tokens iniciales pero reduce significativamente el retrabajo puede resultar más eficiente en términos globales.

También debe medirse si el ahorro de tokens empeora regresiones o aceptación funcional.

### 5.4. Criterios para aceptar optimizaciones

Una optimización de tokens debería aceptarse cuando:

- Reduce consistentemente consumo o coste total.
- No empeora materialmente la corrección funcional.
- No provoca un aumento relevante de regresiones o intervenciones humanas.
- Mantiene las garantías de seguridad y trazabilidad necesarias.
- Su beneficio persiste en tareas representativas, no solo en un ejemplo.

La reducción de tokens por sí sola no es evidencia suficiente de mejora global.

---

## 6. Arquitectura de implementación recomendada

Mantener las seis capas de v4 con responsabilidades claras:

| Capa | Responsabilidad | Evitar |
|---|---|---|
| `core` | Invariantes, estados, schemas y contratos | Incorporar lógica específica de un harness |
| `skills` | Procedimientos reutilizables activados por fase o tarea | Duplicar responsabilidades del workflow |
| `agents` | Roles, autoridad y criterios de evaluación | Forzar una ejecución independiente por rol |
| `workflows` | Transiciones, dependencias, gates y recuperación | Reimplementar lógica de ejecución nativa |
| `adapters` | Proyectar capacidades a cada harness | Afirmar equivalencia que el host no puede proporcionar |
| `observability` | Registrar eventos y calcular métricas reproducibles | Pedir al LLM que calcule su propia telemetría |

### Principio operativo

**Separar la definición del proceso de su estrategia de ejecución.**

Un workflow determina qué debe lograrse y verificarse. El adaptador y las políticas de ejecución determinan cómo materializarlo sobre el harness disponible.

El sistema debe preferir inicialmente el mecanismo más sencillo que satisfaga los contratos y las garantías necesarias.

### Consideraciones técnicas

- Utilizar herramientas deterministas para transiciones, validación de esquemas y cálculo de métricas cuando sea viable.
- Mantener pequeñas las instrucciones activas.
- Cargar skills y documentación por necesidad.
- Utilizar referencias a fuentes canónicas en lugar de repetir documentos completos en cada handoff.
- Evitar duplicar la memoria, la compaction o el runtime que ya proporciona el harness.
- Mantener una estrategia explícita de recuperación del estado cuando una sesión se interrumpe.
- Registrar las decisiones de degradación de capacidades por host.

No se recomienda introducir ahora un motor distribuido de workflows, una base vectorial, un protocolo agent-to-agent o un sistema de memoria autónoma salvo que una limitación concreta demuestre su necesidad.

---

## 7. Redirección de los PRD existentes de v4

La prioridad es **modificar los PRD ya previstos**, no ampliar innecesariamente el roadmap.

| PRD actual | Cambios de auditoría |
|---|---|
| `v4-architecture-split-01` | Formalizar separación proceso/runtime; autoridad documental por dominios; persistencia de decisiones |
| `v4-agent-roster-01` | Roles lógicos frente a ejecuciones físicas; independencia requerida; materialización adaptativa |
| `v4-workflows-handoffs-01` | Consolidar `change_brief`; gates proporcionales; handoffs mínimos; contratos de integración y recuperación |
| `v4-interaction-modes-01` | Resolver read-only/escritura; límites del host; comportamiento ante bloqueos |
| `v4-engineering-standards-01` | Precedencia explícita de estándares; coordinación con instrucciones existentes del repositorio |
| `v4-observability-01` | Mantener telemetría de tokens; fiabilidad de eventos; métricas de eficacia complementarias |
| `v4-harness-adapters-01` | Matriz de capacidades y degradaciones; pruebas de conformidad; estrategia real de aislamiento y modelos |
| `v4-project-kickoff-01` | Bootstrap mínimo, idempotente y de bajo coste; evitar interacciones innecesarias |

### Recomendación sobre el orden de implementación

Antes de consolidar los adaptadores, realizar una prueba de viabilidad limitada de sus capacidades reales, especialmente subagentes, modos de ejecución, permisos y acceso a métricas.

Esto evita diseñar abstracciones canónicas sobre funciones que después no puedan proyectarse correctamente.

El orden de trabajo recomendado es:

1. Corregir invariantes y contratos del core.
2. Establecer el baseline de evaluación v3.
3. Definir roles y materialización adaptativa.
4. Implementar workflows y controles mínimos.
5. Resolver modos, herramientas y ejecución Git.
6. Implementar observabilidad fiable.
7. Validar adaptadores y ejecutar pruebas de conformidad.
8. Optimizar modelos y orquestación utilizando resultados medidos.

El equipo puede mantener el roadmap actual siempre que incorpore esas dependencias.

---

## 8. Plan de evaluación del framework

La eficacia de v4 no está demostrada únicamente por su especificación. Debe contrastarse frente a alternativas más sencillas.

### 8.1. Comparaciones

- **Baseline A:** harness nativo, sin Product Coach.
- **Baseline B:** Product Coach v3.
- **Variante C:** Product Coach v4.

Cuando sea posible, mantener constantes modelo, permisos, repositorio inicial, herramientas y criterios de aceptación.

Registrar las diferencias inevitables entre hosts.

### 8.2. Escenarios

Utilizar tareas representativas de:

1. Cambio funcional pequeño.
2. Feature nueva con varias dependencias.
3. Cambio visual y de interacción.
4. Refactorización transversal.
5. Evolución de API, esquema o dependencia.
6. Corrección de regresión.
7. Continuación de una tarea entre sesiones.
8. Desarrollo concurrente e integración.

La evaluación debe incluir **secuencias acumulativas de cambios sobre un producto que crece**, porque ese es el escenario donde Product Coach pretende diferenciarse.

No basta con medir tareas aisladas sobre repositorios nuevos.

### 8.3. Métricas de evaluación

**Eficacia**

- Correcciones humanas evitables.
- Entregas aceptadas a la primera.
- Regresiones.
- Defectos funcionales.
- Incoherencias con decisiones históricas.
- Recuperación correcta del contexto tras nuevas sesiones.

**Eficiencia**

- Tokens totales hasta aceptación.
- Tokens por workflow y agente.
- Coste monetario.
- Tiempo hasta aceptación.
- Coste de coordinación, revisión y documentación.
- Tokens consumidos por retrabajo.

### 8.4. Experimentos de ablación

Comparar v4 completo con variantes donde se elimine o simplifique un componente concreto:

- Reviewer por historia frente a reviewer integrado.
- Instancias especializadas frente a responsabilidades ejecutadas en menos contextos.
- Handoffs extensos frente a referencias mínimas.
- Plan formal frente a plan ligero.
- Distintas asignaciones de modelos.
- Workflows completos frente a controles proporcionales.

Una mejora arquitectónica debe demostrar que aporta valor suficiente para compensar su complejidad.

### 8.5. Hipótesis principal

> Conforme aumenta la complejidad y el historial de cambios del producto, Product Coach v4 reduce el crecimiento de las correcciones humanas sin generar un aumento desproporcionado del coste operacional.

### 8.6. Hipótesis secundaria

> La modularización de v4 reduce el coste contextual y permite atribuir y optimizar el consumo de tokens de manera más eficaz que v3.

Ambas hipótesis deben medirse por separado.

---

## 9. Criterios globales de aceptación de la redirección

La auditoría se considerará incorporada cuando:

- [ ] Los roles A1–A8 estén separados formalmente de las instancias de ejecución.
- [ ] W8 utilice su `change_brief` como contrato mínimo previo y no duplique documentación.
- [ ] El modelo PID/PRD distinga inequívocamente baseline vigente y cambio propuesto.
- [ ] Los adaptadores definan equivalencia semántica y degradaciones explícitas.
- [ ] Las operaciones de escritura sean coherentes con modos y permisos reales.
- [ ] La telemetría mantenga tokens como objetivo operacional explícito.
- [ ] Las métricas de tokens distingan datos reales, estimados y no disponibles.
- [ ] Los costes de coordinación, revisión, documentación y retrabajo puedan analizarse.
- [ ] Existan métricas complementarias de correcciones humanas y calidad funcional.
- [ ] Los gates se apliquen con una intensidad proporcional al riesgo sin eliminar las garantías necesarias.
- [ ] El paralelismo tenga aislamiento e integración definidos.
- [ ] El cierre de trabajos preserve las decisiones y evidencias relevantes.
- [ ] Exista una evaluación reproducible que compare v3 y v4 frente al host nativo.

Estos criterios deben verificarse mediante tests de contratos y escenarios reales, no únicamente mediante revisión documental.

---

## 10. Conclusión y mandato para el equipo

**La recomendación de esta auditoría es evolucionar la v4 actual, no sustituir su diseño fundamental.**

La metodología de Product Coach —definición de producto, requisitos, arquitectura, implementación controlada, revisión, QA, aceptación y trazabilidad histórica— está razonablemente alineada con las prácticas más sólidas identificadas en la investigación.

La principal redirección consiste en evitar que esas responsabilidades se conviertan automáticamente en una arquitectura pesada de agentes y documentos.

El framework debe garantizar lo que puede garantizar:

- Contratos claros.
- Estados y transiciones válidos.
- Contexto relevante y recuperable.
- Evidencia verificable.
- Controles de seguridad efectivos.
- Trazabilidad de decisiones.
- Mecanismos de corrección acotados.
- Mediciones fiables.

Y debe evaluar experimentalmente aquello que depende del comportamiento de los modelos:

- Calidad de los resultados.
- Beneficio de la especialización.
- Ventajas del paralelismo.
- Eficacia de los reviewers.
- Coste de los workflows.
- Reducción de correcciones humanas.

**Mandato final de implementación:**

> Preservar la metodología y los objetivos funcionales de Product Coach v4, corregir las ambigüedades identificadas, evitar mecanismos de ejecución innecesariamente costosos y dotar al framework de mediciones que permitan mejorar simultáneamente su eficiencia operacional y la calidad de sus entregas.
>
> La observabilidad de tokens es un requisito esencial para controlar el coste del framework y debe mantenerse. La medición de correcciones humanas se incorporará como una dimensión adicional destinada a evaluar si el proceso cumple su propósito principal.
>
> Ningún componente debe mantenerse, ampliarse o eliminarse únicamente por su presencia en un estándar, su popularidad o su sofisticación técnica. Su valor debe evaluarse por la mejora que proporciona respecto a una alternativa más sencilla.

---

**Fin del informe de auditoría.**