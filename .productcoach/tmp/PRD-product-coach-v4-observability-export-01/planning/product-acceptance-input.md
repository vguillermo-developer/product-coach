# Product acceptance input — Product Owner (A2)

## 1. Control, autoridad y estado

- work_id: `PRD-product-coach-v4-observability-export-01`
- actor: Product Owner (`A2`); receptor: Tech Lead (`A4`), coordinado por Product Coach (`A1`).
- execution_mode: `subagent`; independence: `not_required`.
- context_id: `ses_da4e22dfcffe8V3I65O4fJHhRh`.
- mode: `plan`; phase_lock: `definition`; fecha: `2026-12-09`.
- project_root / W4_source_root: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- canonical_ref: `docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md`, estado leído `READY`.
- reviewed_definition_sha256: `fec7acfa443bb545ba0481f7881008dbee991c71c871784ce79b17d2cab4dc68`, recalculado sobre UTF-8 antes de `## Readiness committee (W3)\n`, normalizando solo Metadata `- state:` a `- state: <review-state>`.
- Fuentes operativas live: rol A2 y sus loads, `skills/decompose-stories/SKILL.md`, `core/delivery.md`, `core/schemas/story.v1.yaml`, `core/limits.md`, `core/operational-artifacts.md`, `core/modes.md`, `workflows/W4-technical-design-planning.md`. Evidencia visual ya leída: `ui-review-pack.md` y `dashboard-wireframe.md` del work; manda el contrato integrado en el PRD.
- Perfil leído: `.productcoach/config.yaml`, `models.profile=default`; tiers OpenCode configurados `deep-reasoning=github-copilot/gpt-6.1-sol#high`, `balanced=github-copilot/gpt-6.1-sol#medium`, `fast=github-copilot/gpt-6-luna#high`. Esta ejecución usa la sesión disponible; no verifica ni afirma aplicación nativa del modelo por rol.
- Actualización recibida: mantenimiento específico `applies_to A7→A6` aprobado; `project_config validate=VALID` y bootstrap/pin/check correctos reportados por coordinación. Ambos estándares leídos ya declaran `[A4,A5,A6,A8]`. No repetí ni afirmo haber ejecutado esas verificaciones.
- El antiguo impedimento y el texto «W4 no iniciado» en progreso/registro W3 son históricos respecto de la instrucción actual; no abro otro bloqueo ni edito esos documentos.
- Raíz congelada comunicada para ejecución futura W5/W6:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  W4 usa fuentes live; no ejecuté check/pin, cargué instrucciones del snapshot ni modifiqué su contenido.

**Naturaleza del resultado:** insumo PO para co-definición, no plan cerrado, historias, aprobación técnica, adopción de dependencias, revisión W3 repetida ni confirmación PO del plan final. Los IDs `F`, `V`, `P`, `Q` siguientes son referencias de discusión operativa, no nuevos requisitos ni IDs de historias `S…`. Ninguna prueba se ha ejecutado en esta contribución.

La solicitud de implementar habilita preparar W4, pero aún no hay go-ahead del plan W4.6. Sin código, instalación real home/global, cambios de proveedores/credenciales/permisos, commits, Docker, llamadas nativas de pago ni browser/E2E en este trabajo. Un futuro ensayo aislado no autoriza instalar la copia en el home real.

## 2. Resultado que proteger y propuesta de cortes

El stakeholder necesita datos estructurados y fiables para evaluar **manualmente** Product Coach entre proyectos, no puntuaciones, recomendaciones ni causalidad. Proceso/calidad y resultados acompañan consumo; medir menos datos no debe parecer ahorro. Una instancia local común, setup aprobado por harness, continuidad offline, privacidad y procedencia honesta son parte del resultado, no extras posteriores.

| Grupo propuesto | Contribución demostrable sobre sus dependencias | Dependencias funcionales propuestas; no secuencia técnica cerrada |
|---|---|---|
| `F` Base de evidencia segura, solo si A4 justifica separarla | Un productor puede registrar/releer metadata válida, rechazar la inválida de forma segura y conservar eventos semánticos existentes sin corrupción. Habilita evidencia utilizable offline. **No** entrega Grafana, captura nativa ni análisis completo. | Sin feature posterior como requisito para probar su resultado; habilita V1 y normalización de VO/VC/VP. Si es solo plumbing sin demostración propia, integrar en V1. |
| `V1` Seguir trabajando sin Docker/servicio y recuperar pendientes | La operación continúa; estado local explica degradación; confirmación global no se repite; metadata sobrevive y se reintenta oportunistamente sin servicio transportador host. | F si se conserva separado. Entrega local se demuestra con receptor de contrato controlado; la persistencia real de la stack se completa con V2, no se declara probada aquí. |
| `V2` Abrir un único servicio y dashboard global listo con fixtures | Dos proyectos llegan a la misma stack; al abrir hay resumen y seis perspectivas con datos/fuentes provisionados, filtros y detalle, y sobreviven al reinicio. | V1 para lifecycle/fallback; V3/V4 para semántica y consultas completas. Puede haber un hito de ingestión consultable previo, pero no llamarlo dashboard completo ni duplicar ese outcome en historias por DB/API/UI. |
| `VO` Captura OpenCode trazable | Actividad PC registrada genera observaciones desde eventos/API OpenCode aprobados, contabilidad cualificada y evidencia de capacidades/limitaciones de la combinación ensayada. | F/V1 y contrato de binding resuelto por A4. Para la afirmación nativa final se necesita el ensayo autorizado VO-P2, no solo fixtures. |
| `VC` Captura Codex trazable | Hooks aprobados de peticiones/intentonas registran uso disponible con trust intacto, semántica inclusiva y faltantes explícitos. | Igual base compartida; la verificación nativa Codex es propia, no heredada de VO. |
| `VP` Captura Copilot CLI trazable | Extensión PC aprobada observa la sesión CLI existente y envía metadata filtrada mediante helper, sin sesión de reemplazo, exportación raw ni bypass TLS. | Igual base compartida; verificación nativa Copilot propia. No depende de fingir que command hooks contienen tokens. |
| `V3` Inspeccionar un paso: contexto, transferencias, tiempo, llamadas y cobertura | Desde registros de prueba o captura autorizada se explican tamaños, lifecycle, relaciones y tiempos reales/desconocidos sin confundirlos con consumo. | F/contratos compartidos y V2 para recorrido visual. Su cálculo/consulta se puede probar con fixtures antes de las tres capturas nativas; no prueba esas fuentes. |
| `V4` Comparar proceso/resultados y versiones con números explicables | Métricas equivalentes concuerdan con report; cohortes, correcciones, tokens, modelos y procedencia se comparan sin duplicación ni veredictos de eficiencia. | F, definiciones de uso de VO/VC/VP y V2 para presentación. Fixtures no requieren terminar las integraciones nativas para verificar cálculos. |
| `V5` Conservar y recuperar historia sin falsear continuidad | Datos antiguos siguen consultables, importación opcional no duplica ni revela contenido, y movimientos/worktrees/copies no fusionan proyectos o contratos de roles indebidamente. | V1/V2 para historia persistida, V4 para comparación; reglas mínimas de identidad necesarias en V1/V2 se extraen conjuntamente, no se aplazan hasta este grupo. |

