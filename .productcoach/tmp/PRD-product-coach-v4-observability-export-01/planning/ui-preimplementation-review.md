# UI/UX pre-implementation review — W4.3

## 1. Control, autoridad y resultado

- work_id: `PRD-product-coach-v4-observability-export-01`.
- Fecha: `2026-12-10`; modo `plan`; `visual_slice=true`.
- Proyecto / fuentes operativas W4:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Responsable del veredicto: UX (`A3`), `execution_mode=subagent`,
  `independence=not_required`.
- Contribución atribuible Frontend Engineer (`A6`): lente asesor de encaje,
  `execution_mode=sequential_pack`, `independence=not_required`, **en este mismo
  contexto**; no segunda instancia, contexto separado ni revisión independiente.
- Modelo solicitado por proyecto: `github-copilot/gpt-6.1-sol#medium`,
  perfil `default`, tier `balanced`. Modelo de sesión identificado por el harness:
  `openai/gpt-6.1-sol`. Modelo heredado, no selección/conformance nativa por rol.
- Destino declarado antes de escribir:
  `.productcoach/tmp/PRD-product-coach-v4-observability-export-01/planning/ui-preimplementation-review.md`.
  Artefacto operacional, no nuevo diseño canónico ni sustitución del pack W2.
  El delta de coordinación permite además registrar únicamente la telemetría
  propia de W4.3. No se consulta ni modifica progreso.
- Autoridad: PRD `READY`, completo, especialmente AC-OBX-021..036 y Measurement
  and delivery contract. W3 aprobado y W4.1 completo: no se repiten.
- `review_verdict: ui-ready-for-visual-implementation`.
- `routing_decision`: devolver a A4 para incorporar estas precisiones en el plan
  conjunto A2/A4 de W4.4/5. El veredicto cierra el encaje visual preimplementación;
  **no** autoriza W5, adopta dependencias ni sustituye W4.6.
- `blocking_ux_findings: []`; `stakeholder_questions: []`.
- `visual_evidence_status: provided`;
  `visual_evidence_kind: annotated_static_markdown_wireframe`.
  Evidencia suficiente para estructura/contratos de W4; **sin render real,
  accesibilidad comprobada, pruebas de stack o captura nativa observada**.
- `post_implementation_review_required: true`.
- Confianza: 0.90 en coherencia de definición/arquitectura; 0.85 en encaje
  documental con la familia de controles nativos. Calidad visual realizada,
  teclado, contraste y reflow: `pending_not_run`, no puntuados como aprobados.

**Decisión A3:** la arquitectura ofrece una ruta real SQL→Grafana, ocho vistas
provisionadas, filtros y relaciones evidenciadas; el PRD ya fija poblaciones,
fórmulas, cohortes y estados. Las precisiones de §§4–7 concretan su realización
sin añadir funcionalidades. No hace falta exigir screenshots o auditoría de
accesibilidad antes de W5 para aprobar este encaje. Tampoco se pueden dar por
pasados los AC visuales reales: quedan en el protocolo manual de §9.

**Estado de dependencias:** PostgreSQL 18.7 → Grafana 13.4.0 con datasource
oficial PostgreSQL 14.1.0 es la **propuesta** de A4, no una selección adoptada.
W4.2 sigue abierto; sus pins pueden cambiar. Esta revisión no autentica
artefactos/versiones ni emite votos de dependencia. Un cambio de pins sin cambio
de contrato requiere comprobar compatibilidad de las capacidades usadas; un
cambio de datasource, navegación, frames o estados exige revisar el delta de
encaje con A3/A6, no repetir W3 por defecto.

## 2. Evidencias y coherence checks

Referencias relativas al proyecto:

