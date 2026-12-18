# UI review pack — UX (A3) — propuesta W2

## Control del handoff

- work_id: `PRD-product-coach-v4-observability-export-01`
- project_root / ProductCoach_source_root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`
- actor: UX (`A3`); receptor: Product Owner (`A2`).
- workflow: Definition & Refinement (`W2`), UI/UX diagnosis (`W2.1`) y
  Refinement review (`W2.4`), lentes `propose` y `audit`.
- execution_mode: `subagent`; independence: `not_required`.
- phase_lock: `definition`; solo los dos artefactos solicitados, sin editar PRD/PID.
- ui_review_pack_ref:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/ui-review-pack.md`
- visual_evidence_ref:
  `.productcoach/exchanges/PRD-product-coach-v4-observability-export-01/dashboard-wireframe.md`
- visual_evidence_status: `provided`.
- visual_evidence_kind: `annotated_static_markdown_wireframe`.
- evidence_scope: propuesta de experiencia nueva, no dashboard implementado.
- review_verdict: `ui-ready-for-solutioning`.
- routing_decision: consolidación por A2 en `W2.5`; después, revisión de readiness
  de definición cuando A2/A4 cierren sus contratos. **Sin voto W3 en este pack.**
- post_implementation_review_required: `true`.
- qa_validation_mode: `definition_artifact_review_only`.
- e2e_validation_status: `not_authorized_not_run`.
- manual_validation_owner: `por asignar por A1/A7 para W6; A3 revisa UX realizada`.

## ui_brief

| Campo | Definición |
|---|---|
| screen_or_flow | Dashboard Grafana suministrado: global → perspectiva → filtros → detalle work/paso/handoff → volver/comparar |
| actor | Stakeholder que evalúa manualmente eficiencia de Product Coach entre proyectos locales |
| user_goal | Entender proceso/resultados, consumo, contextos/handoffs, tiempo/llamadas y tendencias sin crear paneles o queries y sin confundir faltantes con ahorro |
| observed_problem | La definición actual enumera perspectivas pero carece de evidencia de layout, navegación, unidades/denominadores y estados; no se ha observado una UI implementada |
| expected_impact | Una propuesta verificable para definición; menores riesgos de atribución ficticia, lectura causal, doble conteo y falsa sensación de actualización global |
| viewport_or_device | Grafana web desktop 1440×900 y compacto 1024×768; reflow a 390 px y zoom 200% como criterios, no matriz por SO |
| affected_states | Default, loading, empty, query error, disabled, native/estimated/partial/unavailable/unattributed, no-data/zero, old/stale, degraded/backlog/storage, denied/declined y legacy |
| available_evidence | PRD DRAFT actual, PID actual y en pid_ref, contrato report existente y wireframe estático anotado adjunto; sin pantalla real |

issue_classification: `mixed` (`usability`, `visual-hierarchy`, `interaction`,
`states`, `responsive`, `accessibility`, `copy`). `implementation-visual` no
evaluado porque no hay implementación revisada.

### Evidencia leída y coherence checks

- `AGENTS.md`, `SKILL.md`, `agents/ux.md` y sus loads
  `core/principles.md`, `core/invariants.md`; `core/document-model.md`.
- `skills/review-ui-ux/SKILL.md` y `references/ui-review-playbook.md`;
  `skills/refine-prd/SKILL.md`, `workflows/README.md`,
  `workflows/W2-definition-refinement.md`.
- PRD canónico actual
  `docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md`:
  `DRAFT`, sin autorización de implementación, `OBX-009/010/014/020..027`,
  `AC-OBX-008..019`, gap visual `Q-OBX-015`.
- `docs/product/v4/PID.md`, Observability y `FR-024/025/026/029/040/045/062/067/072`,
  `NFR-007`; lectura del PID en
  `55805dff03b81bf09fdaf7edb333ac31b4123c78` mediante `git show`.
  No edición del PID READY ni declaración de freshness mecánica.
- `docs/product/v4/PRDs/PRD-product-coach-v4-observability-01.md`,
  `OBS-007`, métricas y decisiones `D-8..D-13`;
  lectura de `tools/telemetry.py:605..653,807..871` para denominadores y
  límites de compatibilidad; `skills/record-telemetry/SKILL.md`.