Prioridad de valor: primero continuidad local/evidencia segura, después recorrido común ingestión→consulta→dashboard con fixtures fiables. Capturas por harness y análisis pueden avanzar con contratos estables; después cerrar historia/continuidad y verificación integrada. Esto **no** determina paralelismo: A4 debe resolver boundaries, recursos compartidos, dependencias, estándares y encaje A3. No se fija cantidad de historias, backend, nombres CLI, propietarios de archivos ni ramas.

No añadir una última «historia integración» que sea la única con valor: cada corte debe probar su propio resultado sobre dependencias. El control integrado final comprueba composición/regresión, no sustituye resultados ausentes. Las obligaciones comunes se referencian por Q y faceta aplicable.

## 3. Obligaciones comunes: una definición, evidencias por superficie afectada

Los casos siguientes especifican comprobaciones futuras. A4 asignará comandos/check IDs reales y responsables en el plan; no se inventan comandos de producto aún inexistentes.

| Ref / requisito | Caso y resultado esperado | Verificación y fuente de observación |
|---|---|---|
| `Q-PRIV` — OBX-027; AC-019/033 | Introducir marcadores sintéticos en prompt, respuesta, contexto, handoff, tool arguments/results, error/stack, labels y metadata arbitraria. Filtrar antes de cualquier persistencia/envío. Ningún marcador, hash de contenido o fragmento aparece en registros observability, cola, payload OTLP, almacenamiento, dashboard/detalle/error o diagnóstico. Errores solo con razón/schema-path/count seguros. No recoger sesiones no PC. Los archivos fuente de fixture pueden contener el marcador; no son observabilidad persistida. | Test de selección allowlist y validación negativa; inspección de salidas/cola con marcador; captura del payload sanitizado en receptor de prueba y después consulta de almacenamiento/dashboard. Inspección del punto de filtrado antes de ledger/logs. No archivar payload nativo bruto para «demostrar» privacidad. |
| `Q-HONEST` — OBX-013/020/021; AC-025/026 | Fuente nativa con cobertura parcial y actor desconocido conserva las tres dimensiones simultáneamente. Reported 0, defaulted 0, ausencia y fuente indisponible no se equiparan; total comparable solo con semántica conocida. Uso coarse no se multiplica ni prorratea; mixed PC/no-PC se excluye y se explica. | Fixtures con oráculo independiente, observaciones normalizadas con accounting_basis/reportedness y consultas filtradas; comparar cantidad/importe conocido excluido y n/N propio de cada medida. No inferir universo no observado. |
| `Q-LIGHT` — OBX-002/011/017/018; AC-011/020 | Un límite normal de operación/prompt hace captura y envío acotados, sin inferencia adicional, heartbeat, poll/sleep para drenar ni daemon host. Exit puede dejar pendientes. Un clic Actualizar solo consulta. Un arranque ordinario no hace pull/build/upgrade, cambia contexto Docker ni espera Grafana. | Fake clock, contadores de requests/lifecycle/dispatches y receptor controlado; inspección de manifiestos/registro de procesos y ausencia de scheduler de transporte. Default: health/connect ≤250 ms; inline ≤2 s y un intento red ≤1 s; startup fuera de camino crítico ≤10 s; lock ≤100 ms; un batch por frontera; sync finito default 30 s. Honor shutdown nativo más corto. Son límites overhead, no SLA de ingestión. |
| `Q-DUR` — OBX-007/018/025; AC-003/017 | Commit final y dedup index atómicos antes de full-success 200; crash/lost ack y replay no añaden observaciones. Disk full/read-only no da éxito. Timeout/408/429/502/503/504 queda pendiente; permanente/conflict/contract/permission detiene retry idéntico. PartialSuccess inesperado queda uncertain, no full ack ni retry ciego; singleton >límite queda blocked sin descartarlo. | Fault injection, lectura de cursores/ledger y consulta final de IDs tras reinicios; casos batch ≤100 o ≤256 KiB; reloj/backoff persistido y Retry-After. Test del receptor real de V2 y del cliente V1: un mock de 200 no prueba durabilidad de la stack. No promesa de recuperación ante desastre ni pérdida previa a persistencia. |
| `Q-COMPAT` — OBX-001/003/005/010; AC-001/004/007 | Existing telemetry_event.v1 permanece estricto y separado de pc_observation.v1. Producer semántico y recorder no se confunden; no sintetizar decisiones de otro actor. JSONL locked/fsynced, direct/pending_events, eventos/IDs y default validate/report conservan su contrato. Extended report se selecciona explícitamente. | Fixture legacy + regresiones existentes, validate/report del producto desarrollado y comparación de registros/valores esperados; rechazo de campo nuevo en v1 y aceptación solo por envelope adecuado. Sin reconstruir decisiones faltantes ni reinterpretar historia DONE. |
| `Q-VIS` — OBX-014; AC-008/034/035 | En cada recorrido visual afectado, controles nativos etiquetados con foco y teclado sin traps; dato/definición/traza accesibles sin hover/color/drag exclusivo y con tabla; contraste AA y targets 24×24 CSS px o spacing equivalente comprobados en tema final. Filtros/estado/unidades accesibles a 1440×900, 1024×768, 390 px y zoom 200%; tablas anchas con scroll local y detalle alcanzable. | A3 W4 fit/pre-review `ui-ready-for-visual-implementation` antes de implementación; evidencia visual real y revisión postimplementación A3 más validación A7 separada después. Preparar matriz manual/capturas para esos recorridos; propietario real lo asigna el plan. Ninguna automatización browser/E2E autorizada; wireframe/JSON de dashboard no prueban teclado, contraste o reflow. |
| `Q-DEP` — OBX-012/028 | Stack/adapters usan componentes/versiones adoptados por evaluación W4 cerrada, no «latest» ni dependencia implícitamente aprobada. Retention real no contradice OBX-025. Helpers tools/ siguen stdlib; glue nativo queda aislado según estándares, sin instalar SDK/tokenizer por comodidad. | A4 enlaza evaluación atribuible, origen/security/licencia/version pinning, manifiestos y comprobación de imports/packaging. Docker prueba contrato de stack; API/provider prueba fuente nativa. No matriz SO ni sustitución entre ambos. |
| `Q-NATIVE` — OBX-019/020/028; AC-012 | Cada combinación anunciada requiere contrato versionado más run nativo observado expresamente autorizado. Fixtures, doc/source y eventos inyectados no son captura observada. Missing, decline, managed block o versión sin capability deja limitación visible, no soporte verificado. | Registro por harness/API/observer/provider/model/version con identidad de fuente, autorización, medidas vistas/ausentes, IDs normalizados y correlación evidenciada, sin contenido raw. Estado ahora `pending_not_run`. Ver §8. |

