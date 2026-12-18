# W4.2 — Proposer Engineer (A5), revisión delta v2

## Alcance, identidad y resultado

- Work: `PRD-product-coach-v4-observability-export-01`; fecha 2026-12-10.
- `base_actor_id=A5`, overlay `proposer_engineer`, contexto
  `ses_da4425682ffepUHHLtAlsePIyr`, ejecución `subagent`,
  independencia `not_required`. Iteración **2 del mismo loop original**.
- Proyecto/fuentes W4:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Raíz futura W5/W6 conservada, no comprobada/refrescada por esta revisión:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
- Escrituras autorizadas: **este archivo, `dependency-proposer-vote-v2.json`
  y mi telemetry W4.2**. Son artefactos operativos, no código/config/PRD.
  Voto/review originales intactos; la subsanación formal no fue otro intento.
- Modelo solicitado `github-copilot/gpt-6.1-sol#medium`, disponible heredado
  `openai/gpt-6.1-sol`, profile `default`, tier `balanced`, source `project`.
  Sin conformance nativa de selección por rol ni counters disponibles.
- Leídos completos resolución v2 (561 líneas) y arquitectura (1011).
  Se reutiliza evidencia primaria de pins/wheels/contabilidad de iteración 1.
  Investigación nueva: GET de fuentes Codex/Gunicorn tagged, docs oficiales MCP
  y metadatos APKINDEX del **delta** SSL. Sin repetir scans/pins sin cambios,
  instalar/ejecutar paquetes, Docker, native/browser, agentes o commits.

**Voto A5: approve / PASS sobre el conjunto v2 y todos sus perfiles obligatorios,
no sobre las imágenes sin modificar ni sobre el plan. B1 y B2 resueltos.**
Es aprobación técnica individual; no representa seguridad/legal de A7,
unanimidad del comité, W4.6 o captura observada.

### Identidad exacta recalculada

| Objeto revisado | SHA256 |
|---|---|
| JSON canónico §2 de `dependency-resolution-v2.md`, regla sort_keys/separadores/UTF-8 sin newline | `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266` |
| `dependency-resolution-v2.md` completo | `c0f9e60ac4b6c438b0b38b983228bf94f0670fb611dfb66d565aaf702ab22e16` |
| `architecture.md` completo | `89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740` |

El voto incluye linux/amd64 y linux/arm64; mismas tres imágenes base, PG
datasource14.1.0 y cinco distribuciones Python por target. Añade solamente
los APKs libssl3/libcrypto3 **3.5.10-r0** fijados en §2, elimina npm runtime
y adopta los perfiles D1, D2, Grafana r2, HTTP/auth, licencia/procesos separados
y contratos A3 incorporados. No autoriza ampliar protocolo, dependencias,
arquitecturas ni upgrades de hosts.

## B1/D1 — cerrado, opción nativa realmente seleccionada

Resolución §5 y arquitectura §4/7 eliminan `@opencode/plugin`, sus dependencias,
peers y package-lock: JS ESM local default `{id, setup}`, `ctx` entregado por
host2.5.0, JSON Schema literal y cleanup/abort. El package.json opcional es
metadata propia, no una dependencia oculta.

Se reutilizan los hechos verificados en iteración1: docs V2 default-export,
`plugin.ts:69–76` define identidad y loader `module.ts:97–109,184–201`.
No reaparece la propuesta «server-only» con un npm closure sin resolver.
Feature detection/degradación es parte del contrato escogido; no requiere
actualizar OpenCode ni instalar types/build tools. **B1 cerrado**, no pendiente
de resolver npm en W5.

## B2/D2 — cerrado mediante emisor MCP nativo, no output shell

Contrasté directamente los siguientes archivos de **rust-v0.175.0**:

