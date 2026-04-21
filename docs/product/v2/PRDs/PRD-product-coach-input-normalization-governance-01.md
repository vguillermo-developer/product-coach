# PRD - Product Coach Input Normalization Governance (01)

## Metadata
- id: `PRD-product-coach-input-normalization-governance-01`
- slug: `product-coach-input-normalization-governance`
- sequence: `01`
- estado: `DONE`
- owner: `product-coach`
- fecha: `2026-04-20`
- pid_baseline_from: `docs/product/v2/PID.md@2026-04-20-before-input-normalization-governance`
- pid_baseline_to: `docs/product/v2/PID.md@2026-04-20-after-input-normalization-governance`
- coverage_delta: `parcial` (normalizacion de entrada, input oficial posterior, settings de debug y autoridad de policies)

## Resumen
Introducir una capa obligatoria de normalizacion de entrada para que Product Coach no opere directamente sobre el prompt crudo del usuario. La salida normalizada (`intake_packet`) se convierte en el input oficial para discovery, routing, presets, handoffs y subskills.

El prompt crudo queda limitado a la fase de normalizacion. Solo puede reaparecer en modo debug, dentro de un bloque marcado para ser ignorado por subskills/agentes y usado exclusivamente por Product Coach o por un auditor de normalizacion.

## Objetivo de cambio
- Reducir ambiguedad y conversaciones innecesarias convirtiendo el pedido del usuario en un contrato de entrada estandar.
- Hacer visibles los campos faltantes sin inventar requisitos ni manipular la intencion del usuario.
- Evitar drift entre `SKILL.md`, playbook, presets y policies definiendo una autoridad normativa clara.
- Mantener el top-level de Product Coach como kernel de decision y mover detalle de gobernanza a policies cargadas bajo demanda.

## Gap actual
- La normalizacion aparece parcialmente como paso previo y parcialmente como ruta/preset, creando ambiguedad de ciclo.
- Algunos documentos todavia hablan de operar sobre el prompt crudo del usuario despues de la normalizacion.
- `prompt-presets.md` y `orchestration-playbook.md` duplican reglas detalladas que ahora deberian vivir en `references/policies/`.
- No existe un artefacto historico que documente este cambio como delta de producto.
- No existen settings explicitos para desactivar la normalizacion o activar debug de fidelidad.

## Alcance incluido
- Definir `normalizar-entrada` como bootstrap pre-discovery y pre-routing, no como ruta ordinaria.
- Establecer que el `intake_packet` / prompt normalizado es el input oficial para todo el proceso posterior.
- Definir settings:
  - `input_normalization_enabled=true` por defecto.
  - `input_normalization_debug=false` por defecto.
- Definir que desactivar normalizacion es excepcional y debe reportar `normalization_status=disabled`.
- Definir que debug puede incluir el prompt crudo en un bloque marcado como ignorado por subskills/agentes.
- Definir que `normalizar-entrada` trabaja solo en contexto, sin discovery de docs/codigo y sin persistencia por defecto.
- Ajustar playbook/presets para que las policies sean fuente normativa de detalle y esos archivos actuen como indice/routing/output contract.
- Mostrar transparencia del intake solo cuando falten datos, existan contradicciones o se active debug.

## Alcance excluido
- Instalar o publicar la skill.
- Ejecutar release.
- Persistir automaticamente `intake_packet` en `.productcoach`.
- Usar el prompt crudo como input operativo posterior a la normalizacion.
- Cambiar el modelo documental base `PID`/`PRD`/`Change Contract`.
- Instalar o publicar esta mejora; el cierre documental no implica release.

## Requisitos del PRD

### Bloque A - Bootstrap y input oficial
- `PING-001` Product Coach debe ejecutar normalizacion antes de discovery, routing, preset selection, preguntas o handoff.
- `PING-002` `normalizar-entrada` no debe abrir docs/codigo ni hacer discovery de la tarea.
- `PING-003` Tras normalizar, el `intake_packet` es el input oficial para discovery, routing, request hardening, presets, handoffs y subskills.
- `PING-004` El prompt crudo deja de ser input operativo tras la normalizacion.
- `PING-005` La route matrix no debe modelar `normalizar-entrada` como una ruta ordinaria seleccionada por preset.