## 4. Casos PO por contribución

### F — Base habilitante demostrable, no promesa de feature futura

| Caso | Entrada / acción | Resultado esperado | Refs y verificación futura |
|---|---|---|---|
| `F-P1` Evidencia válida y procedencia | Un evento semántico con actor y una observación nativa sin actor, cada una con recorder/source; binding válido y otro ambiguo. | Ambos tipos válidos en sus contratos; decisión semántica sin actor se rechaza; recorder no sustituye actor. Binding ambiguo queda coarse/unattributed con razón. Se relee metadata útil y segura. | OBX-001/004/013/021/027; AC-007, Q-PRIV/Q-HONEST/Q-COMPAT. Test de validación, persistencia/relectura y safe-error con expected records explícitos. |
| `F-P2` Productores concurrentes y pending | Dos productores para el mismo work intercalan recording, direct y pending-event paths; repetir un ID idéntico y otro conflictivo. | Líneas completas válidas, sin decisiones centralizadas en A1. Replay idéntico no duplica; conflicto se señala. Eventos pendientes persisten cuando permitido; ninguna escritura bloqueada se elude. | OBX-001/003/005/007; AC-001/007; Q-COMPAT. Prueba multiproceso y validate de traza terminada; cursor/event IDs como evidencia, no solo exit 0. |
| `F-P3` Identidad OTLP sin doble observación | Proyectar dos proyectos con logical IDs iguales a logs/spans/events/metrics; replay y revisión del mismo measurement. | OTLP trace/span válidos no cero 32/16 hex, namespaces distintos y mapping estable. Una observación no se suma de nuevo por proyecciones/revisiones. work/request/context IDs no son metric labels. No parentage inventada. | OBX-004/007/008/016/021; AC-002/007/028 facetas; schema/OTLP validator, catálogo de labels y consultas por IDs. |

Si A4 no puede demostrar estos resultados sin cerrar V1 completo, propongo fusionar F/V1. No exigir una foundation separada por ser una «capa schema».

### V1 — Offline/no Docker, estado honesto y reanudación

| Caso | Entrada / acción | Resultado esperado | Refs y verificación futura |
|---|---|---|---|
| `V1-P1` Trabajo no bloqueante | Invocación PC con Docker ausente, inaccesible, stack caída, startup fallido o acción denegada; repetir en sesión/proyecto diferentes. | Workflow prosigue; metadata permitida queda durable local; status offline expone fallo, cobertura/pending y fecha conocida. Warning confirmado no reaparece para mismo código/contrato, tampoco tras recuperación/recurrencia; condición distinta puede avisar. Native permission prompts permanecen. Si persistencia denegada, señal/pending según contrato, no éxito falso. | OBX-002/005/011/017/018; AC-005/011/020/031/032; Q-LIGHT/Q-PRIV. Stubs de Docker/permisos/clock, status y estado global en raíz de prueba aislada; no home real. |
| `V1-P2` Una frontera, replay y backlog | Persistir antes de envío; cortar respuesta después del commit del receptor y antes del ack/cursor local; reiniciar cliente y sincronizar al siguiente límite normal o sync explícito. | Misma metadata llega una vez; pending sigue visible hasta ack durable válido, no se drena en background sin invocación. Sync informa remainder al agotar presupuesto. End del prompt no exige vaciar cola. | OBX-002/007/018; AC-003/020/031; Q-DUR/Q-LIGHT. Receptor controlado, ledger/cursor, request count y snapshot de status; V2 añade prueba stack real. |
| `V1-P3` Destino o respuestas inválidas | Puerto ocupado por otra app, health instance/contract distinto, redirect/no-loopback, partialSuccess, timeout, 429/Retry-After, schema conflict, tamaño excesivo. | No filtrar datos a destino ajeno ni avanzar cursor erróneo. Pending/uncertain/blocked/permanent se distinguen, backoff para futuras fronteras, sin retry idéntico infinito ni pérdida silenciosa. | OBX-006/007/018/027; AC-003/006/017/019/020; Q-DUR/Q-PRIV. Servidor de contrato, captura de requests sanitizados, fault cases y razones seguras. |

### V2 — Servicio común y primera apertura usable