| Ref | Evidencia / alcance |
|---|---|
| E1 | `docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md`, lectura completa: 28 OBX, 36 AC, diccionario y límites de verificación. Manda sobre propuestas temporales. |
| E2 | `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/dashboard-wireframe.md`, §§1–7: estructura, recorridos, estados y tabla de traza; propuesta, no pantalla. |
| E3 | Mismo directorio, `ui-review-pack.md`: propuesta W2; sus «pendientes de consolidación» se contrastan con E1, no se reabren como gaps actuales. |
| E4 | `planning/architecture.md`, §§3/5/8/10/13, en este directorio: query route, métricas SQL, controles, verificación y responsabilidades; no aprobación visual previa. |
| E5 | `planning/dependency-proposal.md`: `continue-search`, adopción abierta, datasource externo/preempaquetado propuesto, no «built-in sin dependencia». |
| E6 | `planning/product-acceptance-input.md`: Q-HONEST/Q-VIS/Q-PRIV y V2-P2/P4, V3-P1..3, V4-P1..3, V5-P1; oráculos y aceptación PO pendientes de plan final. |
| E7 | `planning/standards-effective.json`: `valid=true`, sin errores; `standards/frontend.md`, STD-FE-001..005. No se repite validación ni se conserva el bloqueo histórico A7→A6. |
| E8 | `docs/product/v4/PID.md`, Observability/Harness portability: baseline aceptada; E1 expresa sus deltas pendientes, sin aplicarlos ahora. |

Se cargaron `AGENTS.md`, `SKILL.md`, `agents/ux.md`,
`agents/frontend-engineer.md` y sus loads, `core/document-model.md`,
`workflows/README.md`, W4, `skills/review-ui-ux/SKILL.md` y su playbook.
Para el delta de registro, `skills/record-telemetry/SKILL.md` y schema v1.

Comprobaciones: coherencia interna de fórmulas/filtros/estados, externa PID↔PRD,
compatibilidad report legacy/extended, metadata-only y permisos. Sin
contradicción de producto detectada. El antiguo `not_filtering` del PID/report
no se traslada al dashboard: E1 lo excluye expresamente. No se declaran nuevos
requisitos, cambios de PRD/PID ni necesidad de otra pregunta al stakeholder.