### Bloque B - Settings y debug
- `PING-006` Debe existir `input_normalization_enabled=true` por defecto.
- `PING-007` Si `input_normalization_enabled=false`, Product Coach debe reportar `normalization_status=disabled` y tratarlo como modo excepcional de debug.
- `PING-008` Debe existir `input_normalization_debug=false` por defecto.
- `PING-009` Si `input_normalization_debug=true`, el `intake_packet` puede incluir un bloque `debug_raw_user_prompt`.
- `PING-010` `debug_raw_user_prompt` debe estar marcado explicitamente como ignorado por subskills/agentes.
- `PING-011` Solo Product Coach o un auditor/debugger de normalizacion puede usar `debug_raw_user_prompt` para comparar fidelidad.

### Bloque C - Transparencia y preguntas
- `PING-012` Cuando no falten datos bloqueantes, Product Coach no debe mostrar el detalle del `intake_packet` por defecto.
- `PING-013` Cuando falten datos, existan contradicciones o haya debug activo, Product Coach debe mostrar un resumen compacto: entendido, faltante/contradiccion y pregunta bloqueante.
- `PING-014` Las preguntas deben derivarse del input normalizado, no del prompt crudo.

### Bloque D - Autoridad normativa y deduplicacion
- `PING-015` `references/policies/` debe ser la fuente normativa para detalle de intake, documentos, flow, runtime gates, delivery y artefactos.
- `PING-016` `SKILL.md` debe contener solo kernel, hard stops, load order, workflow y output contract.
- `PING-017` `orchestration-playbook.md` debe actuar como playbook de bootstrap/routing/handoff y no duplicar detalle que vive en policies.
- `PING-018` `prompt-presets.md` debe actuar como catalogo de presets y outputs esperados, no como policy extensa duplicada.
- `PING-019` Si hay conflicto, la precedencia debe quedar clara.

### Bloque E - Formato canonico del input normalizado
- `PING-020` El `intake_packet` debe declarar `schema_version`.
- `PING-021` El `intake_packet` debe incluir `settings_effective` con valores resueltos y fuente del override.
- `PING-022` El `intake_packet` debe ser agnostico del routing y no incluir route hints, presets, flow decisions, visual-slice decisions ni actor rosters.
- `PING-023` El formato debe usar `field_inventory` con paths estables para `explicit`, `inferred`, `unknown`, `contradictions` y `assumptions_not_made`.
- `PING-024` El formato debe incluir `transparency_summary` para que Product Coach pueda mostrar resumen compacto solo cuando la politica lo permita.
- `PING-025` `debug_raw_user_prompt` debe declararse como bloque de auditoria no operativo, no como excepcion para pasar prompt crudo a subskills/agentes.

## Criterios de aceptacion
- `AC-PING-001` No hay fila de route matrix que trate `raw user request -> intake-normalization` como ruta ordinaria.
- `AC-PING-002` Los documentos runtime dicen que el input oficial posterior a normalizacion es el `intake_packet`.
- `AC-PING-003` No hay instrucciones posteriores que pidan revisar o rutear el prompt crudo; debug solo permite auditoria no operativa.
- `AC-PING-004` Los settings `input_normalization_enabled` e `input_normalization_debug` estan documentados.
- `AC-PING-005` El bloque debug del prompt crudo queda marcado como ignorado por agentes/subskills.
- `AC-PING-006` La normalizacion queda definida como context-only y pre-discovery.
- `AC-PING-007` La transparencia visible del intake solo se exige cuando faltan datos, hay contradicciones o debug.
- `AC-PING-008` Playbook y presets remiten a policies para detalle normativo y reducen duplicacion.
- `AC-PING-009` La precedencia normativa queda documentada.
- `AC-PING-010` El cambio queda registrado en este PRD antes de implementar el ajuste documental.
- `AC-PING-011` El schema del `intake_packet` define una forma canonica versionada.
- `AC-PING-012` `normalizar-entrada` no devuelve `routing_signals`; Product Coach deriva routing fuera del `intake_packet`.
- `AC-PING-013` El contrato de settings define precedencia de override y alcance request-scoped.
- `AC-PING-014` El debug del prompt crudo queda descrito como no operativo en runtime, schema, playbook y policies.