| Caso | Entrada / acción | Resultado esperado | Refs y verificación futura |
|---|---|---|---|
| `V2-P1` Dos proyectos, stack única | Dos invocaciones concurrentes desde carpetas homónimas con work_id idéntico, más subagentes; setup de stack en entorno de prueba autorizado. | Un registry/Compose project/servicio; asociación automática distinta por proyecto, sin escanear ajenos. Subagentes reutilizan invocación, no startup por evento. Definition/state diseñados para common home futuro; test usa raíz aislada, no instalación real. Todos los puertos 127.0.0.1. | OBX-004/006/015/016/017/028; AC-002/006/011; Q-LIGHT/Q-DEP. Compose config e inspección de bindings/listeners reales en ensayo autorizado, registry, IDs y consultas de ambos proyectos. |
| `V2-P2` Primer acceso, fixture completa | Ingerir fixture metadata-only de dos proyectos, dos runtime versions, modelos/perfiles distintos, actores, handoffs y lifecycle; abrir stack limpia y reiniciar. | Resumen global y seis perspectivas listas con data sources, sin query/panel authoring ni Explore obligatorio; filtros, unidades, coverage y detalle funcionan. Dashboard/datos siguen tras stop/start sin borrar volúmenes. Sin full-dashboard PASS si V3/V4 o la revisión visual siguen pendientes. | OBX-009/014/015; AC-009/010/021; Q-VIS/Q-PRIV y casos V3/V4. Inspección de provisioning + queries expected + evidencia manual de primera apertura y retorno. |
| `V2-P3` Respuesta durable real | Lost ack tras commit; restart de receptor/store, intento posterior de mismo batch; storage full/read-only. | Un registro consultable por ID después de replay/restart; ni fallo storage ni collector acceptance intermedio aparentan full durable ack. | OBX-007/018/025/028; AC-003/017; Q-DUR. Fault/restart y consulta en stack real posterior autorizada; no reemplazar por mock de V1. |
| `V2-P4` Estados y recorrido básico | Instalación vacía, filtros sin población, loading, refresh con valores previos, error de panel, integración denegada/declinada, disabled, legacy; drilldown y regreso. | Estados distintos; error no dice «sin actividad». Filtros/rango conservados, reset explica alcance, unknown seleccionable; status muestra su propia fecha/scope, incluso fuera del rango. Grafana caída se informa mediante status local V1, no UI imposible. Refresh no sync. | OBX-014/018/021; AC-022/023/025/031/032/033/034/035; Q-VIS/Q-LIGHT/Q-PRIV. Fixtures de estado, query/call counters y revisión visual manual futura. |

### VO / VC / VP — Tres contribuciones nativas, no una caja genérica

Contrato compartido `N-P1` (referenciar en cada harness): setup aprobado muestra paths/diff y consentimiento por revisión; conserva unrelated plugins/hooks/OTel destinations/providers/credentials/permissions. Decline, stale trust, managed block y versión sin capability dan estado degradado con razones, sin bloquear trabajo ni sobreescribir settings. Captura solo PC registrado y descendientes evidenciados; late usage usa binding de dispatch, no rol actual. Cada observación preserva source/recorder/runtime/identity/accounting. Refs OBX-001/002/004/013/019/020/021/027/028; AC-007/012/013/019/020/025/026/033; Q-PRIV/Q-HONEST/Q-LIGHT/Q-NATIVE.

Verificación `N-P1`: fixtures de configuración con sentinels unrelated y diff antes/después; source events sintéticos de requests/subagents/auxiliares/late/duplicados y mixed-PC; normalizado/ledger/request OTLP/resultados. No setup real en home ni llamadas nativas ahora. A4 concreta el registro de bindings y consentimiento; PO no lo inventa.

| Caso | Fuente / entrada | Resultado esperado | Verificación futura y alcance |
|---|---|---|---|
| `VO-P1` Mapping OpenCode | Contrato V2 session.step started/ended/failed, auxiliary usage.recorded y aggregate usage.updated; missing/defaulted zero, logical role switch, fork/compaction. Fixture: input=1000, cache.read=600, cache.write=100, output=200, reasoning=80. | Normalización de esta base disjunta: I=1700, O=280, T=1980; qualification harness_normalized_context_adjustable. Aggregate no se suma a deltas. Failed sin usage unavailable. Cambio lógico no recrea sesión; snapshot antiguo no se llama contexto exacto de entrada. | N-P1, Q-HONEST; OBX-013/020/021/022/028; AC-012/013/014/025/026. Source-versioned fixtures y oráculo aritmético independiente; no afirmar billing raw ni fuente instalada observada. |
| `VO-P2` Fuente OpenCode observada | Futura invocación PC autorizada sobre plugin/API/harness/provider identificados, con IDs y registro de binding. | Evidencia nativa seleccionada soporta mapping y correlación de lo visto. Campos ausentes y auxiliary coverage documentados; sin sesión/contexto fabricado ni PASS heredado de fixtures. | Q-NATIVE + N-P1. Observar fuente real y su observación sanitizada/persistida; `pending_not_run` hasta autorización y ejecución. |
| `VC-P1` Mapping Codex | PostModelRequest nullable, completed/failed/cancelled, retry attempts y thread/request/attempt/kind cuando expuestos. input_tokens=1000, output_tokens=200, total_tokens=1200, cache_read=600, reasoning=80. | I=1000, O=200, T reportado=1200, no 1880. Preservar y señalar total inconsistente, no corregirlo silenciosamente. Cache/reasoning componentes. Missing IDs limita dedup/correlación y no inventa pre/post pairing. Null usage unavailable; transcripts no son interfaz. | N-P1, Q-HONEST; OBX-013/020/021/024/028; AC-012/013/015/025/026. Fixtures por capability/version, source receipt IDs cuando corresponda y count_basis de intentonas. |
| `VC-P2` Fuente Codex observada | Futura invocación PC autorizada con native hook trust y versión efectiva registrados. | PostModelRequest real enlazado al work/alcance evidenciado; capabilities main-source no se atribuyen a binario sin prueba. Trust no se elude, null sigue null. | Q-NATIVE + N-P1; `pending_not_run`. Evidencia metadata-only de hooks/source mapping, recibos y materialización. |
| `VP-P1` Mapping Copilot | Extensión eager CLI-owned/host-injected observa assistant.usage, lifecycle y model/tool events; leaf=1200 y leaf=300, parent invoke_agent=1500 y replay del leaf=1200. | Total conocido de leaves=1500 una vez; parent separado no suma otros 1500. Inclusive cache/reasoning no se añaden. Usage de vida efímera perdido antes de ledger es capture gap; aggregate no reconstruye roles. Command hooks sin tokens no se convierten en fuente nativa de uso. | N-P1, Q-HONEST; OBX-013/019/020/021/024/028; AC-012/013/015/020/025/026. Fixtures de API/events versionados, receipts/bindings y lifecycle del helper. |
| `VP-P2` Fuente Copilot observada | Futura ejecución PC autorizada, extensión se une a la sesión existente y filtra en memoria antes de helper directo. | Contrato real de API/observer/provider verificado; sin replacement session/idle worker ni exporter raw file. No usar rechazo de HTTP nativo para desactivar TLS/trust; ruta stdlib sanitizada conforme a contrato W4. | Q-NATIVE + N-P1; `pending_not_run`. Evidencia de sesión/host-injected API, origen de usage y petición sanitizada; settings preservation y estado unavailable si fuente no expuesta. |