**Contraste documental nativo, lectura HTTP sin ejecución:** documentación
oficial de [URL variables](https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/create-dashboard-url-variables/),
[data links](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/configure-data-links/),
[PostgreSQL queries](https://grafana.com/docs/grafana/latest/datasources/postgres/query-editor/),
[PostgreSQL variables](https://grafana.com/docs/grafana/latest/datasources/postgres/template-variables/)
y [standard options](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/configure-standard-options/).
Apoyan tablas/series SQL, etiquetas/IDs, variables encadenadas, parámetros de
tiempo, enlaces y null display. Son páginas `latest`, **no prueba del build/pin
instalado**. No se necesita depender de tabs nuevas, variables multipropiedad o
Node graph para cumplir el recorrido.

## 3. ui_brief y rúbrica completa — salida A3

- **screen_or_flow:** resumen global → perspectiva suministrada → filtros →
  trabajo/paso/traza → regreso con alcance conservado.
- **actor / user_goal:** stakeholder que evalúa manualmente proceso, resultados
  y consumo entre proyectos/versiones, sin construir queries ni deducir ahorro
  a partir de faltantes.
- **observed_problem:** riesgo de que muchos paneles, defaults nativos o filtros
  aparentemente globales oculten poblaciones distintas; no defecto de UI observado.
- **expected_impact:** recorrido resumido y cifras explicables hasta evidencia
  metadata-only, sin atribución ficticia o causalidad automática.
- **viewport_or_device:** 1440×900, 1024×768, reflow de 390 px y zoom 200%;
  no app móvil ni matriz SO.
- **affected_states:** default/loading/refresh previo/empty/error/disabled,
  native/estimated/partial/unavailable/unattributed, old/legacy, degraded,
  denied/declined y backlog/storage.
- **available_evidence:** E1–E8; estructura estática y diseño técnico, no UI real.
- `issue_classification: mixed` — jerarquía, interacción, estados, copy,
  responsive, accesibilidad y encaje de implementación.

| Rúbrica | Resultado de pre-review / obligación posterior |
|---|---|
| clarity | Unidades, bases y cobertura al lado del valor; no «coste» monetario o total universal incompleto. §§5–7. |
| visual_hierarchy | Resumen equilibrado proceso/calidad + consumo; seis perspectivas enlazadas, no muro único con todas las métricas. §4. |
| discoverability | Enlaces nombrados a perspectivas, trabajo, paso y traza; tablas y definiciones suministradas, Explore no obligatorio. §§4/6. |
| feedback | Fecha/alcance del resultado devuelto, indicador nativo de consulta, error separado de ausencia. §§6/7. |
| consistency | Variables compartidas, IDs calificados por proyecto/contrato, unidades y definiciones comunes SQL/report. §§5/6. |
| states | Matriz completa y estados ortogonales; no-data, missing y cero no se sustituyen. §7. |
| basic_accessibility | Ruta documental viable con controles/tablas nativos; no aprobación AA. Verificar labels, teclado, foco, contraste y targets sobre tema real. §9. |
| responsive_behavior | Resumen acotado, paneles apilables y tablas con scroll local; filtros/unidades no ocultables. Reflow real pendiente, no asumido por «nativo». §9. |
| copy_microcopy | «Conocido · parcial», «no aplicable», «último estado conocido» y razones seguras; sin semáforo de eficiencia o SLA. §§5/7. |

## 4. Matriz de vistas/paneles suministrados — mismo diseño, no ampliación

Se mantiene la opción dominante de E2 y E4: resumen + perspectivas enlazadas +
detalle tabular. Un muro único dificulta orientación; dashboards por proyecto
rompen la entrada global. No se propone SPA, plugin, CSS/script, renderer ni
servicio nuevo para resolver presentación.

Cada perspectiva presenta primero sus grupos principales y después tablas/
filas nativas de detalle/definición. No repetir todas las métricas en el resumen
ni expandir todas las filas por defecto. Tablas obligatorias; las visualizaciones
complementarias se usan donde sean legibles, no como única vía de acceso.

| UID propuesto / vista | Paneles o grupos de presentación | Fuente/criterio de aceptación |
|---|---|---|
| `pc-overview` / Resumen | Alcance/tiempos/cobertura; bloque actividad/resultados junto a consumo conocido por base compatible; tendencias de resultados y consumo separadas; tabla proyecto/work con enlaces. Navegación visible a las seis perspectivas. | Todos los proyectos por defecto, no proyecto de invocación. Proceso/calidad permanece junto a tokens. AC-021/024/025/030/031/036. |
| `pc-process` / Proceso y resultados | Ejecuciones/iteraciones; handoffs/aceptación/rechazos/repetición/escapes; cierres/correcciones/defectos posteriores/tokens por cambio/rework; tabla de salud W8/modos/ejecución/independencia/modelo. | Cubre todas esas filas del diccionario, no solo el resumen de tokens. Bases de aceptación y clases separadas; sin `not_filtering`. AC-024/029/030/036. |
| `pc-tokens` / Tokens | Serie y tabla I/O/T por bases compatibles; cache/reasoning como componentes según fuente; atribución/coarse, auxiliares y reconciliación padre/hijos; tabla de shares y cobertura. | Sin suma de componentes inclusivos, padres con hijos o native+estimate del mismo request. AC-024..026/030. |
| `pc-contexts` / Contextos y handoffs | Tamaño de entrada al paso; snapshots de request separados; transferencias/handoff counts por emisor/receptor; lifecycle por contexto/epoch con tabla y timeline opcional. | Bytes/KiB y token-size separados de consumo; método/scope; no suma de snapshots como contexto único. AC-027/028. |
| `pc-time` / Tiempo y llamadas | Duraciones válidas/abiertos/invalid; límites observados y waits; wall/union/request-seconds separados; llamadas y retries/auxiliares por `count_basis`. | n/missing, cobertura de wait; no calls deducidas de spans/handoffs. AC-024/029. |
| `pc-history` / Historia y versiones | Comparación de proceso/resultados, tokens, contextos y tiempos mediante series/tablas por runtime; muestras/cobertura; cohorte y procedencia de correcciones a la vista. | Mismas métricas/unidades/poblaciones compatibles. Unknown/mixed/legacy preservados, sin ranking ni causalidad. AC-022/023/030/036. |
| `pc-coverage` / Cobertura y estado | Matriz por fuente/harness/API/provider/versión y medida; razones/reportedness/attribution; tabla de últimos backlog/storage/capture status, scope y fecha. | N solo observado; status independiente del rango analítico; fallo no es éxito, desconocido no es cero. AC-025/031/032. |
| `pc-work-detail` / Trabajo/paso/traza | Identidad proyecto+work, pasos/requests/handoffs; tablas lógica y física con evidence IDs; contexto/lifecycle; procedencia y definiciones. | Actor ≠ recorder; sin edges por coexistencia, sin contenido. AC-023/027..029/033/034. |

Los UIDs son los propuestos por A4, no archivos creados. La composición completa
de primera apertura no se acepta con paneles placeholder ni se descarga a una
historia final de integración. A6 compone el recorrido conforme aterrizan V2/V3/V4;
A2/A4 fijan stories y ownership exacto, sin duplicar la aceptación global.

## 5. Contrato visible de cifras y tiempo — precisiones a incorporar por A4

No se cambia el diccionario. Cada medida ofrece, en tabla visible propia o
adyacente: valor/null, unidad, población, numerador/denominador si aplica,
n medido/missing, fuente y base contable, reportedness, cobertura, atribución,
razón, filtros aplicados/no aplicables y fecha de consulta. Definición accesible
sin hover ni edición de panel; no una colección de stats sin sus bases.

1. **Agregación:** SQL calcula sobre registros deduplicados y población completa
   antes de limitar detalle. Tasas = suma de n / suma de N compatibles, nunca
   media plana de porcentajes. No promediar medias/percentiles de grupos.
   N=0 → null/no aplicable; N desconocido → sin porcentaje. Cada distribución
   muestra n y missing. p50 legacy = mediana; percentiles nuevos nearest-rank,
   con método visible.
2. **Proceso/calidad:** starts abiertos cuentan en ejecuciones/iteraciones,
   pero no en duraciones completadas. Aceptación primer intento = accepted
   attempt1 / sent attempt1; rechazo = rejected received / received; repetición
   sobre sent attempt>1 con missing flags aparte. Escapes/originating runs puede
   superar 1 y conserva último origen evidenciado/reclasificado. Aceptación de
   entrega no es aceptación de handoff ni acuse de ingestión.
3. **Tokens:** solo observaciones no solapadas y contabilidad compatible;
   native/estimated/unavailable, complete/partial/unknown, reported/defaulted y
   attribution son ejes independientes. Un cero defaulted/normalizado del
   harness no se titula «0 consumo medido». Mostrar su qualification; falta de
   operandos/semántica no se completa con cero para derivar T. No sumar parents
   como hojas ni completar cobertura mediante diferencias.
4. **Coarse:** uso PC-only conocido a nivel work/sesión conserva ese alcance.
   Filtro actor/step muestra solo atribución evidenciada y explica cantidad/
   volumen conocido excluido, o volumen desconocido si no es calculable.
   Ese aviso usa el mismo scope superior salvo la dimensión no atribuible, no
   devuelve cero tras aplicar el propio filtro que excluye coarse. No se reparte.
   Uso work-level no solapado puede contribuir a su cohorte si el contrato lo
   permite; no por ello integra rework preciso por iteración o rol.
5. **Tamaños/lifecycle:** consumo, entrada al paso, snapshot por request y payload
   transferido no comparten un «total». Bytes y KiB=1024 B; estimación token-size
   con método/scope/modelo/tokenizer disponible. `pc_pack_subset` no es contexto
   completo. Reuse share conserva el denominador de estados conocidos del PRD;
   unknown aparte, fork y compaction en ejes propios.
6. **Tiempo/llamadas:** límites y reloj/base temporal visibles. Pares abiertos,
   faltantes o negativos quedan fuera de completados. Wall, unión ocupada y
   suma de request-seconds son medidas diferentes. Restar wait solo con cobertura
   completa del intervalo del actor; no etiquetar remanente como CPU medida.
   Retries ≠ iteraciones; coarse requestCount no genera N filas ficticias.
7. **Cohortes/versiones:** actividad por ocurrencia, fallback observed-time
   identificado por separado. Resultados por cierre y runtime/basis conocidos
   al cierre; incluir correcciones posteriores conocidas hasta query-as-of,
   incluso fuera del rango. Separar own/correction/class/source/runtime; no
   contar correcciones dos veces ni sumar componentes como defectos únicos.
   Tokens por cambio y aceptación histórica pueden cambiar tras ingesta tardía.
   Versión de corrección/uso no se convierte en versión del cierre ni HEAD del
   consumer/exporter. Bases explicit/delegated/unknown y contratos actor v1/v2/
   unknown quedan intactos.
8. **Equivalencia:** extended y SQL usan definiciones compartidas, pero oráculos
   independientes. Paridad legacy solo mismos registros/fórmulas, con subtotal
   report-compatible rotulado; no comparar native global con legacy parcial.

## 6. Navegación/filtros/trazas — salida asesora A6 atribuible

**Resultado A6:** encaje documental viable, sin impedimento técnico identificado
que exija rebajar el PRD. Propongo estas precisiones de implementación para A4;
no afirmo haber probado controles en Grafana 13.4.0/SQL datasource 14.1.0.
No invado contratos compartidos ni apruebo UX en nombre de A3.

- Provisionar variables con **mismos nombres** en las ocho vistas, etiquetas
  legibles e IDs seguros como valores: project, work, workflow, step,
  actor+role_identity_contract, harness, model, profile, runtime version/commit.
  All explícito; unknown/legacy distinto de All. Inicial guardado realmente
  All, sin selección oculta del primer proyecto. Nombres duplicados necesitan
  etiquetas únicas con ID; work se identifica por par project/work.
- Variables encadenadas no deben borrar silenciosamente un filtro incompatible
  al cambiar proyecto. Exponer alcance efectivo/selección inválida o vacío y
  permitir limpiarla. No esconder unknown fuera del selector por no tener nombre.
  Selección multivalor se transmite como parámetros repetidos, no CSV ambiguo.
  IDs en SQL con `sqlstring` y validación; nunca identificadores/raw SQL por URL.
- Usar enlaces nativos de dashboard con variables y rango; data links a filas
  con project/work/step URL-encoded y texto «Abrir trabajo y traza». No depender
  del menú de un punto de serie para la única ruta a detalle.
- **Separar filtros heredados de foco del detalle:** el enlace agrega variables
  de destino de detalle (proyecto/work/paso evidenciados) sin sobrescribir los
  filtros de análisis. El encabezado muestra ambos alcances; enlaces explícitos
  al resumen/perspectivas conservan los filtros heredados y from/to/timezone.
  No usar un retorno ingenuo con los filtros ya sobrescritos, ni inventar un
  historial de navegación de aplicación. Es un contrato de enlaces/variables,
  no una nueva feature. Si el usuario edita filtros en detalle, el regreso
  conserva la selección actual y el nuevo alcance queda visible.
- 30 días iniciales, UTC explícito según A4, endpoints efectivos visibles.
  «Todo el historial ingerido» usa inicio mínimo conocido sobre las bases
  temporales relevantes (incluidas ocurrencia/cierre/fallback), **no fecha de
  ingestión como sustituto**, y mantiene variables. Con store vacío muestra razón
  y alternativa de rango absoluto. Reset declara «Todos · últimos 30 días» y
  restaura esos valores; no hereda filtros accidentalmente.
- Cada panel declara aplicabilidad. Una cohorte sin actor/modelo evidenciado
  devuelve estado **no aplicable para esta selección**, no una cifra sin filtrar.
  Los paneles de status declaran separadamente alcance conocido y dimensiones
  aplicables: no silencian filtros incompatibles como si fueran globales.
- **Tablas de traza obligatorias:** tiempo/base, capa logical/physical, tipo de
  relación, IDs origen/destino, evidence record ID, project/work/step/request/
  native context y epoch cuando conocidos, actor+contrato, recorder/source,
  tamaño/unidad, attribution y estado/razón. IDs completos accesibles.
  Cada edge requiere evidencia de handoff/binding/parent/fork/replacement;
  lo desconocido es fila/estado, no arista por coincidencia temporal.
- Role/pack switch no demuestra creación, resume ni recreación física. Timeline
  nativo solo con transiciones observadas y gaps explícitos, no continuidad
  inventada. **Node graph no es obligatorio**: preferir omitirlo en el plan
  mínimo; si A4 lo mantiene opcional, nunca sustituye tablas ni crea dependencia
  extra. No se exige demostrar sus frames para cerrar esta pre-review.
- Tabla/serie SQL es la ruta real de lectura. Formato de serie requiere tiempo
  ordenado y unidades claras; IDs de request/context/work quedan en detalle,
  no labels métricos. Limitar filas solo con aviso visible de resultados
  parciales y total seleccionado; paginar una tabla ya truncada no recupera
  registros omitidos. Evitar reducciones Grafana que cambien las fórmulas SQL.

## 7. Estados y defaults: realización sin promesas de controles inexistentes

| Caso | Realización requerida en paneles/tablas nativos |
|---|---|
| Loading | Indicador nativo; alcance seleccionado visible, sin ceros transitorios. Texto de ayuda explica que el resultado solo aplica a su scope/fecha devueltos. |
| Refresh con valores anteriores | Cada frame/tablero de cifras incluye su propio `query_as_of` y filtros efectivos devueltos en la misma respuesta. Durante loading, cifras anteriores conservan esas etiquetas; no relabelarlas solo con las variables nuevas del título. |
| Store vacío vs filtro vacío | Consulta de población/estado distingue «Aún no hay metadatos ingeridos» de «Sin registros para filtros/rango». Si esa consulta falla, es error, no instalación vacía. |
| Missing / N=0 / unknown / cero | Null con texto «No disponible» o «No aplicable» y razón diferenciada en tabla. Cero solo con observación/población y source contract que lo sostengan. No `fill(0)`, conversión null→0, “last non-null” que esconda gaps ni interpolación de series faltantes. |
| Native+partial+unattributed | Columnas/badges ortogonales simultáneos con razones; no un pie de categorías excluyentes. Estimated separado y método visible; defaulted zero cualificado, no ahorro. |
| Query error | Error nativo distinto de empty, fuente/panel identificados y reintento de consulta nativo. Solo códigos/contexto seguro; fixtures verifican que errors no muestran contenido/credenciales. No prometer que «nativo» sanea texto arbitrario. |
| Old/stale/late | Tiempos de source, observed fallback, ingestión y query diferenciados; sin umbral de SLA o fallo inferido por inactividad. Tardíos pueden revisar historia. |
| Degraded / denied / declined | Razón y última fecha/scope conocidos; cobertura limitada, trabajo continúa. Sin botones para saltar trust/permisos o forzar setup. |
| Disabled / no aplicable | Razón textual y alternativa disponible; selección de trabajo ambigua nunca elige primer proyecto silenciosamente. |
| Legacy | Contrato/versión/origen desconocidos preservados y seleccionables; no modernizar identidades por fecha o código. |
| Backlog/storage | Último count/bytes/oldest age y almacenamiento conocido con fecha/scope; faltantes unknown, disco fallido no ack exitoso. No suma global live de colas no observadas. |
| Grafana/stack inaccesible | Status/fallback local de Product Coach; Grafana no puede representar su propia pantalla durante la caída. No nueva UI host. |

El default Grafana “No value” es un guion, no una explicación: configurar
null display más la columna estado/razón. Una tabla de soporte puede devolver
fila de estado aunque no haya valores medidos; esa fila no se cuenta como
observación. Auto-refresh off. Manual refresh solo SELECT de datos almacenados:
sin sync host, heartbeat, llamada a modelo, API action, mutación o purga.
Si stat no permite presentar bases/estado sin ambigüedad, usar tabla como
presentación principal en vez de añadir componente.

## 8. Findings finitos y criterios resueltos para planificación

No son bugs observados ni una reapertura de W2/W3. Se separan síntoma/riesgo,
causa probable y cambio concreto para evitar escapes durante implementación.

| ID | symptom / probable_cause | recommended_change / owner | Estado / confianza |
|---|---|---|---|
| UI-PRE-01 | Riesgo de muro de métricas; interpretar lista de requisitos como todos los paneles abiertos en overview. | Mantener ocho vistas de E4, resumen de §4 y detalles progresivos; A6 compone, A4 fija boundaries. | Resuelto para plan por matriz §4; 0.93. |
| UI-PRE-02 | «Preservar variables» puede perder filtros previos al sobrescribir work/step en drilldown. | Separar foco de detalle y filtros heredados, links nombrados y reset explícito, §6; A6, contrato A4. | Resuelto para plan; verificar URLs y regreso real después; 0.88. |
| UI-PRE-03 | Null, defaulted zero o dato anterior pueden parecer ahorro/resultado nuevo por defaults de fill/reducer/título. | Bases del frame y estado visibles, sin fill(0)/relabeling, §§5/7; A5 SQL, A6 paneles, A4 contrato. | Resuelto para plan; oráculos/estado real pendientes; 0.94. |
| UI-PRE-04 | Status global o cohorte puede parecer filtrado aunque no admita la dimensión. | Devolver aplicabilidad/scope, status-as-of independiente y aviso coarse de scope superior, §§5/6; A4+A2 definen, A5/A6 realizan. | Resuelto para plan; 0.94. |
| UI-PRE-05 | Tablas nativas/links no prueban foco, contraste o reflow. | Mantener AC-034/035 y asignación manual explícita §9, no exigir render W4 ni conceder waiver; A6 evidencia, A3 revisión. | Obligación W5/W6 conservada, no bloqueo de W4.3; 0.95. |

`blocking_findings_count=0` en esta pre-review. Los criterios estructurales
AC-021..033/036 quedan mapeados a vistas/contratos/casos; AC-034/035 tienen
camino de implementación y verificación, **no resultado PASS actual**.
A4 incorpora estas precisiones, no solo un enlace nominal, en los contratos y
verificación de las stories pertinentes; A2 conserva aceptación PO y acuerdo
del contenido definitivo. Si A4 descubre imposibilidad o propone rebajar un AC,
mantener la faceta bloqueada y devolver evidencia a A3/A2/A1 antes de implementar;
no ocultarlo como deuda aceptada. No hay `rejection_feedback` porque no se
rechaza el handoff ni la implementabilidad del PRD.

## 9. Aceptación visual posterior sin browser/E2E automático

- `qa_validation_mode: planned_manual_visual_plus_non_e2e_contract_checks`.
- `e2e_validation_status: not_authorized_not_run`.
- `manual_validation_owner: A3` — responsable de revisión/decisión visual.
- `manual_evidence_capture_owner: A6` — responsable de obtener evidencia real de
  la stack autorizada y entregarla; no sustituye aprobación A3.
- A7 realiza validación funcional independiente en contexto no productor y
  comprueba evidencia/oráculos aplicables; no hereda aprobación por ser reviewer
  del mismo archivo. A8 independiente conserva su propio gate de código.
- Stakeholder: evaluación/aceptación de producto a través de A1, **no tester
  manual asignado sin acuerdo**. Si A3/A6 no disponen de acceso interactivo,
  A1 asigna operador autorizado; hasta tener evidencia, AC correspondientes
  siguen pendientes. No reemplazarla por wireframe, JSON, API success o test SQL.

Evidencia futura metadata-only, en sandbox autorizado del proyecto; registrar
fixture/revisión, versiones reales Grafana/datasource, tema, viewport/zoom,
query-as-of/range/scope, operador y expected/observed por caso. Capturas sin
credenciales ni contenido; grabación opcional, no requisito nuevo.

| Check manual propuesto | Evidencia y expected futuros | AC-OBX |
|---|---|---|
| VIS-01 Primera apertura/recorrido | Capturas reales overview + seis perspectivas + detalle, dos proyectos homónimos/work repetido y dos versiones; sin authoring/Explore. Pasar por filtros→traza→regreso/reset conservando alcance; multivalor y unknown. API/JSON apoyan provisión y URL, no prueban interacción. | 009/010/021/022/023 |
| VIS-02 Números/procedencia | Tabla de valores visibles contra oráculos PO: handoff 2/3; escapes 3/2; N=0 no aplicable; shares desde n/N correspondientes, no promedio plano. Inclusive I1000/O200→T1200, no1880; OpenCode disjoint I1700/O280→T1980 cualificado. Leaves1500+coarse300 no solapado→global1800; actor1500 con300 excluidos; parent1500 no se añade. | 004/024/025/026/036 |
| VIS-03 Contexto/traza/tiempo | Evidencia de tablas lógica/física con IDs/edges esperados y unknown; role switch no recreación. `á🙂`=6 B, estimate opcional=1 token-size, nunca consumo. A/B diez segundos superpuestos: union15/request-seconds20, no wall20; wait parcial no activo medido; calls por dispatch/count_basis. | 014/015/027/028/029/033 |
| VIS-04 Historia/cohorte | Rango >30 días accesible; cierre dentro, own1000 previo + correction200 posterior conocida→1200/1; aceptación tras corrección0/1, antes1/1 si sin rechazo W7, siempre as-of. Serie de ocurrencia no mueve los200 al rango de cierre. Bases/clases/versiones diferentes y legacy intactos. | 016/017/022/030/036 |
| VIS-05 Estados/privacidad | Capturas/checklist de cada fila §7, incluyendo loading y cambio de filtros con datos previos, error real controlado, denied/declined y storage failure. Query/observed/ingested/status fechas distinguibles. Marcadores sintéticos ausentes en datos/detalles/error. Refresh no sync; outage vía status local. | 019/025/031/032/033 |
| VIS-06 Teclado/alternativas | Recorrido manual tiempo→filtros→navegación→tabla/enlace→detalle→volver; labels, foco visible, Escape, sin traps/hover/color/drag exclusivo. Dato exacto, definiciones y traza tabular accesibles. Anotar observado, no inferir por captura estática. | 008/034 |
| VIS-07 Tema/reflow | Capturas 1440×900/1024×768/390 px y zoom200%; filtros/estado/unidades/detalle accesibles, paneles apilan y tablas scroll local. Medición/registro de contraste AA (4.5:1 texto normal, 3:1 grande/componentes relevantes) y targets24×24 CSS px o spacing equivalente en tema final. | 008/034/035 |

Estos IDs organizan checks de criterios existentes, no crean nuevas features.
Las comparaciones de números/frames/URLs pueden probarse mediante unittest,
SQL y API Grafana en futura ejecución de stack autorizada, **sin automatizar
browser**. No prueban teclado, layout, contraste o uso real. A3 emitirá el
post-review solo después de recibir/inspeccionar evidencia implementada y
registrará fixes o `ui-validated-for-qa`; A7 cerrará su validación por separado.

**Necesidades futuras, no acciones ejecutadas:** acceso manual a navegador
existente por operador autorizado, stack de prueba y fixtures, capturas y
mediciones manuales del tema/controles. Playwright/equivalente, renderer o
captura automatizada/E2E solo si A1 obtiene aprobación futura específica; no es
prerrequisito de esta vía manual ni se solicita/ejecuta aquí. Un impedimento de
herramientas deja evidencia pendiente, nunca PASS por documentación.

## 10. Handoff, límites de ejecución y registro propio

Se aceptan E1–E7 como inputs suficientes para W4.3. A1/A4 reciben este veredicto,
matriz/precisiones y protocolo manual. Gates ajenos aún abiertos: cierre W4.2,
plan/stories conjunto y acuerdos exactos A2/A4, freshness/go-ahead W4.6.
Nada de ello es un nuevo bloqueo de definición de producto.

Para W5/W6 posteriores se conserva la tupla comunicada de proyecto/work y root:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
W4 usa fuentes live; no check/pin/bootstrap/refresh ni lectura operacional del
snapshot en esta contribución.

Solo se escribe este review y la telemetría propia permitida por el delta.
No se modifican pack W2, PRD/PID, historias, código/config, home/global o
snapshot. Sin agentes nuevos, commits, Docker, instalación, navegador/E2E,
pruebas ejecutadas o afirmaciones de soporte nativo.

Telemetría propia vía `tools/telemetry.py record --root <proyecto real>
--work-id PRD-product-coach-v4-observability-export-01`: trace del handoff
W3→W4 = work ID; spans de esta finalización
`w4-3-a3-ui-finalization-20261210-01` y
`w4-3-a6-fit-finalization-20261210-01` (pack asesor, mismo contexto).
El registro se habilitó después de la lectura/análisis inicial: los timestamps
se generan al registrar, **sin reconstruir un inicio anterior**; los intervalos
solo representan la finalización registrada, no toda la duración de la revisión.
No se fabrica parent de A3 ni contexto nativo no suministrado. A6 depende del
span A3 para esta contribución, no de causalidad inferida entre sesiones.
`token_usage_source=unavailable`, sin contadores. Los step_end corresponden solo
a la finalización de estos roles, no a decisiones/dependencias de otros actores.
Progreso y consolidación/handoff general permanecen en coordinación.