- `.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md`, para el permiso de
  escritura de artefactos de definición. No check, pin ni uso de frozen runtime:
  la tarea es W2, no W5/W6.

**Coherencia interna:** el mock concreta las perspectivas aceptadas, sin sumar
consumo y tamaños, ni convertir entrega orgánica en SLA. Los 30 días son rango
visual propuesto; todo el historial sigue consultable sin purga.

**Coherencia externa:** las definiciones equivalentes conservan `report` y la
identidad legacy; los nuevos contratos requieren A2/A4, no se dan por implementados.
Hay una tensión de redacción delimitada en F-03, resuelta mediante propuesta a
A2 antes de W3, sin modificar silenciosamente el PRD ni historia DONE.

**Compatibilidad/seguridad:** solo metadata y tamaños; ningún requisito de
capturar contenido para un gráfico, crear un host service o cambiar permisos.
Backend/dependencias corresponden a A4 y sus gates. Este pack no elige ni adopta
dependencias. El fallback sin Grafana se describe fuera de la UI que no existe
durante la caída, sin prometer visibilidad de colas de proyectos no observados.

**Elegibilidad:** PRD DRAFT aún no implementado, apto para auditoría W2. Evidencia
suficiente para proponer sin más preguntas de producto: decisiones SD-OBX-007..020
y brief proporcionado fijan objetivos y límites. No alcanza para validar la UI real.

## Heuristic findings — rúbrica completa

Cada valoración se refiere al documento/propuesta, no a una pantalla ejecutada.
Confianza de definición global: alta (0.9); confianza sobre ejecución visual,
accesibilidad y capacidades concretas de Grafana: no evaluada.

| Dimensión | Diagnóstico inicial → respuesta propuesta | Evidencia y límite |
|---|---|---|
| clarity | Perspectivas sin semántica visible → consumo nativo, estimados, tamaños, cobertura y nivel de atribución separados | Wireframe §§2–3; diccionario A2/A4 debe confirmar cálculos |
| visual_hierarchy | Riesgo de muro de métricas → alcance/estado primero, resumen equilibrado proceso+consumo, tendencias y detalle | Wireframe §§1–2; proporciones finales sin inspección visual real |
| discoverability | Drilldown no definido → navegación explícita de seis perspectivas, enlaces proyecto/work/paso/traza y vuelta con filtros | Wireframe §§2,4,7; confirmar mapeo nativo en W4 |
| feedback | Riesgo de interpretar silencio como fallo/cero → fecha consulta/evento/ingesta, alcance, feedback de filtro y estado conocido | Wireframe §§2,5; no freshness SLA ni polling obligatorio |
| consistency | Riesgo de etiquetas token/contexto/roles mezcladas → unidades fijas, Name (code), identidad por contrato y controles nativos | Wireframe §§2–5; no se presupone que todo provider tenga mismas categorías |
| states | Criterios originales insuficientes → matriz de estados ortogonales y copy accionable sin bloqueos de trabajo | Wireframe §5; no es prueba de estados reales |
| basic_accessibility | Riesgo de color/hover/grafo como única vía → texto+leyenda+tabla, foco/teclado, labels, contrastes/targets verificables | Wireframe §6; cumplimiento WCAG y controles nativos pendientes de verificar |
| responsive_behavior | Dashboard/tablas densos → paneles apilados, filtros envueltos, scroll local de tabla e IDs accesibles | Wireframe §6; referencias de viewport, no tests por SO |
| copy_microcopy | «Coste», «sin datos», «actualizado» ambiguos → tokens reportados, datos conocidos/parciales, timestamps y razones separadas | Wireframe §§2,3,5; sin euros, recomendaciones ni causalidad |

## Findings y cambios propuestos