Las tres contribuciones aplican además un caso numérico común: 1500 tokens leaf atribuibles + 300 coarse **no solapados** permiten subtotal conocido global 1800 con alcances separados; filtro actor muestra solo 1500 y explica 300 excluidos. Si 300 fuera parent/overlap no se añade. Native+estimate del mismo request se materializa prefer-native, preservando historia sin suma doble. Falta de stable source ID garantiza replay del receipt persistido, no detección universal de callbacks duplicados.

### V3 — Entender un paso sin confundir tamaños, trabajo o comunicación

| Caso | Entrada / acción | Resultado esperado | Refs y verificación futura |
|---|---|---|---|
| `V3-P1` Tamaños y lifecycle | Envelope accesible `á🙂` (2 codepoints, 6 B UTF-8), handoff serializado con refs, dos request snapshots en un paso; sesión same-ID con cambio de rol, resume, fork, old→new replacement y compaction evidenciados, más lifecycle desconocido. | Bytes=6; si se ofrece estimate opcional char_div_4_unicode_v1, ceil(2/4)=1 con método/scope, **no** token consumido. pc_pack_subset si falta system/history. Handoff mide serialización real sin dereference; retry transferencia separada, replay misma tentativa una vez. Entry/first/last/max/request tamaños separados, no suma «contexto paso». Resume/reuse/recreation solo con evidencia; compaction cambia epoch, no session. | OBX-022; AC-014/027/028; Q-PRIV. In-memory size functions con serializer real, fixture lifecycle, consulta y paneles/tablas separados con procedencia. No exigir tokenizer opcional para pasar. |
| `V3-P2` Tiempo concurrente y llamadas | A=[0,10] s, B=[5,15] s, paso abierto, intervalo inválido; A tiene wait completo [2,4] o solo evidencia parcial en variante. Dos dispatches del mismo generation, tool begun, proposal blocked y compaction count coarse. | Pares completos A/B=10 s cada uno; union busy=15 s, request-seconds=20 s, no 20 como wall. Wait A=2 s; non-wait elapsed A=8 solo con cobertura wait completa, nunca «CPU activa medida». Partial wait conserva conocido/unclassified. Open/negative fuera de percentiles completados. Retry cuenta dispatch adicional, no iteración; blocked no ejecución; coarse count no inventa filas. | OBX-024; AC-015/029; Q-HONEST. Clock/event fixtures con IDs y count_basis; oráculo duración/unión/counts; consulta extended y tablas de límites/n faltantes. |
| `V3-P3` Traza y cobertura filtradas | Roles coexisten sin handoff; uso nativo partial unattributed; fuente de tamaños solo estimate; N total actividad no observado; stale status y query nueva. | Sin arista por coexistencia ni recreación por rol. Tablas logical/physical con IDs evidenciados, recorder separado y unknown explícito. Fuente/availability/coverage/attribution ortogonales; razones/units/n/N visibles; no «0» ni porcentaje sobre universo inventado. Source/observed/ingested/query/status tiempos distinguidos y backlog solo known-as-of. | OBX-004/008/014/021/022/024; AC-010/023/024/025/028/029/031/032/033; Q-VIS/Q-HONEST/Q-PRIV. Expected observation sets por filtro y revisión manual de detalle/coverage/time. |

### V4 — Comparación manual: proceso, tokens, resultados y versiones

| Caso | Entrada / acción | Resultado esperado | Refs y verificación futura |
|---|---|---|---|
| `V4-P1` Diccionario y equivalencia | Fixture semántica con starts abiertos/cerrados, sent attempt1=3 con accepted=2, received handoffs/rejects, retry missing flag, 3 escapes/2 origin starts, reclassification y efficacy/W8/mode/model/execution facts. | First-pass handoff=2/3; escapes/runs=3/2, no cap a 100% ni probabilidad de defecto. Todas las medidas del diccionario/OBS-007 conservan bases: iterations sobre starts, missing flags aparte, origin final, route/override/freshness, mode known denominator, requested/actual con ambos conocidos en extended, historical role contract e independencia. Delivery acceptance es otra población. Sin dashboard verdict not_filtering ni score/ranking/recomendación nueva. | OBX-009/010/014; AC-004/024/036; Q-COMPAT. Oráculo independiente por cada fila del diccionario; igualdad legacy solo sobre sus mismos registros/formulaciones y extended para nuevas bases; query materializada y tablas visibles. N=0 null/not-applicable; median legacy vs nearest-rank nuevos percentiles. |
| `V4-P2` Cohorte y corrección posterior | Work con usage propio=1000 previo al rango, cierre dentro del rango; corrección enlazada posterior=200 conocida antes del query cutoff; variante sin corrección aún conocida. Closure explicit/delegated/unknown y clases separadas. | Cohorte cerrada=1; después de conocer corrección: tokens/change=1200/1 y first-pass delivery=0/1. Antes: known=1000/1 y first-pass=1/1 si sin W7 rechazo, siempre known-as-of y coverage. Los 200 se etiquetan fuera del activity window, no se insertan en consumo por ocurrencia dentro del rango. No duplicar corrección con rework ni asumir unique defects al sumar categorías. | OBX-009/010/020/021; AC-004/024/026/030/036. Oráculo por record/revision/cutoff, queries con closure cohort vs occurrence, tablas de own/correction/class/basis y casos correction unfinished. |
| `V4-P3` Versión, filtros y procedencia | Dos runtime manifests/commits y recorder distinto; cambiar HEAD del consumer; late records originales, datos legacy v1/v2/unknown, perfiles/modelos solicitado≠real. Filtro actor aplicado a panel de cohortes que no admite esa dimensión. | Runtime no se sustituye por consumer HEAD ni exporter's version; legacy no se relabela por fecha/código actual. Grupos por provenance compatible, muestras y cobertura; si versión de closure difiere de usage/correction, subtotales explícitos. Dimensión no aplicable se explica, no se ignora ni inventa actor de cierre. Desglose coarse excluido según Q-HONEST. Comparación descriptiva, no causal. | OBX-004/013/016/021/023; AC-010/016/023/025/026/030/036. Fixtures de loaded manifest/bindings/late import y oráculos por filtros; consulta y revisión de leyendas/tablas. |