## Readiness gate
- `PO`: `pass` | rationale: `el cambio reduce friccion de intake y mantiene visible lo que falta sin inventar requisitos`
- `UX`: `pass` | rationale: `la transparencia condicional evita saturar al usuario y explica bloqueos cuando aparecen`
- `Tech Lead`: `pass` | rationale: `el bootstrap pre-routing y la precedencia normativa reducen drift y hacen determinista el flujo`
- weighted_result: `pass` (`4/4`; `PO=1`, `UX=1`, `TL=2`)
- unanimity_result: `pass`
- vote_iteration_count: `1`
- readiness_decision: `READY`

## Cambios esperados
- `SKILL.md`
- `references/orchestration-playbook.md`
- `references/prompt-presets.md`
- `internal-skills/normalizar-entrada/SKILL.md`
- `internal-skills/normalizar-entrada/references/intake-packet-schema.md`
- `references/policies/*.md`
- `docs/product/v2/PID.md`
- `MANIFEST.md`

## QA plan
- Verificar que normalizacion es bootstrap pre-discovery y no ruta ordinaria.
- Verificar que el prompt crudo queda fuera del input operativo posterior.
- Verificar que debug permite comparar prompt crudo vs normalizado sin exponerlo a subskills/agentes.
- Verificar que policies son fuente normativa de detalle y que playbook/presets no duplican reglas extensas.
- Verificar que el output visible mantiene transparencia solo cuando faltan datos o hay contradicciones/debug.
- Verificar que no se ha instalado ni publicado la skill.

## Transicion de estado
- Estado inicial: `READY`
- Motivo: scope y criterios de aceptacion definidos con unanimidad de comite.
- Estado intermedio: `QA`
- Motivo QA: implementacion documental aplicada y revisada contra criterios de aceptacion.
- Estado actual: `DONE`
- Motivo DONE: QA documental pass, telemetria de cierre registrada y cierre autorizado por el usuario el 2026-04-20.

## Ejecucion de implementacion (2026-04-20)
- Se actualiza `SKILL.md` para:
  - declarar precedencia normativa,
  - ejecutar normalizacion antes de discovery/routing,
  - establecer `intake_packet` como input oficial,
  - documentar settings `input_normalization_enabled` e `input_normalization_debug`,
  - limitar visibilidad del intake al caso de faltantes, contradicciones, debug o normalizacion desactivada.
- Se actualiza `references/orchestration-playbook.md` para:
  - quitar la fila de route matrix `raw user request -> intake-normalization`,
  - definir normalizacion como bootstrap,
  - declarar policies como fuente normativa de detalle,
  - reducir el playbook a bootstrap, lookup de policies, route matrix y contratos de output/handoff,
  - cambiar el contrato de decision/handoff a `source_request_ref`, `normalization_status` y `normalized_request`.
- Se actualiza `references/prompt-presets.md` para:
  - consumir solo input normalizado,
  - eliminar umbrales y reglas detalladas duplicadas,
  - remitir a `references/policies/` para gobernanza normativa,
  - conservar `intake-normalization` solo como descripcion bootstrap, no como ruta ordinaria.
- Se actualiza `internal-skills/normalizar-entrada` para:
  - prohibir discovery de docs/codigo durante normalizacion,
  - operar context-only y sin persistencia por defecto,
  - usar `source_request_ref` en lugar de exponer prompt crudo,
  - incluir `debug_raw_user_prompt` solo con debug activado y marcado como ignorado por subskills/agentes.
- Se actualiza `references/policies/intake-hardening.md` para:
  - usar `intake_packet` como fuente del `request_brief`,
  - prohibir uso operativo del prompt crudo y limitar debug a auditoria de normalizacion,
  - definir transparencia compacta solo cuando faltan datos, hay contradicciones, debug o normalizacion desactivada.
- Se actualiza `docs/product/v2/PID.md` con requisitos canonicos para input oficial, settings y debug.

