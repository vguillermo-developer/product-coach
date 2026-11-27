# PRD - Planificación de historias y revisión eficiente (01)

## Metadata
- id: `PRD-product-coach-v4-story-planning-review-efficiency-01`
- slug: `product-coach-v4-story-planning-review-efficiency`
- sequence: `01`
- state: `DONE`
- accepted_on: `2026-11-28` (`acceptance_basis=explicit`)
- closed_on: `2026-11-28`
- owner: `product-coach`
- date: `2026-11-27` (borrador y primer refinamiento documental)
- language: `es`
- pid_ref: `docs/product/v4/PID.md@411ea377dc03bc863e7c067281f5fd446a3b0f5a`
- pid_ref_history: []
- coverage_delta: `partial` (`FR-009`, `FR-014`, `FR-020`, `FR-022`, `FR-023`, `FR-062`, `FR-065`, `NFR-003`, `NFR-004`, `NFR-007`; planificación conjunta, control de alcance y continuidad de revisión)
- depends_on: `PRD-product-coach-v4-workflows-handoffs-01`, `PRD-product-coach-v4-agent-roster-01`, `PRD-product-coach-v4-audit-redirection-01`, `PRD-product-coach-v4-engineering-standards-01`, `PRD-product-coach-v4-observability-01`
- related_prds: `PRD-product-coach-increment-01`, `PRD-product-coach-v4-harness-adapters-01`
- visual_slice: `false` (no se añade una superficie ni interacción de producto; se modifican contratos y orquestación internos)
- implementation_preauthorization: granted (`2026-11-27`, stakeholder: "procede con la implenentacion no me preguntes nada a no ser que te salga una duda bloqueante"; solo este PRD, sin autorización de commits ni aceptación final)

## Resumen y objetivo
Reducir las rondas de corrección y el trabajo administrativo de cada ronda sin
debilitar la revisión. Product Owner (`A2`) define los criterios de aceptación
con enfoque de producto; Tech Lead (`A4`) dirige la descomposición técnica, pero
ambos construyen conjuntamente los cortes de valor y sus criterios, no en dos
entregas secuenciales. El diseño técnico queda resuelto antes de implementar.
Code Reviewer (`A8`) conserva una memoria de revisión separada de
los implementadores y compartida, de forma acotada, cuando hay varios reviewers.

El objetivo no es aprobar más deprisa a costa de omitir defectos, ni asegurar que
el implementador no razone. Es evitar que deba inventar requisitos, decidir
arquitectura o reconstruir el contrato que el plan debía haber resuelto.
Las correcciones no pueden ampliar silenciosamente una historia o el PRD.

Este documento recoge una evolución del proceso solicitada por el stakeholder;
no declara defectuosos retrospectivamente los PRDs cerrados, no los reescribe y
no asigna una `correction_class` que el stakeholder no haya confirmado.

## Evidencia y problema observado
Fuentes locales aportadas por el stakeholder, no incluidas ni versionadas por
este PRD:
- `.productcoach/reports/PRD-product-coach-v4-harness-adapters-01/INFORME-FACTUAL.md`.
- El documento `CONTEXTO-PARA-OTRA-SESION.md` y sus anexos `evidence/` en ese directorio,
  especialmente `dispatches-exact.json`, `review-reports-snapshot.json`,
  `agent-outputs.json` y `telemetry-snapshot.json`.