### V5 — Historia e identidad continua, sin purga ni reconstrucción

| Caso | Entrada / acción | Resultado esperado | Refs y verificación futura |
|---|---|---|---|
| `V5-P1` Histórico accesible | Datos >30 días; rango inicial last30, seleccionar todo/absolute; stop/start stack y quitar una source-project fixture ya ingerida; backend con default TTL potencial y fallo de disco. | Last30 solo default consulta, zona/alcance visibles; older data accesible sin importar de nuevo. Historia independiente de fuente y sin TTL/compactor expiry oculto; stop nunca delete volumes. Growth/error visible sin purge automática ni ack falso. | OBX-007/025; AC-017/022/030/031/032; Q-DUR/Q-DEP/Q-VIS. Inspección config efectiva retention, fixture fechada y queries antes/después de restart/removal en sandbox, storage fault y navegación manual. No alegar garantía de décadas solo por timestamp viejo. |
| `V5-P2` Import explícito e idempotente | telemetry_event.v1 JSONL y pc_observation.v1 JSONL/OTLP mapping conocido por paths explícitos; repetición/import+live; línea inválida vecina de válida, unknown major, unallowlisted fields con marcador, sin runtime/role provenance. | Import opcional sin mutar fuente: una observación por clave válida, counts accepted/duplicate/invalid/unsupported/dropped/unresolved y líneas seguras. Unknown no se rellena con tokens/context/version actuales. Valid independientes pueden entrar pese a invalid vecinos; cada batch aceptado es atómico. Sin transcripts/v3 archives/recursive scan ni old tools. | OBX-007/023/026/027; AC-016/018/019/033; Q-PRIV/Q-COMPAT. Comparación source bytes, expected count/record IDs/metadata y safe diagnostics; consulta de historia por original role contract. |
| `V5-P3` Continuidad y colisiones | Proyecto con explicit ID/marker, linked worktree mismo git-common, move con continuity/old location absent, live copy con marker duplicado, mismo nombre/remote/work_id, old location inaccesible, escritura registry/marker denegada y proyecto no git. | Worktrees comparten project_id pero no checkout/invocation; move evidenciado mantiene historia. Live copies/clones no se fusionan por nombre/remote/marker; conflicto explícito se reporta. Continuidad ambigua provisional; sin persistencia unresolved invocation, no common unknown ID ni config edit. Paths privados solo registry, no observability attributes. | OBX-004/016/023/027; AC-002/007/016/018/023; Q-PRIV. Filesystem/git-common fixtures aisladas, registro y consultas por IDs; sin explorar proyectos ajenos o datos reales. |

## 5. Mapa completo de los 28 requisitos

La columna de contribución identifica quién debe demostrar la obligación al co-definir, no ownership de archivos ni una autorización de historia. Una obligación compartida tiene una referencia y pruebas de facetas, no N copias del mismo criterio global.

| Requisito | Contribución / casos específicos | AC canónicos relacionados o control propio |
|---|---|---|
| OBX-001 | F-P1/P2; N-P1 | AC-001/007; Q-COMPAT |
| OBX-002 | V1-P1/P2; N-P1 | AC-002/003/020; Q-LIGHT |
| OBX-003 | F-P2 | AC-001; Q-COMPAT |
| OBX-004 | F-P1/P3; V2-P1; V5-P3 | AC-002/007/023/033 |
| OBX-005 | V1-P1; F-P2 | AC-001/003/005; Q-COMPAT |
| OBX-006 | V2-P1; V1-P3 | AC-006 |
| OBX-007 | V1-P2/P3; V2-P3; V5-P1/P2 | AC-003/017/018; Q-DUR |
| OBX-008 | F-P3; V3-P3 | AC-028 faceta trace; validación propia OTLP/namespaces/labels en F-P3 |
| OBX-009 | V4-P1/P2/P3; V2-P2 | AC-004/010/024/036 |
| OBX-010 | V4-P1/P2; F-P2 | AC-004/036; Q-COMPAT |
| OBX-011 | V1-P1/P2; N-P1 | AC-020; Q-LIGHT |
| OBX-012 | V2-P1/P2; VO/VC/VP packaging | Q-DEP: evaluación W4 cerrada/pins, control del requisito sin AC separado inventado |
| OBX-013 | VO-P1, VC-P1, VP-P1; V4-P3 | AC-012/013/025/026; Q-HONEST |
| OBX-014 | V2-P2/P4; V3; V4 | AC-008/009/010/021..036 según faceta, Q-VIS |
| OBX-015 | V2-P1/P2 | AC-002/009/011/020 |
| OBX-016 | V2-P1; F-P3; V5-P3 | AC-002/023 |
| OBX-017 | V1-P1; V2-P1 | AC-005/011; Q-LIGHT |
| OBX-018 | V1-P1/P2/P3; V2-P3/P4 | AC-003/005/011/017/020/031/032 |
| OBX-019 | N-P1 y VO/VC/VP-P2 | AC-012/020; Q-NATIVE |
| OBX-020 | VO/VC/VP-P1/P2; V4-P2 | AC-012/013/025/026; Q-HONEST |
| OBX-021 | F-P1; N-P1; V3-P3; V4-P2/P3 | AC-007/010/013/023/025/026/028 |
| OBX-022 | V3-P1/P3; VO-P1 | AC-014/027/028 |
| OBX-023 | V4-P3; V5-P2/P3 | AC-016/018/023/030 |
| OBX-024 | V3-P2/P3; VC/VP-P1 | AC-015/029 |
| OBX-025 | V5-P1; V2-P3 | AC-017/022/031/032; Q-DUR |
| OBX-026 | V5-P2 | AC-018 |
| OBX-027 | Todas las superficies productoras/persistidas/visuales afectadas, por Q-PRIV | AC-019/033; F-P1 y V5-P2/P3 |
| OBX-028 | V2-P1/P3; VO/VC/VP-P2 | AC-006/012/017; Q-DEP/Q-NATIVE, no matriz SO |