| ID / severidad | symptom | probable_cause | recommended_change | confidence / propietario |
|---|---|---|---|---|
| F-01 / bloquea definición si no se consolida | `ui_review_pack_ref` pendiente y `visual_evidence_status=missing` en el PRD | Feature nueva, todavía sin propuesta revisable | Adjuntar este pack y mock; incorporar criterios UX-01..16 y distinguir propuesta de UI real; resolver Q-OBX-015 | 0.95 / A2; evidencia de propuesta ya disponible |
| F-02 / bloquea readiness si sigue sin contrato | Métricas carecen todavía de diccionario final de fuentes/denominadores, intervalos y atribución | La UX y captura dependen de capacidades distintas por harness/provider | A2/A4 consolidan Q-OBX-014/013/012; adoptar o ajustar explícitamente §3 del mock. Definir cohortes, fuentes comparables y exclusión coarse bajo filtros sin inventar precisión | 0.95 / A2+A4; este pack aporta restricciones, no cierra contrato técnico |
| F-03 / bloquea coherencia si no se aclara | OBX-009 exige todo OBS-007, incluido antiguo `not_filtering`, pero SD-OBX-008 excluye evaluación automática | Referencia de compatibilidad previa arrastra un indicador diagnóstico | En dashboard, mostrar conteos/tasas de rechazo y escapes sin veredicto `not_filtering`, recomendaciones o semáforo. A2 explicita en OBX-009/010 que cobertura descriptiva no obliga a trasladar evaluación heredada; report legacy permanece compatible | 0.9 / A2+A4; no se aplica cambio ni se reescribe PRD DONE |
| F-04 / riesgo alto de implementación, cubierto en propuesta | Native/partial/unattributed podrían parecer categorías excluyentes | Mezclar fuente, completitud y atribución en un único badge/gráfico | Dimensiones ortogonales, native+partial+unattributed permitido; n/N observado y subtotal conocido. Criterios UX-03..06 | 0.95 / A4 en plan, A3 revisión |
| F-05 / riesgo alto de implementación, cubierto en propuesta | Un cambio lógico A2→A3 podría dibujarse como recreación física o comunicación no registrada | Roles/IDs de pack confundidos con sesiones y handoffs nativos | Traza lógica y física separadas; aristas solo con evidencia; tabla equivalente, sin topología presumida | 0.95 / A4 en contrato, A3 revisión |
| F-06 / riesgo medio, cubierto en propuesta | Rango corto/datos antiguos podrían interpretarse como purga, atraso fallido o cero backlog global | Ausencia de etiquetas temporales y límites de observabilidad | 30 días solo como default propuesto; historial accesible, timestamps y estado último conocido sin SLA; unknown backlog donde falta observación | 0.95 / A2+A4 |

**Blocking questions al stakeholder:** ninguna nueva desde UX. F-01..03 son
trabajo de consolidación y contrato de A2/A4. Si A4 encuentra imposibilidad
material de cumplir la UX con controles nativos, devuelve el impedimento a A2/A1;
no se instala ni se amplía stack para resolverlo en esta fase.

## proposal_options / recommended_option

Recomendada: resumen global + filas/vistas enlazadas provisionadas + detalle
tabular de trabajo/traza; controles nativos Grafana. Es dominante por alcance,
jerarquía y accesibilidad sin nueva aplicación. Alternativas y tradeoffs en
wireframe §1. No requiere decisión adicional del stakeholder para proponerla.

## ui_acceptance_criteria — para incorporar al PRD por A2

Todos son comprobaciones **futuras** y explícitas de la propuesta; no hay
resultado de ejecución en este pack. A2 asigna IDs canónicos al consolidar.