1. [core/src/mcp_tool_call.rs:646–677,1526–1560,1640–1671](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/mcp_tool_call.rs#L646-L677)
   construye `callId` desde call_id real e inserta thread/session desde objetos
   de ejecución. Los argumentos seleccionados por el modelo son otro valor.
   No se extrae identidad de un nombre de actor, cwd o argumento.
2. [rmcp-client/src/rmcp_client.rs:1225–1306](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/rmcp-client/src/rmcp_client.rs#L1225-L1306)
   conserva argumentos separados y transmite metadata por RequestMetaObject/
   PeerRequestOptions en Legacy. El sender lee metadata MCP de la petición
   (`params._meta`), **no `arguments._meta` ni una clave inventada del body
   semántico**. Descartar en memoria los demás campos de metadata del host.
   Corroborado en el SDK interno del host, commit fijado por su Cargo.lock
   `b11a40d889e022087d7f2b8cd23aa28e19ceaf5b`:
   [service.rs:877–882](https://github.com/modelcontextprotocol/rust-sdk/blob/b11a40d889e022087d7f2b8cd23aa28e19ceaf5b/crates/rmcp/src/service.rs#L877-L882)
   y CallToolRequestParams en model.rs. Es lectura de implementación del host,
   **no** adopción/instalación de Rust SDK.
3. [protocol/src/mcp.rs:273–287](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/protocol/src/mcp.rs#L273-L287)
   define CallToolResult camelCase con content, structuredContent, isError y
   `_meta` opcional. [tools/context.rs:185–259](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/tools/context.rs#L185-L259)
   serializa **el resultado completo** para PostToolUse, no el texto truncado
   que prepara para el modelo. `_meta` de respuesta se conserva si existe,
   pero **no autentica al caller**; el recibo elegido va en structuredContent.
   No confundir request `_meta`, result `_meta` y hook-control output.
4. [tools/handlers/mcp.rs:155–172,646–663](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/tools/handlers/mcp.rs#L646-L663)
   usa nombre MCP cualificado resuelto por host y tool_use_id=invocation.call_id.
   [tools/registry.rs:1095–1125,1267–1282](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/tools/registry.rs#L1095-L1125)
   espera PostToolUse; el perfil exige hook síncrono, no async.
5. Se conserva el schema ya comprobado: PostToolUse **no thread_id**,
   model hooks sí thread/session/request/attempt. La v2 resuelve thread desde
   tuple emisor+recibo en ledger, no desde session_id ni agent_id universal.

La secuencia concreta de §4 ahora satisface el feedback original:
registro local aprobado+revisión/epoch → metadata nativa → ambos commits
reconciliados por ID semántico estable → CallToolResult propio completo →
ack síncrono del recibo+issuer → snapshot de la siguiente petición.
No se declara atomicidad ficticia entre JSONL y SQLite.

Hay positivos definidos para root y ThreadSpawn. Hosted solo obtiene precisión
con **su mismo canal local aprobado y thread nativo real**, sin fabricar parent.
Rechazos incluyen Bash/Code Mode, truncado/texto extra/JSON duplicado,
isError, receipt cruzado, registro remoto/ajeno, epoch ambiguo y concurrencia
incompatible. El flag remoto falso no sustituye prueba de lanzamiento local.
El uso tardío conserva snapshot; dispatch anterior al bind es gap; otro turn
necesita nueva evidencia y el scope mixto no dona aggregate a PC.
Esto cierra B2 a nivel de diseño con ruta positiva implementable, no
«todos unavailable» ni precisión condicionada a encontrar otra API.

### Gate del protocolo conocido frente a glue acotado

[Codex MCP oficial](https://developers.openai.com/codex/mcp.md) documenta
command/args stdio y `.codex/config.toml` solo en proyecto trusted.
[protocol_mode.rs:19–44](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/rmcp-client/src/protocol_mode.rs#L19-L44)
confirma Legacy2025-06-18; no se adopta discovery2026 ni se cambian features.

Contrasté especificación **2025-06-18**:
[stdio](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports),
[lifecycle](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle)
y [tools/results](https://modelcontextprotocol.io/specification/2025-06-18/server/tools).
El perfil único initialize/initialized, ping, tools/list y tools/call puede
implementarse finitamente con stdlib: líneas UTF-8/JSON-RPC, límites64KiB/depth16,
un tool fijo, output≤4KiB y receipt≤2KiB, stdout solo protocolo.
La capabilities negociada anuncia tools únicamente; no resources/prompts/
sampling/OAuth/HTTP/SDK general. Notifications no reciben respuestas JSON-RPC;
errores de requests son seguros; EOF/shutdown no activa transporte en background.

`content=[]` más structuredContent es representable en el tipo real elegido;
el TextContent adicional es un **SHOULD de compatibilidad**, no requisito para
que ese PostToolUse lea structuredContent. No se busca receipt en prose.
Fixtures de handshake/version/notifications/errores y resultados verifican
esta interfaz, no certifican un framework MCP general.

La evaluación no omite que MCP es protocolo conocido: primero se seleccionan
transporte/trust/hooks del host; se limita el código propio al despacho fijo
y semántica PC. No queda una librería commodity imprescindible sin seleccionar.
Si se necesita ampliar a SDK/transporte/capabilities genéricas, es cambio del
conjunto y exige reevaluación; **no** fallback silencioso aprobado aquí.

## Políticas nuevas aceptadas, sin otra dependencia implícita

- **Gunicorn:** source27.0.1
  [sync.py](https://github.com/benoitc/gunicorn/blob/27.0.1/gunicorn/workers/sync.py)
  notifica antes de accept/wait y bloquea procesando el cliente, cierra conexión;
  [arbiter.py:603–622](https://github.com/benoitc/gunicorn/blob/27.0.1/gunicorn/arbiter.py#L603-L622)
  mata worker silencioso SIGABRT→SIGKILL. Sync2/threads1/timeout5/backlog8,
  parser/cuerpo/JSON/DB acotados de arquitectura§14 son mitigación seleccionada
  de ocupación preauth/trickle, no un supuesto timeout total de gthread.
  No se exige proxy extra; no SLA exacto5s ni inmunidad a flood local continuo.
  Trabajo offline/replay acotado cubre indisponibilidad sin bloquear workflow.
- **OTLP:** errores WSGI `google.rpc.Status` JSON fijo seguro, 413 oversize,
  sin details/common-protos; parser/kill puede desconectar, nunca dar falso ack.
  200{} solo tras COMMIT atómico. No nueva implementación HTTP/PG/protobuf.
- **Autenticación:** nonce sin secreto/metadata → HMAC Kproof independiente →
  propiedad Docker/container-generation/config/publicación verificada y lease →
  POST con Kingest. Los IDs públicos de health ya no autorizan envío.
  Proxies/redirects, proof viejo o ownership desconocido bloquean send.
  La limitación sin channel binding está descrita; no se llama TLS ni protección
  contra same-UID/Docker-admin que controla claves. Es el threat boundary local
  explícito, no una autorización de enviar tras mero health.
- **Delta SSL/Grafana:** comprobé ambos APKINDEX oficiales
  [x86_64](https://dl-cdn.alpinelinux.org/alpine/v3.24/main/x86_64/APKINDEX.tar.gz) /
  [aarch64](https://dl-cdn.alpinelinux.org/alpine/v3.24/main/aarch64/APKINDEX.tar.gz)
  en memoria: libssl3=3.5.10-r0 requiere libcrypto3 exacto y sonames existentes;
  libcrypto3 solo musl; conservan libssl.so.3/libcrypto.so.3, licencia Apache2.
  No deriva de ello una firma/scan verificado. Perfil r2 fija hashes de los
  cuatro APKs, instalación local offline firmada y diff de exactamente dos
  paquetes; solver discrepante detiene packaging, no abre upgrade general.
  Jaeger real ID `jaeger` queda fuera de carga efectiva, preinstall/admin off,
  PG exacto preempaquetado. No se vota el Grafana base sin estas mitigaciones.
- **Licencia/distribución:** el objeto votado incorpora fuente/notices/build
  scripts AGPL y reemplazo/rebuild LGPL/GPL, procesos independientes e inventario
  nativo de resolución§7. No se presume OSS permisivo ni root EULA. A7 emite
  su juicio legal/security separado; esta contribución no reproduce su voto
  ni repite sus scans.
- **Copilot/helpers:** límites coarse/accounting-origin permanecen sin cambio,
  ningún SDK/sesión sustitutiva ni join temporal; helpers tools siguen stdlib.
- **UX:** arquitectura§15 incorpora A3; pins/packaging y D1/D2 no añaden UI.
  No abro otro pre-gate. Las verificaciones manuales reales siguen en su fase.

## Handoff y evidencia que ejecutará W5/W6

No quedan cambios de definición requeridos por A5 para adoptar **esta revisión
exacta**. Lo siguiente es realizar/comprobar controles ya definidos, no suplir
dependencias/API o mitigaciones desconocidas:

1. Package manager locks/hash/signature/solver/inventario/imagen derivada y
   source bundle; cualquier mismatch vuelve al gate, no cambia pins a escondidas.
2. Fixtures MCP/receipts/order/replay/root-spawn-hosted/mixed y discovery/
   cleanup de OpenCode; después runs nativos autorizados por combinación real.
3. Trickle/header/preauth/kill, challenge fake-listener/replay/generation,
   privacidad y COMMIT/lost-ack/restart más SQL real `/api/ds/query`.
4. A8 code review, A7 validación fresca y A3 revisión visual real separadas.

La decisión técnica aquí es nueva aprobación **iteration2** del delta corregido;
no reescribe el reject1 ni cuenta la corrección formal como rechazo. A4 debe
consolidar votos reales; A2/A4 todavía acuerdan historias y A1 recoge W4.6.
No instalé ni ejecuté esas pruebas y no afirmo native/stack/visual conformance.