Trazabilidad PID para que A4 complete `PID → OBX/AC → historia final`: FR-024/025/040 → F,V1,V4; FR-026 y su delta → V1,V2,V5; FR-029 y su delta → VO,VC,VP,V3,V4; FR-045 → VO/VC/VP provenance,V4; FR-067 → V4; NFR-007 → Q-LIGHT/Q-COMPAT y cada integración; FR-072 → V4-P3,V5-P2. Deltas FR-NEW-1 → V1/V2/V5-P3; FR-NEW-2 → V2/V3/V4/Q-VIS; FR-NEW-3 → V3/V4; FR-NEW-4 → N-P1/V5-P2; NFR-NEW-1 → Q-PRIV/Q-DUR/Q-LIGHT/Q-DEP. No se aplican ahora al PID ni se convierten IDs provisionales en finales.

## 6. Checklist completo de 36 AC: prueba de producto, no solo referencia nominal

| AC-OBX | Caso(s) propuesto(s) que lo demuestran | Evidencia de aceptación pendiente |
|---|---|---|
| 001 | F-P2 | Concurrencia real en fixture, líneas íntegras + validate de traza terminada |
| 002 | V2-P1/P2, V5-P3 | Dos proyectos autoasociados, mismo work separado, consultas/filtros sobre una stack |
| 003 | V1-P2/P3, V2-P3 | Ledger/replay/cursor + commit durable y conteo único tras fallos/restart |
| 004 | V4-P1/P2 | Oráculos por población y comparación report/query, legacy vs extended explícitos |
| 005 | V1-P1 | Workflow completa offline/noDocker; status con fallo/backlog |
| 006 | V2-P1, V1-P3 | Bindings/listeners 127.0.0.1 y rechazo de destino ajeno/redirect |
| 007 | F-P1/P2, N-P1 | Validación actor/recorder/pending, invalid correlation seguro |
| 008 | Q-VIS en V2/V3/V4/V5 | Postimplementación A3 approve sobre UI real; ahora pendiente |
| 009 | V2-P2 | Provisioning limpio + seis vistas primera apertura + restart |
| 010 | V2-P2/P4, V3-P3, V4-P3 | Expected records/números por filtro y estado, dos proyectos/versiones, sin contenido |
| 011 | V1-P1, V2-P1 | Concurrent startup único, no wait, condición confirmada quieta entre sesiones/proyectos |
| 012 | N-P1 + VO/VC/VP-P1 y P2 | Contratos/missing/decline fixtures **y** run nativo autorizado propio por harness; pending_not_run |
| 013 | VO/VC/VP-P1 y caso numérico compartido | Fuente/counters/leaves/replay/late/coarse, oráculo sin doble suma |
| 014 | V3-P1, VO-P1 | Bytes vs consumo, snapshots scope, lifecycle evidenciado vs role switch |
| 015 | V3-P2, VC/VP-P1 | Oráculo counts/intervals/waits/retries/auxiliary y count_basis |
| 016 | V4-P3, V5-P2 | Runtime manifests/bindings vs consumer HEAD, legacy v1/v2/unknown intacto |
| 017 | V5-P1, V2-P3 | Older query, restart/removal conservan datos; storage failure no ack |
| 018 | V5-P2 | Import repeatable, counts/unknown/provenance, fuentes inmutadas y safe diagnostics |
| 019 | Q-PRIV aplicado F/V1/V2/VO/VC/VP/V3/V4/V5 | Marcadores ausentes en queue/persist/network/dashboard/error, no solo prompt keys |
| 020 | N-P1, V1-P1/P2/P3, VP-P2 | Diff/decline/preservation, helper boundaries, no daemon ni SLA realtime |
| 021 | V2-P2 | Resumen global y seis perspectivas provisionadas sin authoring/Explore |
| 022 | V5-P1, V2-P4 | Last30/zone, all history, filtros preservados y reset explicativo |
| 023 | V2-P1/P4, V4-P3, V5-P3 | Selectors expected records/dimensions; unavailable dimension explícita |
| 024 | V4-P1/P2, V3-P3 | Units/population/source/formula/n/N visibles; N0 null y escape>1 |
| 025 | Q-HONEST, V3-P3, V2-P4 | Orthogonal badges/reasons/zero-vs-missing, N desconocido no inventado |
| 026 | Q-HONEST, native P1s, V4-P2/P3 | Overlap/parents excluidos; coarse notice y no reparto por actor |
| 027 | V3-P1 | Paneles/units separados, método/scope visible, no suma snapshots como entry |
| 028 | F-P3, V3-P1/P3 | Tabla logical/physical con IDs evidenciados; unknown sin edges inferidos |
| 029 | V3-P2/P3 | Boundary/n válidos, open separado; no wall por suma ni calls por spans |
| 030 | V4-P2/P3, V5-P1 | Provenance, cohort/corrections, muestras/coverage, sin consumer HEAD/veredictos |
| 031 | V1-P1/P2, V2-P4, V3-P3 | Fechas/bases/scope visibles y refresh solo query, no SLA |
| 032 | V1-P1/P3, V2-P4, V5-P1 | Matriz estados diferenciada, error no no-data y storage no éxito |
| 033 | F-P1, V3-P3, Q-PRIV/Q-VIS | Actor/recorder en detalle; error y datos sin contenido |
| 034 | Q-VIS en recorridos V2/V3/V4/V5 | Inspección real teclado/foco/labels/tabla/contrast/targets; no deducir de Grafana nativo |
| 035 | Q-VIS en recorridos V2/V3/V4/V5 | Evidencia real de viewports/zoom/reflow/local-scroll, no matriz SO |
| 036 | V4-P1/P2/P3 | Proceso junto a consumo; handoff vs delivery; bases/clases/cohortes y equivalencia |