| ID propuesto | Criterio verificable | Traza PRD / evidencia propuesta |
|---|---|---|
| UX-01 | Primera apertura muestra resumen global de todos los proyectos con fixture de dos proyectos/dos versiones, seis perspectivas listas y sus datos/fuentes provisionados, sin query/panel authoring ni Explore obligatorio | OBX-014; AC-009/010; mock §§1–3 |
| UX-02 | Rango inicial propuesto 30 días, zona y alcance visibles; seleccionar historial/rango absoluto alcanza datos >30 días sin reimportación/purga. Navegación ida/vuelta conserva filtros; restablecer explica el alcance restaurado | OBX-025; AC-017; mock §§1–2 |
| UX-03 | Cada filtro de tiempo/proyecto/work/workflow/paso/actor/harness/modelo/perfil/versión y commit PC afecta registros esperados; mismo nombre y work en proyectos distintos no colisionan. Unknown/legacy es seleccionable cuando existe | OBX-016/021/023; AC-002/010/016; mock §2 |
| UX-04 | Cada cifra indica unidad, población/fuente y cobertura; tasas muestran n/N, fórmulas accesibles y N=0 como no aplicable. Iteraciones y duración no se confunden; escapes/runs no se capan como probabilidad | OBX-009/010; AC-004; mock §3 |
| UX-05 | Native, estimated, partial, unavailable y unattributed se distinguen, pueden coexistir y conservan razón/procedencia. No-data/denominador vacío no se renderiza como cero; cero solo cuando su contrato/fuente lo permite y lo evidencia | OBX-020/021; AC-010/012/013; mock §§3,5 |
| UX-06 | Fixture con input/output, cache/reasoning solapados, padre/hijos y coarse total muestra deduplicación y componentes sin suma doble. Uso solo a nivel sesión/work no se atribuye ni se repite por actor/paso; al filtrar se explican valores coarse excluidos | OBX-020/021; AC-013; mock §3 |
| UX-07 | Consumo de tokens, contexto recibido y payload de handoff ocupan paneles separados con unidades/fronteras distintas. Tamaños estimados muestran método/tokenizer disponible, nunca consumo real; tamaños por petición no se presentan como contexto único de paso | OBX-022; AC-014; mock §§3–4 |
| UX-08 | Detalle de trabajo ofrece traza/tablas con IDs y handoffs observados, capa lógica/física distinguibles. No crea arista entre actores por coexistencia ni infiere recreación/reuso por cambio de rol. Lifecycle desconocido y correlación faltante son explícitos | OBX-021/022; AC-014; mock §4 |
| UX-09 | Duraciones muestran límites observados, n/N válidos y pasos abiertos aparte; concurrencia no se suma como duración de pared; activo/espera humana solo con evidencia. Llamadas modelo/herramientas, retries y auxiliares no se deducen de spans o handoffs | OBX-024; AC-015; mock §3 |
| UX-10 | Comparación histórica agrupa por PC realmente ejecutado/commit disponible y muestra muestras/cobertura. Legacy retiene contrato/versión desconocidos. No usa HEAD del proyecto ni rankings, puntuaciones, recomendaciones o causalidad; correcciones y aceptación se separan por clase/base | OBX-023; AC-016/018; mock §§2–3 |
| UX-11 | Consulta, último evento, ingestión y último estado operativo tienen fechas/base temporal explícitas. Datos antiguos/huecos no implican error ni SLA incumplido. Actualizar solo consulta; pendientes/storage muestran alcance y fecha conocidos, unknown si faltan | OBX-002/018/025; AC-003/011/020; mock §§1–2,5 |
| UX-12 | Se evidencian loading, refresh con datos anteriores, empty instalación/filtros, error de panel, degraded, denied/declined, disabled y legacy; copy diferencia causa conocida/desconocida. Error no aparenta no-data; fallo storage no aparenta entrega exitosa; sin bloqueo de trabajo ni bypass de permisos | OBX-005/018/019/025/026; AC-005/011/018/020; mock §5 |
| UX-13 | Metadatos de detalle separan actor de recorder/source, conservan IDs/provenance y no contienen prompts/respuestas/contextos/handoffs/tool payloads. Marcadores sintéticos de contenido no aparecen tampoco en mensajes de error del dashboard | OBX-004/027; AC-007/019; mock §§2,4–5 |
| UX-14 | Filtros, tiempo, navegación y drilldown usan controles nativos verificables con labels, foco visible y teclado sin traps; dato/definición/traza accesible sin hover/color/arrastre exclusivos y con tabla equivalente. Contraste/targets cumplen los objetivos del mock §6 en tema final | AC-008/009/010; mock §6 |
| UX-15 | En 1440×900/1024×768 y reflow a 390 px/200%, filtros/estado/unidades siguen legibles; paneles se apilan y tablas anchas tienen scroll local sin ocultar acceso al detalle. No campaña por SO ni app móvil nueva | AC-008/009; mock §6 |
| UX-16 | Resultados muestran proceso además de tokens, con aceptación de handoffs separada de entrega y base explicit/delegated/unknown. Filtros/rango de cohortes y correcciones posteriores se explican; medidas equivalentes concuerdan con report sobre mismos registros, no con universos legacy/native distintos | OBX-009/010/014; AC-004/009/010; mock §3 |