- Las decisiones y aclaraciones del stakeholder de esta conversación.
- Referencia metodológica: [Scrum Guide, Product Backlog y Definition of Done](https://scrumguides.org/scrum-guide.html).
  Scrum no prescribe una relación 1:1 entre requisito y criterio, ni la figura
  de Tech Lead; las responsabilidades de este PRD son convenciones del toolset.

La sesión analizada seguía en Implementación (`W5`), no en Validación (`W6`) ni
Review & Acceptance (`W7`). Documenta 12 entregas, siete correcciones y 12
revisiones terminadas de S1–S5, con nueve rechazos originales. Hubo escalados y
autorizaciones expresas de rondas extra; no se demuestra que se ignoraran límites.
Las reproducciones conocidas pasaban después de las correcciones, pero otras
variantes de la misma familia seguían incumpliendo el contrato.

Los anexos contienen 38 despachos, 822 mensajes de asistente de los hijos y unos
280 KB en los 12 informes de revisión. Los 32 cierres de telemetría declaran
`token_usage_source=unavailable`: estas cifras muestran actividad y volumen
documental, no tokens facturados ni una proporción de coste por rol. Las pruebas
sintéticas demuestran casos del contrato, no incidentes reales ni conformidad
nativa. No se fija un porcentaje de ahorro sin medición.

El diseño actual permite historias con pocos archivos y criterios demasiado
amplios; asigna su redacción técnica a Tech Lead (`A4`) sin validación conjunta
explícita del alcance; exige contextos nuevos en sucesivas revisiones; y no
delimita suficientemente la verificación incremental ni el coste documental.

## Decisiones confirmadas y alcance
### Incluido
- Planificación conjunta: autoría de la partición técnica por Tech Lead (`A4`) y
  responsabilidad de los criterios por Product Owner (`A2`), también al crear
  historias en Increment (`W8`). Se alinean iterativamente el valor de producto,
  la partición y los criterios; no se cierra primero un slicing técnico al que
  después deba adaptarse la aceptación.
- Historias ejecutables con menor autonomía, criterios concretos y trazabilidad
  al PRD sin imponer cardinalidad 1:1.
- Clasificación previa a la corrección: defecto dentro de alcance, replan
  técnico, requisito nuevo bloqueante o trabajo diferible.
- Cambio acotado y autorizado al PRD abierto para una ampliación bloqueante; no
  se abre un increment anidado para resolverla.
- Registro inmediato de trabajo diferido y un informe consolidado al terminar
  la implementación, con propuestas agrupadas de increments.
- Reviewer persistente por PRD por defecto; reviewers persistentes por familias
  cuando el paralelismo real lo justifique, con memoria común.
- Verificación por impacto, diagnóstico de convergencia y reducción de cargas,
  handoffs narrativos, reportes y tareas administrativas redundantes.

### Excluido
- Presupuestos de tokens, coste monetario, timeouts de investigación o cortes
  obligatorios a los cinco minutos; tampoco límites sustitutos por mensajes,
  probes o llamadas a herramientas.
- Cambiar modelos, tiers, proveedores, permisos, valores de límites o la
  semántica de `token_usage_source`.
- Eliminar gates de revisión o QA, autorizar self-review o prohibir que se
  detecte un problema grave por no estar enumerado literalmente en un criterio.
- Migrar a Agent DocIR, añadir memoria vectorial, un servicio distribuido, un
  motor de workflows o un sistema general de gestión de deuda.
- Nuevos comités, workflows públicos o gates por cada tarea interna.
- Implementar, reanudar o aprobar el trabajo pendiente de harness adapters,
  editar su snapshot operativo, sus informes o los PRDs históricos.
- Reescribir el ciclo de Increment (`W8`): sus reglas de solapamiento, freshness,
  autorización y cierre siguen aplicándose a los increments futuros.

## Casos de uso
- `UC-SPR-001` Antes de programar, Product Owner (`A2`) y Tech Lead (`A4`) detectan
  que «validar conformidad» oculta varios contratos y obtienen unidades acotadas,
  con valor de producto verificable, tareas técnicas y criterios observables.
  Si una división por capas impide comprobar el resultado de cada historia,
  revisan juntos el corte, no fuerzan criterios artificiales sobre él.
- `UC-SPR-002` Una corrección vuelve al reviewer responsable, que conserva el
  hallazgo y comprueba el delta sin repetir la investigación anterior.
- `UC-SPR-003` Un hallazgo exige otro requisito; el stakeholder decide entre
  diferirlo o autorizar un cambio acotado que desbloquee la historia.
- `UC-SPR-004` Dos familias de historias avanzan en paralelo sin duplicar
  hallazgos ni serializar todas las revisiones en un único contexto.
- `UC-SPR-005` El stakeholder recibe al terminar la implementación un informe
  único de pendientes, riesgos aceptados y propuestas de increments.

## Requisitos
### SPR-001 — Slicing conjunto de producto e implementación
Tech Lead (`A4`) dirige la descomposición de la implementación y persiste el plan,
dependencias, interfaces, decisiones y pasos técnicos. Product Owner (`A2`) es
responsable de definir los criterios de aceptación con enfoque de producto,
incluidos los de historias técnicas. El valor/comportamiento de cada historia,
su corte y sus criterios se construyen conjuntamente e iterativamente antes de
cerrar el plan; el TL incorpora la perspectiva de producto en la partición y el
PO incorpora restricciones y propuestas técnicas al redactar la aceptación.

No es un proceso de «TL entrega historias cerradas y PO añade criterios al
final», ni el PO impone retrospectivamente nuevos requisitos a una partición
aprobada. Pueden partir de una propuesta técnica o de escenarios de producto,
pero ambos ajustan la misma propuesta hasta alinear valor, viabilidad,
cobertura y límites. Si cambian los criterios de manera que dejan de encajar
con el corte, se revisa el corte antes de entregar la historia al implementador.

No se exige una sesión ni un documento separado por responsabilidad, ni que el
PO diseñe el algoritmo o que el TL introduzca requisitos unilateralmente.
La validación se integra en el mismo plan: autoría y conformidad identificables,
sin actas separadas ni votos de un comité adicional. Si los criterios de una
historia no quedan cubiertos por el PRD, no permiten comprobar su resultado de
producto o siguen abiertos sus contratos técnicos, no se entrega al
implementador como trabajo listo. Esto también aplica a replans e historias de
desbloqueo, no solo a la partición inicial.

### SPR-002 — Historias ejecutables y criterios concretos
Cada historia declara resultado y valor de producto comprobable, requisitos del
PRD, comportamiento incluido y excluido, límites de edición, dependencias,
contratos técnicos aplicables, criterios verificables y condiciones para parar
y consultar. Los criterios
identifican precondición/caso y resultado esperado cuando corresponda; una orden
como «todos los casos pasan» no sustituye el comportamiento que debe verificarse.
Se permiten varios criterios por requisito y referencias múltiples justificadas.
Los estándares y obligaciones generales de calidad se referencian sin copiarlos
ni convertirlos en nuevos requisitos de producto.

Se prefieren cortes verticales de capacidad, escenario o regla de negocio que
atraviesen las capas técnicas necesarias. «Base de datos», «API» y «UI» no son,
por sí solos, tres historias de producto; normalmente son tareas técnicas de
la historia que entrega el comportamiento. No se exige que cada historia
complete todo un requisito, se despliegue individualmente o carezca de
dependencias: debe poder demostrarse su aportación concreta sobre las
dependencias declaradas, sin esperar a otras historias para satisfacer sus
propios criterios.

Si un requisito se reparte entre varias historias, cada una identifica el
escenario o faceta que entrega y su aceptación propia; la cobertura global del
requisito se comprueba donde corresponda, sin declararlo completo en cada
fragmento. Se conservan por referencia los estándares, contratos y criterios
transversales realmente comunes. No se copia un criterio de producto completo
en varias historias cuando ninguna puede cumplirlo como resultado propio.
Una historia foundational imprescindible debe explicitar la capacidad de
producto que habilita y un resultado propio verificable acordado por PO/TL;
no basta inventarle valor ni usar como aceptación la funcionalidad futura.

Son señales para revisar conjuntamente el corte: criterios artificiales por
capa, el mismo resultado de producto pendiente en varias historias, escenarios
heterogéneos agrupados, o tantos criterios/facetas que vuelven a ocultar varias
capacidades. No son umbrales numéricos ni obligan a borrar criterios necesarios
para que la historia parezca pequeña.

La partición considera decisiones pendientes e incertidumbre, no solo archivos
o líneas. Si el ejecutor debe decidir comportamiento de producto, resolver una
interfaz esencial o diseñar un subsistema, Tech Lead (`A4`) debe concretar,
descomponer o replantear antes de continuar. Las tareas mecánicas dentro de una
historia no crean un gate ni un reviewer por tarea.
Se busca una unidad coherente que pueda implementarse y verificarse por separado,
no una función por historia ni un número fijo de criterios. El implementador
puede resolver detalles locales coherentes con el diseño; ante una decisión de
producto o arquitectura pendiente, devuelve el bloqueo con la cuestión concreta
en vez de elegirla por su cuenta.

### SPR-003 — Clasificar antes de corregir
Code Reviewer (`A8`) aporta evidencia, impacto y obligación afectada; no decide
el nuevo alcance ni modifica código. Product Owner (`A2`) determina la relación
con requisitos y Tech Lead (`A4`) evalúa la solución, los límites técnicos y el
bloqueo. Product Coach (`A1`) presenta su recomendación al stakeholder, que
decide cada posible ampliación o aceptación de riesgo antes de ejecutarla.
Las correcciones inequívocas dentro de la historia siguen la autorización y
los límites vigentes, sin añadir una consulta obligatoria por cada defecto.

Un caso nuevo puede revelar incumplimiento de un requisito existente. Una
solución costosa puede ser un replan sin requisito nuevo. Ni la novedad del test,
ni el esfuerzo, ni la severidad deciden por sí solos que haya ampliación.
No se permite descartar una violación aplicable de seguridad, estándares o
calidad únicamente por no figurar literalmente en el listado de criterios.

### SPR-004 — Disposición y ampliación bloqueante acotada
Las disposiciones son:

| Situación | Acción |
|---|---|
| Incumplimiento dentro del alcance y límites de la historia | Corregir y revisar el delta. |
| Obligación existente del PRD que exige cruzar límites o rediseñar la historia | Tech Lead (`A4`) replantea; Product Owner (`A2`) confirma que no se añaden requisitos. No hay edición fuera de límites antes de asignarla. |
| Requisito nuevo, no bloqueante y cuyo aplazamiento acepta el stakeholder | Completar la historia si satisface sus obligaciones vigentes y registrar el pendiente mediante `SPR-005`. |
| Requisito nuevo bloqueante y acotado | Bloquear la historia y proponer un delta al PRD abierto: requisito, criterios, impacto y plan afectados. Product Owner (`A2`) y Tech Lead (`A4`) lo validan y el stakeholder autoriza antes de implementar. |
| Cambio sustancial, no acotable o sin acuerdo | Mantener el bloqueo y volver al refinamiento/replan ordinario; no usar la vía simplificada para eludirlo. |

La vía acotada revisa solo el delta y sus efectos, sin repetir el refinamiento
completo ni abrir un segundo circuito de QA/cierre. Product Owner (`A2`) aplica
al PRD el cambio autorizado y Tech Lead (`A4`) actualiza las historias; las
aprobaciones previas no se atribuyen a contenido modificado. Durante W5, el PRD
`READY` solo conserva esa disposición con la validación explícita del delta y
el go-ahead registrado; mientras se decide, la historia permanece bloqueada.
La necesidad detectada en QA requiere volver a implementación (`QA -> READY`)
y revalidar lo afectado antes de regresar a QA.

Un cambio es **acotado** solo si Product Owner (`A2`) y Tech Lead (`A4`) pueden
confirmar conjuntamente:
- Conserva el objetivo del PRD; el requisito adicional y sus incluidos/excluidos
  pueden expresarse con criterios concretos, sin abrir otra iniciativa.
- Se identifican todas las historias, interfaces, pruebas y aprobaciones afectadas;
  no queda una dependencia o decisión arquitectónica esencial sin resolver.
- La solución tiene límites asignables y un resultado verificable; no transforma
  el fix en el diseño abierto de un subsistema.
- No exige rebajar obligaciones vigentes ni saltar un gate. Las evaluaciones
  necesarias de dependencias, UX, seguridad y freshness siguen siendo exigibles.
- La autorización propuesta describe ese delta, no «cualquier cambio necesario»,
  y se respetan los límites y escalados existentes.

Si alguna condición no puede confirmarse, el cambio se trata como sustancial o
pendiente de definición y vuelve al refinamiento/replan ordinario. Un número de
archivos pequeño, una severidad alta o la aceptación de otra ronda no prueban
que el cambio sea acotado.

El requisito nuevo se planifica como una historia de desbloqueo dentro del mismo
PRD, con criterios del PO y dependencia explícita de la historia original, sin
introducir ciclos en el plan. Las tareas internas de esa historia no añaden
gates propios. Se aplica la revisión ordinaria al trabajo nuevo y al delta
afectado; no un segundo PRD, workflow o cierre. Si se rechaza la ampliación y la
dependencia sigue siendo necesaria, la historia original continúa bloqueada:
no se convierte en no bloqueante por falta de autorización.

Se actualizan `PID changes` y trazabilidad cuando corresponda, pero el PID no se
edita antes del cierre. La historia solo se desbloquea tras implementar y
verificar la dependencia autorizada. No aparecen nuevos estados documentales,
no se modifican PRDs `DONE` y los límites de expansión/replan siguen aplicando.
Esta excepción se limita a PRDs estándar abiertos durante implementación o QA.
En Increment (`W8`) los cambios de alcance mantienen su retorno a definición
(`W8.1`, estado `DRAFT`); no heredan la excepción de conservar `READY`.

| Momento | Historia y aprobaciones | PRD estándar |
|---|---|---|
| Se propone un requisito nuevo bloqueante | Historia `blocked`; no se implementa el delta. Se conserva la última versión aprobada y el cambio se presenta como propuesta. | Conserva su estado mientras se decide; no declara aprobados los requisitos propuestos. |
| PO/TL validan y el stakeholder autoriza el delta acotado en W5 | PO aplica requisitos/criterios; TL asigna la historia de desbloqueo y el plan revisado. Se invalidan solo las aprobaciones/evidencias afectadas. | Mantiene `READY` por esta excepción explícita, con autorización y conformidad ligadas al delta exacto. |
| Se autoriza el delta acotado desde W6 | Se asigna el trabajo afectado y se exige nueva revisión/validación antes de volver a QA. | `QA -> READY`; el nuevo contenido no conserva el resultado QA anterior. |
| Se verifica la historia de desbloqueo | La original puede pasar de `blocked` a trabajo pendiente/activo; no se declara aprobada automáticamente. | Continúa el flujo ordinario y sus gates. |
| No hay autorización o no se cumplen condiciones | Mantener el bloqueo; A1 presenta el refinamiento/replan o alternativa correspondiente. | No se usa la excepción; el retorno a definición se registra con el estado ordinario aplicable. |

### SPR-005 — Pendientes, deuda y propuestas al final
Al aceptar el stakeholder un aplazamiento, se registra una sola entrada con ID,
origen, tipo (defecto conocido, deuda técnica o requisito/mejora nuevos), impacto,
motivo de no bloqueo, decisión y evidencia. Se conserva el fallo conocido; no se
afirma que esté corregido. No se rebaja una obligación vigente sin una excepción
de riesgo explícita y coherente con las invariantes.

Al terminar Implementación (`W5`), antes de la transición a QA, Product Owner
(`A2`) consolida con Tech Lead (`A4`) un informe único, presentado por Product
Coach (`A1`), incluso si no hay pendientes. Agrupa trabajo relacionado en
propuestas de increments, sin crear automáticamente PRDs ni autorizar su
ejecución. Cada propuesta conserva el vínculo con sus hallazgos de origen.
En `W8.4` se incluye el mismo resumen en la entrega a validación.
Registro, decisiones y propuestas pendientes sobreviven al cleanup; no se borran
con los artefactos temporales ni se confunden con aceptación final del PRD.
El informe es una vista del registro y puede integrarse en el completion report,
no otra copia mantenida manualmente. Un hallazgo posterior durante QA actualiza
el mismo registro y resumen. Antes de cleanup, Product Owner (`A2`) conserva las
conclusiones y propuestas en el PRD o en decision records duraderos referenciados
por él; no basta dejar un enlace a un informe que se vaya a purgar. Las propuestas
futuras respetan las reglas de elegibilidad y no solapamiento de Increment (`W8`).

### SPR-006 — Continuidad de revisión e independencia del productor
Code Reviewer (`A8`) comienza en un contexto que no produjo el código y no
implementa cambios. Ese contexto persiste entre historias y correcciones del PRD
por defecto. Reanudarlo no degrada `independence` por no ser una sesión nueva;
se comprueba su separación respecto a todos los productores del código revisado.
No hereda la conversación completa ni el razonamiento del implementador, pero
puede consultar contratos, código, diffs, resultados y entregas factuales.

Si el harness no permite conservarlo o el contexto necesita relevo, el nuevo
reviewer usa la memoria común y un delta compacto. Se preservan asignación,
hallazgos y contadores. Si no se consigue separación del productor se mantiene
el fallback explícito `not_achieved`, nunca una afirmación falsa de independencia.
No se cambia la independencia de QA Engineer (`A6`) ni se fusiona su gate con A8.

### SPR-007 — Paralelismo y memoria común acotada
El plan asigna reviewers persistentes por familias coherentes solo cuando hay
líneas de revisión paralelas o una necesidad concreta de dividir el contexto.
Una corrección no provoca por sí misma una nueva asignación. Uno de los
reviewers realiza la consolidación integrada, sin otro agente coordinador.

Existe un único registro lógico de revisión por PRD: asignaciones, contratos por
referencia, hallazgos con IDs estables/familia/estado/evidencia y decisiones de
alcance/excepciones. Los reviewers consultan el índice y lo relevante al delta,
no todas las conversaciones. Los hallazgos relacionados se vinculan en vez de
duplicarse; uno cerrado solo se reabre con evidencia de persistencia o regresión.
Los updates concurrentes no pierden entradas ni decisiones; no se exige un único
archivo físico ni una nueva base de datos. Esta memoria es operacional: no
reemplaza al PID/PRD como fuente de requisitos.
La asignación identifica al responsable por PRD/familia y el contexto activo;
los miembros solo escriben sobre su trabajo o registran una decisión común con
atribución. Un conflicto concurrente de estado no se resuelve sobrescribiendo
silenciosamente una decisión: se conserva y se reconcilia antes de aprobar lo
afectado. Los hallazgos transversales tienen un responsable identificable y
enlaces a las familias afectadas, no una copia independiente por reviewer.

### SPR-008 — Reintentos incrementales y convergencia
El reintento comprueba hallazgos pendientes, cambios desde la versión revisada y
regresiones plausibles. Puede descubrir un defecto importante nuevo; ampliar la
investigación requiere un motivo concreto ligado al cambio o al contrato.
La evidencia se reutiliza solo si sigue vigente respecto al contenido del código,
requisitos y entorno relevantes; `HEAD` por sí solo no identifica cambios sin
commit. La revisión integrada comprueba interacciones y obligaciones globales,
sin repetir automáticamente la revisión completa de cada historia.

Ante fallo repetido se conserva el escalado inmediato existente y se identifica
qué obligación o familia sigue abierta, por qué la solución anterior no bastó y
qué contrato/estrategia y positivos/negativos acotados deben guiar la resolución.
No basta pedir autorización para otra ronda sin diagnóstico. Repartir una
historia, cambiar IDs de hallazgos o relevar contexto no borra su historial.
La nueva historia de desbloqueo mantiene su vínculo con el origen. El rechazo
pendiente de la historia original conserva sus intentos y disposición; no se
reinicia por cambiar el plan. Una historia realmente distinta tiene su propio
loop, sin borrar el anterior ni duplicar su mismo rechazo como si fueran varios.

### SPR-009 — Verificación proporcional y evidencia reutilizable
Tech Lead (`A4`) define pruebas focalizadas, regresiones pertinentes y puntos de
verificación global según impacto. Code Reviewer (`A8`) contrasta de forma
independiente lo necesario para su veredicto, sin repetir por defecto todas las
suites del productor. La integración y entrada a QA conservan la verificación
global aplicable. Se eliminan ejecuciones redundantes de suites solapadas cuando
no aporten una comprobación distinta; no se debilitan tests para lograr ahorro.
Una interrupción o petición de estado no justifica repetir pruebas si el código,
el entorno relevante y la evidencia completada no han cambiado.

### SPR-010 — Burocracia mínima con atribución conservada
Cada entrega transporta contexto estable por referencia y solo su delta. El
dictamen presenta veredicto, bloqueantes nuevos/pendientes, disposición de los
anteriores y referencias; logs, matrices y auditorías extensas se cargan bajo
demanda. No se repiten narrativamente restricciones, historia de decisiones ni
catálogos completos ya disponibles y vigentes.

Las herramientas completan y validan metadatos repetitivos, serialización de
telemetría, handoffs y progreso siempre que sea posible. El actor sigue siendo
responsable de sus eventos y del contenido de sus decisiones; no se centraliza
en A1 la autoría del trabajo de otros. Se mantienen eventos obligatorios,
feedback válido, persistencia de `pending_events` y pérdidas detectables.
Una misma decisión no necesita varias actas con el mismo contenido: se referencia.
La reducción no puede eliminar evidencia necesaria ni hacerla inaccesible al QA.

## Contratos mínimos y verificación del cambio
Los siguientes son contenidos lógicos, no una obligación de crear un archivo,
servicio o schema nuevo por fila. Se reutilizan plan, historias, review report,
handoff, progreso y decision records existentes. Los campos exactos, helpers y
compatibilidad se diseñan en Technical Design & Planning (`W4`).

| Contrato | Información mínima y responsabilidad |
|---|---|
| Historia lista para ejecución | PO/TL: corte acordado, valor de producto y resultado demostrable sobre dependencias declaradas, incluidos/excluidos y cobertura. PO: criterios con caso/resultado y referencias al PRD. TL: límites técnicos, contratos/interfaces y decisiones resueltas, dependencias, pasos necesarios, verificación y condiciones de escalado. Todo en el mismo plan. |
| Hallazgo | A8: ID estable, historia/familia, obligación afectada, evidencia reproducible o argumento verificable, impacto y estado. PO/TL: clasificación de alcance y recomendación cuando proceda. Las decisiones del stakeholder quedan referenciadas, no inferidas. |
| Delta de alcance | Identidad de la propuesta y versión/contenido afectado, requisito/criterios antes y después, plan e impacto, conformidades PO/TL, decisión explícita y revisiones/evidencias que deben renovarse. Puede ser una sección del PRD; nunca un sustituto de él. |
| Memoria y relevo | Asignación y contexto, índice de contratos y hallazgos, decisiones comunes, loops/intentos abiertos y referencias vigentes. El relevo carga ese índice y el delta pertinente, no una reconstrucción narrativa de la sesión. |
| Dictamen y handoff | Versión/contenido revisado, veredicto, IDs nuevos o pendientes, cambios de disposición y referencias a pruebas. El rechazo mantiene `rejection_feedback` válido, incluidos `prior_attempts` y self-check; las herramientas pueden ensamblar datos ya registrados. |
| Evidencia reutilizable | Identificación del contenido y configuración/entorno que afectan a la prueba, comando/check, resultado completo y referencia. Si su vigencia es desconocida, se considera pendiente, no éxito. No se exige auditar recursos ajenos al cambio ni probar criptográficamente el origen de un modelo. |

### Selección de comprobaciones
- Cambio local sin efectos sobre contratos compartidos: pruebas focalizadas y
  regresiones pertinentes, contrastadas por el reviewer. No implica por sí solo
  repetir layout, build, suites completas y auditorías globales en ambos agentes.
- Cambio de interfaz/contrato compartido: añadir sus consumidores e integración
  afectados. Si no puede determinarse el impacto, consultar a TL antes de dar
  por válida evidencia anterior o iniciar una campaña abierta.
- Antes de entrada a QA: mantener las comprobaciones globales aplicables. Un
  resultado ya ejecutado puede referenciarse si sigue siendo válido para el
  contenido y entorno actuales; no necesita ejecutarlo cada actor.
- Tras una interrupción: ejecutar solo lo incompleto o invalidado, no lo acabado
  únicamente porque haya una nueva sesión o petición de estado.

La selección queda en el plan/review report, sin un documento adicional. Las
comprobaciones deterministas validan estructura, referencias, estados, intentos
y decisiones registradas. El juicio de alcance, suficiencia del diseño y calidad
de revisión sigue siendo atribuible a PO/TL/A8; un campo `approved` o un fixture
no demuestra por sí solo que un agente realizó correctamente ese juicio.

## Criterios de aceptación y verificación
Los escenarios siguientes comprueban resultados del proceso, no prescriben una
campaña ilimitada de probes. Se usan fixtures/recorridos locales y comprobaciones
de contratos; no se necesitan llamadas pagadas ni una ejecución nativa por cada
caso. Un recorrido sintético no acredita comportamiento nativo.

| ID | Requisito | Caso y resultado esperado |
|---|---|---|
| AC-SPR-001 | SPR-001 | En un plan estándar y otro de Increment, TL dirige la descomposición y PO define la aceptación de producto mientras ambos acuerdan los cortes. Una obligación de producto añadida solo por TL no puede pasar como criterio aprobado, ni un corte técnico se considera cerrado antes de encajar con la aceptación del PO. No se crea un comité ni un gate por tarea. |
| AC-SPR-002 | SPR-002 | El ejemplo de «comparador de conformidad» con contratos sin resolver no se entrega como una única instrucción abierta: se concreta o divide en resultados verificables con valor para el producto. El plan enlaza PRD, aportación de cada historia, criterios observables y verificaciones, con incluidos/excluidos y contratos técnicos. |
| AC-SPR-003 | SPR-002 | Se aceptan varios criterios que cubren facetas de un requisito y un criterio con referencias múltiples justificadas. Se detecta un criterio sin trazabilidad o cuyo único contenido es ejecutar una suite, sin resultado de comportamiento. |
| AC-SPR-004 | SPR-003 | Un gate que ocurre antes de su productor se clasifica contra el contrato existente, aunque el negativo sea nuevo. Añadir soporte de un formato no comprometido se identifica como posible ampliación. Ni el esfuerzo ni la etiqueta de severidad sustituyen esa evaluación. |
| AC-SPR-005 | SPR-003, SPR-004 | Una corrección que cruza límites de archivos, pero no añade requisitos, queda parada hasta replan/asignación; no se abre un increment por defecto ni se amplía la historia por decisión del implementador o reviewer. |
| AC-SPR-006 | SPR-004 | Ante requisito nuevo bloqueante y acotado, la original queda bloqueada y el delta exacto recibe validación PO/TL y autorización del stakeholder; se actualizan PRD/criterios/plan y se asigna una historia de desbloqueo sin ciclos. Solo tras implementarla y verificarla puede continuar la original, sin aprobación automática. No se repiten partes intactas de readiness ni se crea otro cierre. |
| AC-SPR-007 | SPR-004 | Una propuesta sin autorización, con contrato esencial sin resolver, cambio de objetivo o alcance abierto no usa la vía acotada. Tampoco elude un límite/escalado. Se preservan bloqueo, historial y contenido no autorizado; en QA el delta autorizado provoca `QA -> READY` y revalidación afectada. En W8 se mantiene el retorno ordinario a DRAFT/W8.1. |
| AC-SPR-008 | SPR-005 | Un hallazgo fuera de alcance no bloqueante, aceptado por el stakeholder, permite completar la historia conforme al contrato vigente; se conserva una entrada y el fallo conocido, sin crear automáticamente un increment. Un incumplimiento vigente no desaparece por renombrarlo «deuda». |
| AC-SPR-009 | SPR-005 | Dos hallazgos relacionados producen una vista consolidada y una propuesta agrupada con ambos orígenes, sin otro informe mantenido en paralelo. Un hallazgo posterior en QA actualiza ese registro. Con cero pendientes el resumen lo indica. Tras purgar tmp/exchanges, PRD/decision records duraderos conservan decisiones y pendientes; el informe no autoriza implementación ni acepta el PRD. |
| AC-SPR-010 | SPR-006 | Dos historias secuenciales y una corrección se revisan en el mismo contexto A8 no productor; se preserva independencia y memoria. Asignar como reviewer al productor de parte del código no puede declararse `achieved`. El gate A6 sigue separado. |
| AC-SPR-011 | SPR-007 | Dos familias independientes pueden implementarse y revisarse en paralelo, con owners/contextos persistentes distintos. Sus updates conservan hallazgos y una decisión común; un conflicto de disposición no puede sobrescribirse ni producir aprobación hasta reconciliarse. Una variante conocida se vincula a su familia y un hallazgo transversal tiene un responsable, no dos copias. Uno de los reviewers consolida integración sin otro coordinador. |
| AC-SPR-012 | SPR-006, SPR-007 | Un relevo recupera asignación, hallazgos, decisiones y contadores mediante registro/delta, sin importar el historial completo del implementador ni rehacer automáticamente análisis cerrado. Si no hay aislamiento se registra el fallback existente. |
| AC-SPR-013 | SPR-008 | En un reintento se revisan el delta y riesgos relacionados; nueva evidencia grave puede abrir un hallazgo. Cambios relevantes en código sin commit, criterios o entorno invalidan evidencia previa pertinente aunque `HEAD` sea idéntico. |
| AC-SPR-014 | SPR-008 | Un rechazo repetido escala con explicación de la familia abierta, insuficiencia del fix y estrategia verificable. Un cambio de contexto, división de historia o ID distinto no reinicia el loop original ni autoriza otra ronda. La historia de desbloqueo enlaza su origen y puede tener su propio loop, sin borrar ni duplicar los rechazos originales. |
| AC-SPR-015 | SPR-009 | Una corrección local y una que cambia un contrato compartido seleccionan verificaciones diferentes con motivo explícito. La primera no repite toda la campaña por defecto; la segunda amplía comprobaciones pertinentes. La entrada a QA conserva verificación global. |
| AC-SPR-016 | SPR-009 | Una reanudación con evidencia completa y contenido/entorno intactos no repite la suite por la interrupción. Una prueba incompleta o evidencia invalidada no se reutiliza como éxito. |
| AC-SPR-017 | SPR-010 | En una segunda ronda el despacho y dictamen usan referencias estables y delta, sin copiar informes, catálogos o restricciones completos. El rechazo conserva feedback válido y acceso a las evidencias; herramientas resuelven metadatos sin alterar autoría de eventos. |
| AC-SPR-018 | SPR-010 | Los recorridos de escritura bloqueada/reanudación siguen conservando `pending_events`, trazas y pérdidas detectables. Con tokens `unavailable` el proceso funciona sin inventar consumo, imponer presupuestos ni afirmar ahorro cuantificado. |
| AC-SPR-019 | SPR-001, SPR-002 | En un ejemplo hipotético cuyo PRD exige exportación básica y filtrada, la propuesta de historias «BD», «API» y «UI» con el mismo criterio «descargar CSV» no se acepta como tres resultados de producto. PO/TL pueden replantearla como exportación básica y exportación filtrada, con tareas técnicas por capa y criterios propios comprobables sobre sus dependencias. El caso no añade esas capacidades al PRD real. |
| AC-SPR-020 | SPR-001, SPR-002 | Si al definir la aceptación el PO descubre que una historia requiere resultados aún no asignados, o que agrupa capacidades heterogéneas, ambos revisan el corte antes de implementarlo; no alargan o copian criterios para encajar artificialmente. Repartir facetas de un requisito conserva trazabilidad y aceptación propia; referencias a una obligación transversal común no se rechazan como duplicación indebida. |
| AC-SPR-021 | SPR-002 | Se distingue una tarea por capa de una historia con aporte verificable. Una foundation necesaria tiene capacidad habilitada y resultado propio acordados por PO/TL, sin atribuirse funcionalidad futura aún no entregada. La evaluación no exige historias sin dependencias ni un despliegue separado, y no usa un máximo arbitrario de criterios para aparentar un corte pequeño. |

### Evidencias de aceptación previstas
- Cada caso se acompaña de su entrada/fixture, expectativa y salida observada;
  se separan validación estructural, resultado del recorrido y juicio de revisión.
- Se reutilizan casos positivos y negativos entre requisitos relacionados, sin
  repetir una campaña completa por fila ni añadir verificaciones nativas no
  autorizadas. El escenario de memoria persistente simula creación/reanudación,
  asignación y separación de productores sin afirmar que prueba cognición real.
- La revisión documental comprueba que roles, workflows, skills, schemas y
  herramientas no siguen exigiendo otro contexto A8 para cada corrección ni
  atribuyen unilateralmente al TL los criterios del PO, y que no presentan la
  partición técnica y la aceptación como entregas cerradas secuenciales.
- Los casos de independencia, scope, fallback, pending events y cleanup son
  controles de no regresión. Una reducción del texto o de las ejecuciones
  duplicadas no basta si alguno deja de cumplirse.

## Compatibilidad, límites y decisiones sustituidas
- Se conserva la separación de producto, diseño, implementación, revisión y QA.
  Reviewer persistente no significa self-review ni permiso de edición de código.
- Se sustituye la exigencia de contexto nuevo para cada ronda A8 por aislamiento
  inicial y continuidad verificable respecto a los productores. La exigencia de
  contexto independiente para QA Engineer (`A6`) permanece.
- Se amplía la autoría de criterios a Product Owner (`A2`) en W4/W8; Tech Lead
  (`A4`) sigue dirigiendo la partición y persistiendo el plan, pero el corte de
  cada historia se acuerda con el PO a la vez que su aceptación de producto.
- La vía de cambio acotado es una excepción explícita a reenviar cualquier
  modificación de requisitos al refinamiento completo: solo delta validado,
  autorización del stakeholder y límites vigentes. No evita gates de seguridad,
  dependencia, UX, freshness, QA, aceptación final ni política de commits.
- Los campos/validaciones existentes deben evolucionar sin invalidar ni
  reescribir silenciosamente historias, eventos, revisiones o decisiones previos.
  Cualquier versión o compatibilidad necesaria se diseña antes de migrar.
- Los nuevos contratos rigen los planes nuevos que adopten esta versión. El
  trabajo activo o fijado a otro snapshot no se migra ni reinterpreta sin
  decisión explícita. La lectura de registros históricos no inventa criterios,
  conformidades, modelos o decisiones que no se registraron.
- Los pendientes duraderos se promueven antes de cleanup; su ubicación y formato
  se elegirán reutilizando PRD/decision records, sin una segunda fuente de requisitos.

- `decision-supersedes`:
  - `supersedes_decision_id`: `SD-RED-006` se precisa para continuidad de A8;
    `FR-009` y la sección Technical stories precisan la responsabilidad de criterios;
    el routing de cambios de alcance de W5 admite la vía acotada descrita arriba.
  - `new_evidence_refs`: evidencia local de la sesión de adapters y decisiones
    del stakeholder recogidas en Alcance y `SPR-001..SPR-010`.
  - `impact_assessment`: cambian contratos de planificación, revisión y replan,
    no el gate owner, la independencia frente al productor ni los límites.
    Los textos históricos se conservan; las reglas nuevas solo rigen cuando se
    implemente y adopte este PRD, no al redactarlo.

## Dependencias e impacto previsto
La implementación deberá mantener coherentes `core/` (modelo, independencia,
artefactos, límites y schemas afectados), roles Product Owner (`A2`), Tech Lead
(`A4`), Code Reviewer (`A8`), Product Coach (`A1`) y las instrucciones de
ejecución/escalado de Software Engineer (`A5`) y Frontend Engineer (`A7`).
Las skills de refinamiento, planificación, implementación, revisión y registro
y los pasos afectados de W2/W3/W4/W5/W6/W8 deben distinguir el routing ordinario
de la excepción acotada, sin cambiar la independencia ni el gate de QA
Engineer (`A6`). No se exige crear pasos nuevos en todos esos workflows.
Las comprobaciones deterministas, tests y proyecciones generadas deben reflejar
las mismas reglas; no se escriben forks de prompts en cada harness.

No se propone una dependencia nueva de terceros ni un requisito de
instrumentación nativa. La adaptación a retención/reanudación de contexto depende
de capacidades reales del harness y declara sus limitaciones. El PRD de adapters
es referencia y posible punto de coordinación, no autorización para cambiar su
trabajo activo ni prerequisito para definir estas reglas canónicas.

## Riesgos y cuestiones de refinamiento
- `R-SPR-001` Detallar más cada historia puede consumir el ahorro: usar el
  contrato mínimo, referencias reutilizables y tareas internas sin gates.
- `R-SPR-002` Un reviewer persistente puede arrastrar sesgos: comprobar deltas y
  evidencia, permitir hallazgos nuevos y relevo sin perder memoria.
- `R-SPR-003` Familias demasiado finas replican contextos; demasiado amplias
  serializan. La asignación se justifica por el plan y dependencias reales,
  no por un reviewer por defecto ni un tamaño fijo arbitrario.
- `R-SPR-004` Etiquetar como deuda puede ocultar un incumplimiento: conservar
  obligación, evidencia, disposición y autorización; no saltar invariantes.
- `R-SPR-005` Reducir pruebas puede dejar regresiones: selección por impacto,
  evidencia vinculada a contenido y verificación global antes de QA.
- `R-SPR-006` Una partición por capas puede trasladar al PO un corte imposible
  de aceptar como producto: ajustar historias y criterios conjuntamente,
  conservar tareas técnicas dentro de los cortes y no duplicar resultados
  completos en historias que solo entregan fragmentos.
- `Q-SPR-001` Resuelta a nivel de producto en Contratos mínimos: qué información
  debe existir, quién la aporta y qué artefactos se reutilizan. Serialización y
  campos exactos son diseño de W4, no otro sistema documental.
- `Q-SPR-002` Resuelta en `SPR-004`: condiciones acumulativas de cambio acotado,
  historia de desbloqueo, contenido autorizado, routing READY/QA y exclusión de
  la excepción en W8. No hay umbrales de tokens/tiempo ni exención de límites.
- `Q-SPR-003` Decisión técnica pendiente de W4, no una obligación de producto
  abierta: seleccionar helpers/versionado compatibles, persistencia concurrente
  y recuperación bajo los resultados exigidos por `SPR-006`, `SPR-007` y
  `SPR-010`. Debe resolverse antes de entregar esas historias al implementador.
  Resuelta posteriormente mediante `TD-SPR-1..4`, recogidas en Implementation
  record; se conserva arriba el contexto de readiness.

## Refinement record
- `2026-11-27`: refinamiento documental autorizado por «Adelante» como respuesta
  al siguiente paso de refinar el borrador, no autorización de implementación.
- Se concretan responsabilidad PO/TL, contratos mínimos reutilizables,
  condiciones de la vía acotada, estados y dependencia de desbloqueo,
  conservación duradera de pendientes, conflictos de memoria común y selección
  de verificaciones. No se añaden presupuestos ni otro comité.
- Se explicita que la excepción de alcance es para PRDs estándar abiertos;
  Increment (`W8`) mantiene su ciclo de redefinición. Se limita la migración a
  adopción explícita y se diferencia comprobación mecánica de juicio profesional.
- Transición documental `DRAFT -> TO REFINE`: preparado para revisión de
  Readiness (`W3`). No se han emitido votos, aprobado factibilidad en comité,
  declarado conformidad nativa ni implementado el comportamiento descrito.
- Comprobaciones de esta redacción: `tools/check_layout.py`, 2.893 checks
  correctos; trazabilidad interna de diez requisitos y dieciocho criterios,
  IDs únicos y sin espacios finales. Son comprobaciones documentales, no
  evidencia de ejecución de los escenarios futuros de este PRD.
- Aclaración posterior del stakeholder: no basta que PO/TL validen al final una
  partición técnica. Se refina `SPR-001` para co-definir cortes y criterios,
  manteniendo liderazgo técnico y autoría de aceptación del PO. `SPR-002`
  exige valor/aportación verificable de producto, criterios propios por
  escenario/faceta y tratamiento explícito de tareas por capa y foundations.
  Se añaden `AC-SPR-019..021`; el PRD conserva `TO REFINE`, sin votos nuevos.

## Readiness committee
- Fecha: `2026-11-27`; `vote_iteration_count=1`.
- Alcance revisado: `SPR-001..SPR-010`, `AC-SPR-001..AC-SPR-021`, contratos
  mínimos, compatibilidad, riesgos y `PID changes`, incluida la última
  aclaración del stakeholder sobre slicing conjunto.
- Ejecución: `sequential_pack`, `independence=not_required`. Esta misma sesión
  asume secuencialmente las responsabilidades PO, UX y TL con el overlay
  Committee Member (`committee_member`); no se han lanzado agentes separados
  ni se presentan estos votos como opiniones independientes entre modelos.
  Readiness (`W3`) permite esta ejecución; no sustituye el aislamiento exigido
  al posterior Code Reviewer (`A8`) ni a QA Engineer (`A6`).
- Product Coach (`A1`) consolida sin votar; la responsabilidad de registrar el
  contenido del PRD corresponde a Product Owner (`A2`).

### Checklist por responsabilidad
| Miembro | Resultado | Comprobación y conclusión |
|---|---|---|
| Product Owner (`A2`) | `PASS` | Casos de uso y criterios cubren slicing conjunto, trazabilidad flexible, clasificación de hallazgos, autorización de scope y deuda diferida. El PO conserva autoría de aceptación de producto, el stakeholder decide ampliaciones/riesgos y no se introduce delegación implícita. Los negativos distinguen defecto existente de requisito nuevo, y completar la historia de desbloqueo no aprueba la original. No hay una decisión de producto pendiente que impida planificar. |
| UX (`A3`) | `PASS`, voto `n/a` | El alcance modifica coordinación y contratos internos, no diseña UI/CLI, formato visual ni un canal nuevo de interacción. Se mantiene `visual_slice=false`; no se afirma una validación visual realizada. Si W4 identifica una superficie visible adicional, deberá declararla y pasar su revisión antes de implementarla. |
| Tech Lead (`A4`) | `PASS` | Es viable evolucionar roles, workflows, schemas y helpers locales sin un servicio o motor nuevo. La continuidad A8 conserva separación de productores, el paralelismo admite owners por familia, y la evidencia se vincula a contenido/entorno, no solo HEAD. La excepción de scope y sus transiciones son cambios propuestos explícitos, no contradicciones ocultas con la regla actual. Los tests incluyen concurrencia, fallback, loops, QA y cleanup. La serialización, helpers y compatibilidad de Q-SPR-003 son decisiones técnicas de W4 que deben cerrarse antes de asignar historias, no requisitos de producto sin definir. |

### vote_record
Registro estructurado conforme a `vote.v1`; los pesos solo sirven para análisis,
no reemplazan la unanimidad de los votos elegibles.

```json
{
  "vote_record_id": "SPR-readiness-01",
  "work_id": "PRD-product-coach-v4-story-planning-review-efficiency-01",
  "committee": "readiness",
  "iteration": 1,
  "visual_slice": false,
  "votes": [
    {
      "voter": "A2",
      "role": "PO",
      "vote": "approve",
      "rationale": "Alcance y valor claros, slicing y criterios co-definidos con autoría del PO, trazabilidad al PRD sin cardinalidad artificial, decisiones de ampliación y riesgo reservadas al stakeholder y criterios positivos/negativos verificables. Sin bloqueos de producto pendientes.",
      "weight": 1,
      "checklist_result": "PASS"
    },
    {
      "voter": "A3",
      "role": "UX",
      "vote": "n/a",
      "rationale": "No se diseña una superficie UI/CLI ni un canal nuevo de interacción en este alcance; se revisan contratos y coordinación internos. No es una aprobación visual. Una superficie añadida en W4 requerirá reclasificación y revisión UX antes de implementarse.",
      "weight": 1,
      "checklist_result": "PASS"
    },
    {
      "voter": "A4",
      "role": "TL",
      "vote": "approve",
      "rationale": "Factible sobre los artefactos y herramientas locales existentes, con cambios explícitos y comprobables en planificación, scope, continuidad A8 y burocracia. Concurrencia, aislamiento de productores, compatibilidad, invalidación de evidencia y límites tienen resultados de aceptación definidos. Q-SPR-003 se resuelve en diseño W4 antes de entregar trabajo al implementador; no exige otro servicio, runtime o dependencia para satisfacer el producto.",
      "weight": 2,
      "checklist_result": "PASS"
    }
  ],
  "weighted_result": "3/3",
  "unanimity_result": "pass",
  "decision": "READY"
}
```

### Decisión y siguiente paso
- Unanimidad de los miembros elegibles; UX `n/a` no se cuenta como aprobación
  ni como ausencia de miembro. No hay rechazo, feedback de rechazo ni override.
- Transición `TO REFINE -> READY` tras consolidar esta iteración.
- Siguiente: Technical Design & Planning (`W4`) para resolver Q-SPR-003 y
  producir arquitectura y plan conjunto. Esta autorización de comité no
  autoriza implementar, aplicar `PID changes`, migrar trabajo activo, reanudar
  harness adapters ni hacer commits; la preautorización sigue sin concederse.
- La evaluación es documental: no acredita comportamiento implementado,
  resultados de QA, conformidad nativa ni ahorro medido de tokens.
- Comprobaciones del registro: `vote.v1` válido mediante
  `tools/workflow_rules.py`; `consolidate_votes` calcula `3/3`, `pass`, `READY`,
  sin errores ni escalado. Se comprueban diez requisitos y veintiún criterios
  con IDs únicos y cobertura completa, y 2.893 checks de layout correctos.

## PID changes
Los `After` se escriben en inglés para mantener el idioma del PID y se aplican
solo al cierre de este PRD. IDs `FR-NEW-n` son provisionales y locales.
Los cambios de sección preservan contenido no afectado (git, permisos, QA y
reglas de Increment); no sustituyen las secciones completas por un resumen.

| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | FR-009 | "`W4` produces architecture, technical stories with verifiable acceptance criteria, and an execution plan with declared parallelism." | `W4` produces architecture and an execution plan with declared parallelism. `A4` leads technical decomposition and plan persistence; `A2` owns concrete product-oriented acceptance criteria traceable to the PRD. Both iteratively co-define story slices and criteria so each story has a demonstrable product contribution over its declared dependencies, rather than appending acceptance to closed technical slices. They confirm scope and coverage before implementation, without a rigid one-requirement-per-criterion rule. |
| MODIFY | FR-014 | "`A8` reviews each implemented story and then performs a final integrated review of the full PRD change, focused on cross-story consistency. In both reviews it looks for code inconsistencies and standards compliance. `A8` owns the code-review gate." | `A8` owns story and integrated code-review gates, checking code consistency and effective standards. Review contexts remain separate from producers and persist across retries and stories by default; real parallel review uses persistent owners per coherent family and shared review memory. One reviewer consolidates integration without automatically repeating approved story reviews. |
| MODIFY | FR-020 | "Every retry declares `change_rationale`; repeated failures escalate immediately." | Every retry declares `change_rationale`; repeated failures escalate immediately with the unresolved obligation or defect family, why the previous fix failed, and a bounded resolution strategy. Context replacement, finding renaming or story repartitioning never resets the loop history or authorizes another attempt. |
| MODIFY | FR-062 | "Every step records `execution_mode` and `independence`; `A8` review and `A6` validation require a fresh context, and when it is unavailable the run continues and the stakeholder is informed once per session." | Every step records `execution_mode` and `independence`. `A8` initially runs in a context separate from all producers of the reviewed code and may resume that review context across stories and retries while preserving separation. `A6` validation retains its independent fresh-context requirement. If independence is unavailable, record `not_achieved`, continue under the existing fallback and inform the stakeholder once per session. |
| MODIFY | NFR-004 | "Context efficiency: each agent loads only its role, its skills, and the current workflow step." | Context efficiency: each agent loads applicable role rules, skills and the current step only. Stable contracts and existing evidence are referenced and loaded on demand; retry handoffs carry deltas. Reviewers preserve review memory without inheriting full producer conversations. |
| MODIFY | NFR-007 | "Observability overhead must not dominate the work: telemetry is append-only and lightweight." | Process overhead must not dominate the work. Telemetry remains append-only, lightweight and attributable to its actor; tools populate repetitive metadata. Progress, handoffs and review reports reuse facts and evidence by reference, preserving mandatory events, valid rejection feedback and detectable pending-event losses without duplicate narratives. |
| ADD | FR-NEW-1 | none | Before a fix, distinguish an existing obligation, a technical replan and a new requirement. `A2` and `A4` recommend scope and blocking disposition; `A1` obtains the stakeholder decision for each proposed scope extension or accepted risk. A new test or high implementation effort alone does not imply a new requirement. |
| ADD | FR-NEW-2 | none | A bounded new requirement blocking an open standard PRD story may use delta-only `A2`/`A4` validation and explicit stakeholder authorization in that PRD. Keep the original story blocked and assign a new unblocking story until the approved dependency is implemented and verified; update affected criteria, plan and PID changes, preserve unrelated approvals and original loop history, respect existing limits and return substantial changes to normal refinement. W8 scope changes retain their existing redefinition path. |
| ADD | FR-NEW-3 | none | Stakeholder-approved nonblocking out-of-scope findings are recorded once with type, impact, evidence and decision. At implementation completion, `A2` and `A4` consolidate a report and grouped increment proposals presented by `A1`; no automatic increment creation or implementation is authorized. Unresolved records and decisions survive cleanup. |
| ADD | FR-NEW-4 | none | Review retries verify the fix delta, pending findings and plausible regressions, reusing evidence only while relevant source content, requirements and environment remain valid. Verification is selected by impact, global verification remains before QA, and a serious new evidenced defect is not suppressed to save work. |
| MODIFY | Technical stories (temporary) | Stories are created by A4 with boundaries, dependencies and technical acceptance criteria; the section does not define PO ownership, executable detail or joint scope confirmation. | Add PO ownership of product-oriented acceptance criteria and TL leadership of technical decomposition and verification. Both iteratively agree story slices, criteria and demonstrable product contribution over declared dependencies, not closed technical stories followed by acceptance. Prefer vertical capability/scenario slices with technical tasks inside them. Split requirement facets without duplicating an undelivered end-to-end outcome across layer-only stories; reference genuinely shared quality obligations. Necessary foundations need explicit enabling value and their own verifiable result. Include scope/exclusions, resolved interfaces, concrete examples and escalation conditions without per-task gates. Preserve temporary storage and durable-decision cleanup rules. |
| MODIFY | Roles and executions | Execution modes describe subagent as a fresh context and require fresh review/QA contexts without an explicit A8 continuation policy. | Define initial independent A8 assignment plus resumable review contexts, persistent family owners for real parallelism, shared logical review memory, compact replacement and integrated ownership. Preserve producer-separation checks and fallback telemetry; A6 independence, git and recovery policies remain unchanged. |
| MODIFY | Documents and states | Scope changes normally return to refinement; no bounded blocking-amendment exception is defined for an active standard PRD. | Add an explicit delta-only approval path for bounded blocking amendments to an open standard PRD: preserve its objective, identify the exact additional requirement and affected contracts/approvals, resolve essential design and dependencies, assign verifiable unblocking work, obtain A2/A4 delta validation and stakeholder authorization, and respect existing gates/limits. Otherwise use ordinary refinement. Original story remains blocked pending verified resolution; READY content needs explicit delta validation, QA changes return to READY for affected implementation and validation. W8 retains redefinition on scope changes. No new document states, direct READY PID edits, closed PRD edits or exemptions from gates/limits are introduced. |

## Freshness check record
- `2026-11-27`, redacción del borrador: `pid_ref`
  `411ea377dc03bc863e7c067281f5fd446a3b0f5a`; current PID commit
  `411ea377dc03bc863e7c067281f5fd446a3b0f5a`; resultado `fresh`,
  `pid_worktree_dirty=false`, sin operaciones fallidas. Las diez operaciones
  sobre IDs pasan el check mecánico; las tres operaciones de sección con
  `before` resumido requieren revisión semántica en refinamiento/cierre.
  No sustituye los checks de preimplementación y cierre.
- `2026-11-27`, primer refinamiento documental: mismo `pid_ref` y current PID
  commit; resultado `fresh`, PID sin cambios de working tree y sin operaciones
  fallidas. Se mantiene la distinción entre diez operaciones comprobadas
  mecánicamente y tres cambios de sección sujetos a juicio semántico.
- `2026-11-27`, comité de readiness, iteración 1: mismo `pid_ref` y current PID
  commit; check mecánico `fresh`, PID sin modificar y sin operaciones fallidas.
  Los cambios de sección y las nuevas reglas de proceso se han contrastado
  documentalmente en el checklist; no se afirma que el check mecánico valide
  por sí solo su semántica ni se omiten los futuros checks de W4.6 y W7.2.
- `2026-11-28`, cierre W7.2 tras aceptación explícita: `pid_ref` y último
  commit del PID `411ea377dc03bc863e7c067281f5fd446a3b0f5a`; resultado `fresh`,
  PID sin cambios ajenos antes de aplicar el delta y sin operaciones fallidas.
  A2 revisa semánticamente las operaciones 11–13: se preservan git, recuperación,
  gate/independencia A6, estados y redefinición W8. No se migran snapshots activos
  ni se reescriben PRDs históricos.

## Implementation record
### Estado final aceptado
- **A8 aprobado**: historias S1–S4 y revisión integrada.
- **A6 aprobado**: validación técnica independiente y consolidación W6.
- **A2 aprobado**: validación funcional, 21/21 criterios, ejecución
  `sequential_pack` con `independence=not_required`.
- **0 hallazgos abiertos, 0 pendientes/deuda y 0 propuestas de increments**.
  `SPR-A8-001` quedó resuelto sin borrar su rechazo original.
- Stakeholder acepta explícitamente el `2026-11-28`; se completa W7 con
  `QA -> DONE` y aplicación de las trece operaciones al PID. El commit de cierre
  contiene únicamente el PID y este PRD; el código permanece sin commit.
- Informe consolidado duradero:
  `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/A6-technical-consolidated-1.json`.

### Autorización y estado inicial de la entrega — 2026-11-27
- Después del comité, el stakeholder autorizó expresamente: «procede con la
  implenentacion no me preguntes nada a no ser que te salga una duda bloqueante,
  me voy a ir y dejaré esto trabajando». Sustituye la ausencia de autorización
  registrada en el momento de readiness; no es aceptación final ni permiso de
  commit, cierre, modificación del PID o reanudación de harness adapters.
- Implementadas S1–S4 y completada la autocomprobación determinista. El PRD
  conserva `READY`: no se han emitido veredictos A8 independientes, completado
  los gates A6/A2 de W6 ni autorizado el cierre.
- El plan operacional está en
  `.productcoach/tmp/PRD-product-coach-v4-story-planning-review-efficiency-01/plan.md`.
  Las decisiones y resultados que deben sobrevivir a ese archivo se conservan aquí.

### Diseño resuelto y capacidades entregadas
- `TD-SPR-1` — Evolución aditiva de `story.v1`: `planning_version=2` exige
  contenido ejecutable, criterios de A2 y referencias PO/TL ligadas al contenido.
  `check_plan` verifica trazabilidad suministrada, duplicación exacta de casos,
  dependencias y vínculos de desbloqueo. Las historias históricas siguen
  legibles; no se migran ni se inventa una conformidad.
- `TD-SPR-2` — Helpers locales stdlib en `tools/delivery.py`, sin servicio,
  nuevas dependencias ni ejecución de comandos contenidos en datos. Memoria
  durable en decision-logs por PRD, bloqueo exclusivo, revisión esperada y
  reemplazo atómico. Se preservan evidencia, ownership, decisiones, loops y
  autorizaciones de continuación; los conflictos no se sobrescriben.
- `TD-SPR-3` — `scope_change.v1` describe la propuesta exacta, evaluaciones,
  impacto y referencias de autorización. El helper calcula la disposición,
  nunca modifica el PRD/PID ni aprueba al stakeholder. La vía estándar acotada
  reutiliza W4.4..W4.6 y mantiene bloqueada la original. W8 conserva redefinición
  en W8.1/DRAFT y fixes/replans en W8.4.
- `TD-SPR-4` — Evidencia identificada por archivos explícitos, requisitos,
  identidad del check y entorno relevante declarado; no por HEAD. Selección de
  verificaciones por impacto y helpers de handoff/progreso. Telemetría
  `record --context` reutiliza metadatos del actor sin atribuir dictámenes,
  inventar tokens ni perder el tratamiento existente de eventos pendientes.
- `core/delivery.md` reúne el contrato y el uso de helpers. Roles, skills,
  W4/W5/W6/W8, modelo documental, cleanup, schemas, validadores e índice generado
  reflejan planificación conjunta, continuidad A8 y control de alcance. A6
  mantiene su gate separado y política de contexto independiente fresco.

### Evidencia local reproducible
- `python3 -m unittest tests.delivery.test_delivery`: **53 tests, OK**.
- `python3 -m unittest discover -s tests -t .`: **278 tests, OK**; conserva los
  225 tests de base y añade los 53 anteriores. Última ejecución: 28,808 s;
  no se interpreta esta duración como coste ni ahorro.
- `python3 tools/check_layout.py`: **3.004 checks, OK**.
- `python3 tools/build_adapters.py --check`: índice generado actualizado.
- `git diff --check`: sin errores.
- `python3 tools/pid_freshness.py check docs/product/v4/PRDs/PRD-product-coach-v4-story-planning-review-efficiency-01.md`:
  **fresh**, PID sin cambios de working tree; mismo commit de `pid_ref`,
  sin operaciones fallidas. Las tres operaciones de sección conservan su
  comprobación semántica pendiente para revisión/cierre; no se han aplicado.

La tabla enlaza pruebas ejecutadas y reglas implementadas. Los fixtures
suministran juicios de clasificación/ownership: comprobar una referencia o
calcular una ruta no acredita el juicio profesional ni una ejecución nativa.
Los nombres de método siguientes pertenecen a `tests/delivery/test_delivery.py`.

| Criterio | Evidencia y resultado mecánico observado |
|---|---|
| AC-SPR-001 | `test_joint_roles_on_standard_and_increment_and_qa_stays_separate`, `test_missing_or_unilateral_agreement`: planificación A4/A2 y negativos de conformidad; PASS. |
| AC-SPR-002 | `test_joint_plan_accepts_concrete_vertical_slices`, `test_traceability_and_observable_result`: contenido ejecutable y negativos estructurales; PASS. La suficiencia real del diseño requiere juicio PO/TL. |
| AC-SPR-003 | `test_multiple_facets_and_shared_quality_refs`, `test_traceability_and_observable_result`: facetas/refs múltiples aceptadas y casos sin resultado/refs rechazados; PASS. |
| AC-SPR-004 | `test_existing_defect_and_technical_replan_are_not_new_scope`, `test_bounded_amendment_keeps_original_blocked`: rutas distintas según clasificación aportada; PASS. No se automatiza inferir alcance por coste, severidad o novedad del test. |
| AC-SPR-005 | `test_existing_defect_and_technical_replan_are_not_new_scope`: replan conserva bloqueo y no aplica cambios; PASS. La prohibición de editar fuera de límites está en las instrucciones de ejecución. |
| AC-SPR-006 | `test_bounded_amendment_keeps_original_blocked`, `test_authorization_is_bound_to_exact_delta`, `test_unblocking_plan_links_dependency_without_cycles`: vínculo, bloqueo, contenido exacto y ciclos; PASS. |
| AC-SPR-007 | `test_each_bounded_condition_matters`, `test_pending_rejected_or_missing_approval_never_authorizes`, `test_expansion_limit_and_w8_are_not_bypassed`, `test_qa_returns_to_implementation`: rechazo de la vía acotada y transiciones; PASS. |
| AC-SPR-008 | `test_defer_only_after_explicit_safe_disposition`, `test_known_defect_risk_is_explicit_not_called_fixed`, `test_deferred_status_requires_exact_authorized_record`: disposición explícita y fallo conservado; PASS. |
| AC-SPR-009 | `test_grouped_debt_report_survives_tmp_cleanup`, `test_zero_pending_and_no_automatic_increment`, `test_unresolved_findings_remain_visible_in_summary_and_cleanup_refs`: vista agrupada, cero y persistencia; PASS. |
| AC-SPR-010 | `test_persistent_context_and_new_producer_check`, `test_telemetry_rejects_self_review_disguised_as_achieved`: separación registrada frente a todos los productores; PASS. No demuestra cognición o aislamiento real de un harness. |
| AC-SPR-011 | `test_parallel_revision_conflict_is_visible_not_data_loss`, `test_conflicting_common_decisions_are_not_overwritten`, `test_families_share_registry_and_transversal_owner`: conflicto visible y ownership común; PASS. |
| AC-SPR-012 | `test_context_replacement_requires_reason_and_preserves_findings`, `test_explicit_owner_replacement_can_continue_existing_findings`: relevo con historia y evidencia; PASS. |
| AC-SPR-013 | `test_content_uncommitted_changes_requirements_and_environment`, `test_resolved_finding_reopens_only_with_new_evidence`: invalidación por contenido/entorno y reapertura; PASS. |
| AC-SPR-014 | `test_loop_history_survives_context_replacement_and_escalates`, `test_unblocking_work_preserves_origin`: historial/escalado y continuación autorizada persistidos; PASS. El diagnóstico de convergencia sigue siendo responsabilidad del reviewer/TL. |
| AC-SPR-015 | `test_checks_selected_by_impact_and_global_before_qa`: selección local/compartida y verificación global; PASS. |
| AC-SPR-016 | `test_incomplete_unknown_or_failed_evidence_not_reused`, `test_content_uncommitted_changes_requirements_and_environment`: solo evidencia completa vigente reutilizable; PASS. |
| AC-SPR-017 | `test_handoff_defaults_do_not_forge_result_or_identity`, `test_progress_derives_names_without_dropping_pending_work`, tests de delta/relevo: metadatos sin inventar dictamen; PASS. |
| AC-SPR-018 | Tests de contexto/uso desconocido de telemetría, más `tests/modes/test_modes.py` y `tests/telemetry/test_telemetry.py`: eventos pendientes, idempotencia y pérdidas detectables conservados; PASS en suite global. |
| AC-SPR-019 | `test_product_example_replaces_layer_plan_with_demonstrable_scenarios`: ejemplo hipotético BD/API/UI rechazado por duplicación y cortes básica/filtrada aceptados con dependencia; PASS. |
| AC-SPR-020 | `test_modified_acceptance_needs_new_joint_agreement`, `test_multiple_facets_and_shared_quality_refs`, `test_layer_slices_cannot_duplicate_a_future_product_case`: cambio de aceptación invalida conformidad y conserva facetas; PASS. |
| AC-SPR-021 | `test_foundation_needs_own_result_and_enabled_capability`, ejemplo de escenarios con dependencia: foundation exige capacidad habilitada; PASS. La realidad de su valor no se decide con un campo textual. |

### Pendientes y límites al terminar la autocomprobación inicial
- **0 propuestas de ampliación o riesgos diferidos** identificados durante esta
  implementación. No se han creado increments ni alterado valores de límites.
- **Pendiente A8**: revisión independiente de historias/integración; la
  autocomprobación de esta sesión productora no se presenta como ese veredicto.
- **Pendiente W6**: validación técnica independiente A6 y funcional A2, con la
  evidencia anterior disponible para evitar repetir suites sin motivo.
- No se declara aceptación de los 21 escenarios como gate profesional,
  conformidad nativa ni ahorro cuantificado. Permanecen las decisiones humanas
  de alcance, suficiencia, cobertura e independencia efectiva del harness.
- No hay cambios al PID, PRDs cerrados ni snapshot/trabajo activo de adapters.
  No se ha hecho commit ni cleanup. La adopción de trabajo fijado a otra versión
  requiere decisión explícita; estos cambios no lo migran.

### Avance de revisión — 2026-11-27
- A8-SPR ejecutó la revisión independiente en
  `ses_de1c3a1efffexizxSJWR2byY2F`, separado del contexto productor
  `ses_ded42f6dfffeZgB2c2MdRttN1k`. Ciclo 1: S1/S3/S4 aprobadas, S2 rechazada,
  integrada pendiente. Reporte y feedback preservados en
  `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/A8-cycle-1.json`.
- `SPR-A8-001` es un defecto dentro de SPR-005/AC-SPR-008/009: una disposición
  durable admitía impacto, evidencia y motivo de no bloqueo ausentes. No es
  nueva ampliación ni riesgo aceptado; se conserva el primer rechazo del loop.
- Corrección entregada al mismo reviewer como S2/reintento 2: contenido mínimo
  obligatorio inline y resumen derivado, negativos sin mutación y positivo tras
  cleanup. Autocomprobación: 56 tests focalizados y 3.007 checks de layout pasan;
  no sustituye el veredicto A8 de cierre del hallazgo ni QA.
- Veredicto posterior del mismo A8-SPR: S2 aprobada en ciclo 2,
  `SPR-A8-001` resuelto con contraste independiente; S1/S3/S4 conservan su
  aprobación. Revisión integrada ciclo 1 aprobada, sin nuevos hallazgos.
  Registro: `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/A8-cycle-2-integrated.json`.
- Antes de QA se renueva una sola vez la suite global por el cambio de schema:
  **281 tests, OK**; focalizados **56, OK**, layout **3.007, OK**, índice
  generado actualizado, diff sin errores y freshness `fresh`, PID intacto.
  Evidencia: `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/verification-S2-retry-2.json`.
- Transición `READY -> QA` tras aprobar todas las historias y la integración.
  No hay pendientes/deuda diferidos ni propuestas de increments. Se abre W6;
  los gates A6 y A2 siguen pendientes, sin aceptación ni cierre implícitos.

### Validación funcional e interrupción de QA — 2026-11-27
- A2 completó W6.3 con `pass` en los 21 criterios; registro por criterio y
  evidencia en `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/A2-functional-1.json`.
  Ejecución `sequential_pack`, `independence=not_required`: no se presenta como
  opinión independiente ni como sustituto del gate técnico A6.
- A6 se abrió en contexto independiente fresco
  `ses_de1bad692ffekJOtjQMm9Xf0IU`, separado de productor y reviewer, pero el
  harness terminó la ejecución con `ChatGPT usage limit reached`, sin devolver
  dictamen técnico ni informe consolidado. No cuenta como rechazo de QA.
- La comprobación solicitada para las 22:10 CET reconcilia ese error y reanuda
  el mismo contexto A6 para completar solo lo pendiente. Registro durable:
  `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/A6-interruption-1.json`.
- Estado vigente: A8 e integración aprobados, A2 funcional aprobado,
  **A6 técnico y consolidación W6 pendientes**. Se mantiene `QA`, no `DONE`;
  sin aceptación final, cambios al PID, commits ni cleanup.

### Resultado final de validación W6 — 2026-11-27
- A6 retomó el mismo contexto independiente tras la interrupción y emitió
  `pass` técnico W6.1 y `pass` consolidado W6.4. Identidad
  `ses_de1bad692ffekJOtjQMm9Xf0IU`, `execution_mode=subagent`,
  `independence=achieved`; no hubo cambios de productor ni código al reanudar.
- Evidencia propia A6: 56 tests focalizados, cuatro tests de pending events,
  dos tests adicionales de persistencia/idempotencia y pérdidas, y seis probes
  dirigidos a contratos, concurrencia real entre procesos, deuda durable,
  relevo/loops y evidencia/telemetría. Todos pasan. Un selector inicialmente
  incorrecto fue error de ejecución del QA, corregido sin cambio de producto.
- Reutilizados, sin otra campaña global: 281 tests, layout 3.007 checks e índice
  generado del productor, más las pruebas independientes A8. A6 verificó la
  vigencia relevante sin tratar la huella parcial como garantía global.
- Freshness `fresh`, PID intacto, diff sin errores. Las operaciones PID de
  sección siguen sujetas a revisión semántica al cierre; no se han aplicado.
- `qa_validation_mode=local-contracts-and-documentary`,
  `e2e_validation_status=not_applicable`,
  `manual_validation_owner=not_applicable`. No se afirma E2E nativo, cognición
  real del harness, validación manual realizada ni ahorro de tokens medido.
- A6 consolidó con el informe funcional A2 real después de determinar su
  resultado técnico. Revisión visual no aplica (`visual_slice=false`).
  Sin nuevos hallazgos dentro/fuera de alcance, riesgos diferidos ni propuestas.
- La comprobación solicitada para las 22:10 CET queda ejecutada. La interrupción
  del proveedor se conserva como infraestructura, no como rechazo de QA.

## Closure record
- Fecha: `2026-11-28`; `closure_verification=PASS`, `acceptance_basis=explicit`.
- Aceptación stakeholder: «Acepto el resultado, termina el trabajo».
  Se registra después de los dictámenes A8/A6/A2, no se infiere de autorizaciones
  anteriores de implementación o continuación.
- Transición: `QA -> DONE`, tras aceptación, freshness de cierre y aplicación
  de todas las operaciones PID. Sin desviaciones, deuda, riesgos diferidos ni
  propuestas pendientes. `lasting_constraints=none` para estándares del proyecto.
- El PID mantiene `baseline: target`: este cierre no completa otros PRDs del
  breakdown, en particular no reanuda ni cierra harness adapters.
- Nuevos IDs finales: `FR-NEW-1 -> FR-068`, `FR-NEW-2 -> FR-069`,
  `FR-NEW-3 -> FR-070`, `FR-NEW-4 -> FR-071`. No hay referencias a IDs
  provisionales entre los textos `After` que necesiten otra sustitución.

| Operación | Target | ID final / sección | Estado | Verificación |
|---|---|---|---|---|
| 1 | FR-009 | FR-009 | applied | Mecánica: texto aprobado presente |
| 2 | FR-014 | FR-014 | applied | Mecánica: texto aprobado presente |
| 3 | FR-020 | FR-020 | applied | Mecánica: texto aprobado presente |
| 4 | FR-062 | FR-062 | applied | Mecánica: texto aprobado presente |
| 5 | NFR-004 | NFR-004 | applied | Mecánica: texto aprobado presente |
| 6 | NFR-007 | NFR-007 | applied | Mecánica: texto aprobado presente |
| 7 | FR-NEW-1 | FR-068 | applied | Mecánica y numeración libre confirmada |
| 8 | FR-NEW-2 | FR-069 | applied | Mecánica y numeración libre confirmada |
| 9 | FR-NEW-3 | FR-070 | applied | Mecánica y numeración libre confirmada |
| 10 | FR-NEW-4 | FR-071 | applied | Mecánica y numeración libre confirmada |
| 11 | Technical stories (temporary) | Misma sección | applied | A2 semántica: corte/aceptación conjuntos, resultado propio, límites y storage conservados |
| 12 | Roles and executions | Misma sección | applied | A2 semántica: A8 persistente y memoria común; A6, git, recuperación y cleanup preservados |
| 13 | Documents and states | Misma sección | applied | A2 semántica: excepción estándar acotada sin nuevos estados ni cambios a W8/DONE/PID |

- `pid_freshness.py status` confirma diez operaciones `applied`, cero `pending`;
  las tres operaciones de sección son `unknown` para el helper y quedan
  confirmadas semánticamente en esta tabla, no falsamente automatizadas.
- Evidencia final reutilizada: 281 tests de suite global, 56 focalizados,
  3.007 checks de layout, índice generado y diff correctos; pruebas/probes
  independientes A8/A6 conservados en los informes duraderos. No se repite una
  campaña completa por el cambio documental de cierre.
- Estrategia QA: `local-contracts-and-documentary`, E2E/manual `not_applicable`;
  no se declara conformidad nativa ni consumo de tokens conocido.
- Commit de cierre identificable en git por estos dos paths: únicamente
  `docs/product/v4/PID.md` y este PRD. Las modificaciones de implementación,
  tests, roles, skills y workflows quedan sin commit; no se autoriza otro commit
  por esta aceptación documental.
- Checklist durable: decisiones TD-SPR-1..4 y rationale en Implementation record,
  evidencia/veredictos en decision-logs, ninguna constraint de proyecto pendiente,
  ningún hallazgo abierto. Plan y rationale S2 promovidos a decision-logs antes
  de eliminar sus originales temporales.
- Cleanup W7.4 limitado a los paths tmp/exchanges de este PRD, después del commit
  documental y del check durable. Se conservan PID/PRD, decision-logs duraderos
  y telemetría; el resultado exacto se registra en `closure-result.json` dentro
  de `.productcoach/decision-logs/PRD-product-coach-v4-story-planning-review-efficiency-01/`.