Cobertura **de planificación propuesta**: 28/28 OBX, 36/36 AC y 8/8 UC. UC-001 → V1/V2; UC-002 → V4; UC-003 → V1/V2-P3; UC-004 → V1; UC-005 → V2; UC-006 → V3/V4/native; UC-007 → V1-P1; UC-008 → V5-P2. Ninguno está validado por el mero mapa.

## 7. Preguntas concretas a A4 para cerrar juntos, no preguntas al stakeholder

1. **Durable receiver/store:** ¿qué decisión W4 implementa full-success 200 solo después de commit atómico de observaciones+dedup y permite el fault/restart/query de V2-P3? ¿Cómo se impedirá expiry por defaults? Backend no adoptado todavía; aportar evaluación/pins y contrato de consulta real antes de fijar historias.
2. **Binding y capture points:** concretar para cada harness cómo se registra PC invocation/work/actor/step antes del dispatch, qué cursor/IDs existen y cómo se resuelve late usage/mezcla PC/no-PC. Si una API no expone un campo, especificar la degradación fiel y source capability, no repartir valores. Este insumo no resuelve esos mecanismos técnicamente.
3. **Cortes e interfaces compartidas:** ¿F aporta resultado independiente o conviene F+V1? ¿Qué contratos consumen VO/VC/VP/V3/V4 y quién integra la primera apertura completa V2 sin historia artificial por capa? Confirmar mapa de facetas para que ningún corte prometa toda la UI futura.
4. **Query/metric equivalence:** concretar extended deterministic report y consultas compartidas con tipos/units/populations/cutoff/provenance; identificar en plan un expected-oracle check por fila del diccionario, no equivalencia tautológica del mismo código probado contra sí mismo.
5. **Entorno y evidencia futura:** identificar sandbox repo-local para stack/registry/HOME de prueba y cómo demostrar native hooks/extension discovery sin mutar configuración real. Si un ensayo representativo necesita acción nativa/paid/config no autorizada, mantenerlo pendiente y elevar la autorización por A1 cuando corresponda. No suponer que un fake HOME o event injection es una instalación nativa observada.
6. **Visual fit y revisión:** tras arquitectura/dependencias, A3 debe confirmar W4 fit sobre estas facetas y proponer cómo obtener evidencia real de 034/035 sin browser/E2E automático. Asignar quién la captura y quién valida; no adjudicar pruebas manuales al stakeholder sin acuerdo.

Son salidas técnicas/de planificación pendientes para A4, **no** nuevos blockers de producto ni criterios añadidos. Si el diseño no puede cumplir un requisito o propone rebajar alguno, volver a A2/A1 con evidencia/impacto antes de cerrar plan; no ocultarlo como deuda aceptada.

## 8. Límite de conformance, acuerdo final y handoff

- Estado actual de pruebas de esta contribución: **no ejecutadas**. Los ejemplos numéricos son oráculos sintéticos, no consumo de esta sesión.
- `fixtures_pass`, `contract_documented`, `stack_verified`, `native_observed` y `visual_review_approved` son evidencias distintas. Un resultado no promociona a otro.
- `AC-012` requiere, para **cada harness soportado cuya captura se anuncie**, mapping versionado y run observado autorizado. No vale pasar VO/VC/VP solo porque todos devuelven unavailable ni usar el cierre static/synthetic del PRD adapters como prueba.
- Que una fuente nativa real no dé una categoría permite unavailable/partial conforme al PRD; que **no se haya ejecutado** un ensayo requerido deja la verificación pendiente. Unsupported/declined/blocked es comportamiento degradado previsto, no waiver global del run ni de la implementación de integración.
- El plan debe identificar acciones/evidencias/autorizaciones necesarias para esos ensayos futuros y mantener pendiente el resultado hasta que ocurran. No crear un PASS, apoyo causal, cobertura total o aceptación de riesgo a partir de ausencia de evidencia.
- Si no hay autorización/entorno o aparece incompatibilidad que impide verificar una obligación, registrar `pending`/bloqueo de validación y elevar por A1. Solo el usuario puede decidir una modificación de alcance/aceptación de riesgo compatible con invariantes; nunca asumirla por presupuesto, continuación o deadline.
- El go-ahead W4.6 del plan no autoriza implícitamente instalación home/global, cambio de settings protegidos, inferencia pagada, browser/E2E o commits fuera de su alcance. Las restricciones actuales deben reflejarse en el plan de pruebas.
- La arquitectura, `standards_effective`, dependencia W4.2 y visual pre-review W4.3 son todavía inputs para el plan definitivo; este archivo no los da por cerrados.
- A4 devolverá divisiones e interfaces esenciales resueltas, `planning_version=2`, cases/expected/verification ejecutables, facetas cubiertas y refs de estándares/dependencias/UX; mantendrá requisitos dentro de cada historia y referenciará Q compartidos.
- **Confirmación PO final pendiente:** A2 revisará el plan y cada contenido definitivo identificado por `story_content_ref` antes de registrar `planning_agreement` con A4. Este insumo no se puede usar como `po_ref` de aprobación automática de contenido que A2 aún no leyó. Cambios del contenido requieren la confirmación correspondiente.
- A1 presentará arquitectura/plan y limitaciones reales tras freshness W4.6 antes de W5. W5/W6 usarán la raíz congelada pin comunicada, misma para todos los roles; ni este documento ni cambios live la sustituyen.

**Conclusión PO para A4:** propuesta de outcomes y aceptación completa para co-definir; no detecto necesidad de más información del stakeholder ni bloqueo de usuario en esta contribución. Siguen pendientes las respuestas técnicas anteriores, el encaje visual, los acuerdos de contenido y las autorizaciones/evidencias de ejecución futuras. Se ha escrito únicamente este artefacto operativo; progreso/telemetría del paso y enlace en el plan quedan a coordinación dentro de su alcance.