`AC-xxx` en esta tabla abrevia `AC-OBX-xxx`, sin cambiar sus IDs.

### visual_implementation_notes

- Mapear navegación/enlaces/filas/variables a capacidades de la versión Grafana
  seleccionada por A4. La representación tabular evita obligar un plugin de grafos.
- No resolver desconocidos con fill(0), estimaciones de consumo del modelo o
  reparto proporcional de agregados. No ocultar coverage para «limpiar» el layout.
- Estados de medición/consulta/frescura independientes, títulos con unidades y
  denominadores adyacentes; tabla con valores exactos y procedencia.
- Gráficos/tablas y consultas de producción se definen en W4, no aquí.
- Mostrar medidas descriptivas de rechazo/escapes; no portar el veredicto legacy
  `not_filtering` al dashboard como evaluación. Pendiente consolidación F-03.
- Setup, aviso reconocido, sincronización e importación siguen sus mecanismos
  definidos en el PRD, no botones nuevos que operen el host desde Grafana.

## visual_risks y residual_manual_checks

- Evidencia estática suficiente para valorar **requisitos y propuesta**, pero no
  para afirmar calidad visual implementada, usabilidad empírica o conformidad AA.
  No se reclama revisión de screenshot ni «independent UX validation».
- W4 requiere revisión pre-implementación del encaje con el diseño técnico;
  el veredicto aquí no es `ui-ready-for-visual-implementation`.
- W6 requiere evidencia real de las vistas/estados, revisión postimplementación
  A3 obligatoria y validación A7 separada según sus reglas. Este pack no es
  `ui-validated-for-qa` ni sustituye AC-OBX-008.
- Chequeos manuales posteriores: primera apertura y retorno de drilldown; filtros
  y range antiguo; comparación con fixtures/report; lectura de gaps y valores
  coarse; estados de consulta fallida/integración declinada/backlog/storage;
  teclado/labels/foco/contraste/tablas; zoom/reflow; leyendas y razones legibles;
  contratos legacy y privacidad de detalle/errores.
- No ejecutar navegador/E2E sin autorización explícita futura por A1. No se
  solicita ahora para cerrar la propuesta de definición. Quién captura la
  evidencia manual real se asigna en el plan/validación, no se imputa al stakeholder
  una prueba que no ha aceptado.

## Handoff a A2: resultado y condiciones

**Acepto el brief para la contribución UX de W2.** Q-OBX-015 tiene ahora propuesta
visual y criterios verificables; se puede resolver al incorporar referencias y
criterios. No hace falta otra ronda de preguntas de producto desde UX.

**Apto para revisión readiness de definición desde la perspectiva UX una vez
consolidado**, no declaración de PRD READY: A2 incorpora el pack/mock y explicita
F-03; A2/A4 cierran F-02/diccionario y los otros contratos técnicos. Este artefacto
no vota W3 ni aprueba implementación/instalación.

Texto sugerido para el bloque visual del PRD:

> Evidencia de propuesta: wireframe estático anotado de UX (A3), `provided`,
> referido en ui-review-pack.md. No corresponde a un dashboard real. Cobertura
> de estructura, navegación, estados y criterios UX-01..16; revisión de
> implementación y accesibilidad permanece obligatoria. Veredicto W2:
> `ui-ready-for-solutioning`; `post_implementation_review_required=true`.

No hay `user-risk-override`: la propuesta aporta evidencia equivalente válida
para W2; no se está aprobando un dashboard sin evidencia de implementación.

### Registro operativo limitado por el alcance de escritura

Solo se autorizó escribir estos dos artefactos. No se escribieron progreso,
telemetría ni otros intercambios. A2/A1 deben enlazar este handoff y completar
registro operativo en el contexto de la ejecución que coordinan.

- actor/step observados: A3, W2.1/W2.4, `execution_mode=subagent`,
  `independence=not_required`.
- Resultado: propuesta entregada; sin voto de readiness ni validación de UI real.
- Uso tokens, trace/span padre y contexto nativo de la ejecución: no proporcionados
  en el handoff recibido; no se fabrican valores/identificadores ni se calcula uso.
- No se afirma persistencia de eventos de telemetría ni handoff completo a nivel
  del registro operativo; el coordinador conserva esa obligación.