## QA inicial
- `AC-PING-001`: `pass` | la route matrix ya no contiene `raw user request -> intake-normalization`.
- `AC-PING-002`: `pass` | `SKILL.md`, playbook, presets y schema declaran `intake_packet` como input oficial posterior.
- `AC-PING-003`: `pass` | el prompt crudo queda fuera del input operativo; debug solo habilita auditoria no operativa.
- `AC-PING-004`: `pass` | settings documentados en `SKILL.md`, playbook, normalizer y PRD.
- `AC-PING-005`: `pass` | `debug_raw_user_prompt` exige `ignore_for_subskills_and_agents=true`.
- `AC-PING-006`: `pass` | normalizacion definida como context-only y pre-discovery.
- `AC-PING-007`: `pass` | transparencia visible condicionada en `SKILL.md` e `intake-hardening.md`.
- `AC-PING-008`: `pass` | presets y playbook remiten a policies para reglas normativas y conservan solo intencion, routing y contratos.
- `AC-PING-009`: `pass` | precedencia declarada en `SKILL.md` y playbook.
- `AC-PING-010`: `pass` | este PRD fue creado antes del ajuste documental.

## QA/fix de formato de input normalizado (2026-04-20)
- Se redefine `internal-skills/normalizar-entrada/references/intake-packet-schema.md` como `intake_packet.v1` con forma canonica route-neutral: `settings_effective`, `source_context`, `normalized_request`, `field_inventory`, `question_candidates`, `transparency_summary`, `confidence` y bloque debug opcional.
- Se actualiza `internal-skills/normalizar-entrada/SKILL.md` para prohibir route hints/routing signals, usar `field_inventory` por paths y registrar settings efectivos.
- Se actualiza `SKILL.md` con contrato de override de settings y con debug como bloque de auditoria no operativo.
- Se actualizan playbook, presets, intake-hardening y agent-orchestration para consumir el nuevo formato y no tratar el prompt crudo como input operativo en debug.
- `AC-PING-011`: `pass` | el schema declara `schema_version: intake_packet.v1`.
- `AC-PING-012`: `pass` | el normalizer no incluye `routing_signals`; el playbook define routing assessment como derivacion posterior.
- `AC-PING-013`: `pass` | settings source precedence queda documentado en schema, normalizer y top-level.
- `AC-PING-014`: `pass` | debug raw prompt queda marcado como `operational_use: prohibited` y restringido a Product Coach/auditor.

## Riesgos residuales / dudas
- Las policies son ahora la fuente normativa principal; futuros cambios de detalle deberian tocar primero `references/policies/` y solo despues actualizar indices de playbook/presets si cambia el routing o el output contract.
- `input_normalization_enabled=false` queda documentado como modo excepcional; si se desea evitar cualquier uso operativo accidental, puede anadirse una advertencia de salida obligatoria mas visible.
- No se ha instalado ni publicado la skill.

## Verificacion de cierre (2026-04-20)
- QA documental: `pass`
- Criterios `AC-PING-001..014`: `pass`
- Normalizacion bootstrap pre-discovery: `pass`
- `intake_packet.v1` route-neutral: `pass`
- Debug raw prompt no operativo: `pass`
- Settings override contract: `pass`
- Policies como fuente normativa de detalle: `pass`
- Telemetria local/global fallback registrada: `pass`
- Artefactos operativos temporales del PRD: `none`
- Instalacion/release: `not-run`
- Decision de cierre: `DONE`

## Tabla de Coste de Tokens
- `work_id`: `PRD-product-coach-input-normalization-governance-01`
- `generated_at_utc`: `2026-04-20T17:00:04Z`

| timestamp_utc | phase | flow | model | usage_source | prompt_tokens | completion_tokens | total_tokens | notes |
|---|---|---|---|---|---:|---:|---:|---|
| 2026-04-20T16:59:51Z | closeout-backfill | full | manual | estimated | 0 | 0 | 0 | closeout backfill; historical token log unavailable |
| **TOTAL** |  |  |  |  | **0** | **0** | **0** | native=0, estimated=0 |

## Coste de Implementacion (Tokens)
| definition_tokens | implementation_tokens | total_tokens | implementation_ratio |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0.00% |
