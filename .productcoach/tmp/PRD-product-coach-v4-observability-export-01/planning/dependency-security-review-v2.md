# W4.2 — QA-Security (A7), revisión delta v2

## 1. Identidad, integridad y alcance

- Work: `PRD-product-coach-v4-observability-export-01`.
- Proyecto/fuentes operativas W4: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Actor base `A7`, overlay `qa_security`, contexto `ses_da0f3a4afffecQMaQX9qXWUqsM`, `execution_mode=subagent`, `independence=not_required`; contexto separado de A4/A5, no validación formal W6.
- Modelo disponible de sesión `openai/gpt-6.1-sol`; solicitado `github-copilot/gpt-6.1-sol#medium`, perfil `default`, tier `balanced`, fuente `project`. Sin claim de conformance por rol.
- Fecha de lectura/comprobación: `2026-12-10`. Leídos íntegros `dependency-resolution-v2.md` (561 líneas) y `architecture.md` (1011 líneas). Las referencias siguientes son a esos contenidos exactos.
- Mismo loop: **iteración/revisión 2**, corrección del primer rechazo, no reset ni nueva ronda por reanudación. `dependency-security-review.md` y `dependency-security-vote.json` originales permanecen intactos.
- Destinos declarados antes de escribir: solo este archivo, `dependency-security-vote-v2.json` y telemetría propia. Sin producto, PRD/PID, configuración, snapshot, instalación, Docker, native/browser, commits ni otros agentes.
- Raíz futura W5/W6 conservada, no comprobada/refrescada para W4: `.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909` bajo este proyecto.

**Hashes recalculados y coincidentes con el handoff:**

| Objeto | SHA-256 |
|---|---|
| JSON normativo `candidate-set-v2`, resolución §2 | `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266` |
| `dependency-resolution-v2.md`, bytes completos | `c0f9e60ac4b6c438b0b38b983228bf94f0670fb611dfb66d565aaf702ab22e16` |
| `architecture.md`, bytes completos | `89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740` |

El hash del set se calculó parseando su único bloque JSON y serializando con `json.dumps(sort_keys=True,separators=(",",":"),ensure_ascii=False)`, UTF-8 sin newline final. El voto incluye **set + perfiles obligatorios completos + arquitectura**, no solo los tags base.

## 2. Resolución

**Voto A7: reject / FAIL a esta revisión exacta.** Recomendación propia a A4: `continue-search`; no dictamen del comité ni rechazo del PRD.

Los cuatro deltas principales están sustancialmente cerrados a nivel de diseño: perfil Grafana/APK, eliminación npm, issuer/join Codex y ocupación finita Gunicorn. El rechazo restante es **acotado al aislamiento local/origen de la publicación en el perfil `pc-http-auth-bounds-v2` (familia SEC-HTTP-04, OBX-006)**:

> La documentación primaria de Docker advierte que versiones del motor **anteriores a 28.0.0** permiten a vecinos del mismo segmento L2 alcanzar puertos publicados a localhost. V2 acepta un Docker existente sin piso/guard de seguridad equivalente y basa la comprobación en metadata de publicación `127.0.0.1`. Esa metadata no excluye el caso documentado ni modos de red que permiten direct routing.

No se ejecutó ni se afirma un exploit, escaneo o comprobación de la versión Docker del usuario. Es un hueco del contrato de compatibilidad que puede cerrarse **documentalmente en W4**, sin exigir instalación, upgrade, cambios de daemon/firewall ni pruebas W5 ejecutadas.

Cambio mínimo: incluir en la definición adoptada un gate fail-closed para motor/backend con aislamiento localhost documentado (por ejemplo Engine >=28.0.0, o backport/equivalente acreditado) y perfil de red efectivo compatible; host antiguo, versión/config desconocida o acceso directo no excluido → **sin arranque/exposición/envío a esa stack, fallback local**, sin auto-upgrade/reconfiguración. Mantener el challenge y ownership ya definidos. No tratar un MAC válido o un `HostIp` en inspect como sustituto de ese gate.

No hay bloqueo de licencia ni dependencia Python/plugin adicional que justifique rediseñar la topología. No solicito «cero CVEs», una campaña SO ni una nueva versión de Grafana. El voto no es approve condicionado al gate que falta.

## 3. Evidencia reutilizada y nueva

Se reutiliza explícitamente el ledger de evidencia del informe original para los **componentes no cambiados**: imágenes base/digests, datasource 14.1.0, cinco distribuciones receiver, siete wheels por variantes, cierre de markers, inspección native Psycopg, consultas OSV/PyPI, distinción SBOM/build/runtime y licencias.

No se repitió el scan masivo de SBOM/CVE ni se cambió su significado: hubo matches en el SBOM de fuente, no un runtime scan limpio. Las 31 dependencias JS identificadas en sourcemaps, 115 módulos Go de plugin y cinco distribuciones PyPI mantienen la evidencia limitada ya registrada; no se presenta una consulta nueva para ellos.

Trabajo nuevo permitido:

1. Recalcular hashes documentales/canonical set localmente.
2. GET y SHA-256 en memoria de los cuatro APK añadidos, lectura de `.PKGINFO` sin instalar/ejecutar.
3. GET de fuentes etiquetadas nuevas/relevantes para Jaeger, issuer MCP, full result, protocolo y worker timeout.
4. Leer documentación primaria Docker para evaluar la suficiencia de publicación/ownership, no para inspeccionar ni modificar el host.

No firmas APK verificadas, solver ejecutado, imagen derivada construida, paquetes importados, código descargado ejecutado ni conformance nativa observada. Un primer helper de lectura no localizó `.PKGINFO` por normalización del nombre; se corrigió esa lectura y luego se obtuvieron los cuatro metadatos. No fue una instalación o prueba fallida del producto.

## 4. Disposición de los hallazgos originales

### SEC-DEP-01 — Grafana/CVE/APK: cerrado para adopción del perfil definido

Resolución §3 y arquitectura §14 fijan la receta `pc-grafana-13.4.0-r2`:

- ID real **`jaeger`**, confirmado en documentación del tag 13.4.0 (`[plugin.jaeger]`, `preinstall_sync=jaeger`); no confundirlo con `grafana-jaeger-datasource` ni ID numérico del catálogo.
- Omitir paquetes/manifiestos de Jaeger de los paths efectivos, incluidas raíces bundled/preinstall; loader `disable_plugins=jaeger,grafana-assistant-app`; ningún datasource Jaeger. No claim de borrar bytes históricos de layers inferiores.
- Preinstall deshabilitado, listas vacías, auto-update y plugin-admin off, ausencia de `GF_INSTALL_PLUGINS` y allowances unsigned. Paquete PG exacto por arquitectura integrado en build aprobado, no fetching al arrancar.
- No secretos en URLs; analytics/update/plugin-update/Assistant/Cloud/Faro/exporters deshabilitados y claves/endpoints sin configurar.
- Inventarios efectivos antes/después, firma/hash/plugin ID/version y digest derivado son entregables W5 verificables; no se inventan ahora.

Esto elimina las precondiciones de CVE-2026-89048 y CVE-2026-111006 sin llamarlos fixes upstream; CVE-2026-88965 sí está corregido en 13.4.0. Reutilizada la evidencia primaria original.

**APK nuevos: los cuatro hashes calculados coinciden con §2.**

| Arquitectura / archivo | SHA-256 calculado |
|---|---|
| x86_64 `libssl3-3.5.10-r0.apk` | `f854b75592662f5cf4057386deda2af70b88cf24c688ab516c45bb08039534a4` |
| x86_64 `libcrypto3-3.5.10-r0.apk` | `4d83ddbbfb98473a7a203abcef0388a1ded210d9e08d9605cc3efb1f5904c817` |
| aarch64 `libssl3-3.5.10-r0.apk` | `48f49e5943321632c10d331fe6b27e4e5340df1573f5ee3a42fbe37b63311dc4` |
| aarch64 `libcrypto3-3.5.10-r0.apk` | `98038bb712e8e3e9c89e892760c509c4ae2f48a8052d5a5d10973b69c0379ee2` |

GET desde `https://dl-cdn.alpinelinux.org/alpine/v3.24/main/<arch>/<file>`. `.PKGINFO` confirma nombres, arquitectura y versión **3.5.10-r0**, origen `openssl`, commit de packaging `cfb6d6707229d0229667025f983ba271d3c02bec`, licencia Apache-2.0. libssl3 exige libcrypto3 **exactamente** 3.5.10-r0 y sonames musl/crypto ya esperados; libcrypto3 exige musl. La receta offline, con claves confiables del base, sin allow-untrusted ni floating upgrade y diff limitado a esos dos paquetes es concreta y acotada. Conflicto de solver/firma/inventario bloquea el build: no es permiso para cambiar closure.

No queda riesgo de adopción abierto por el OpenSSL Alpine 3.5.9-r0 original. Firma efectiva/install/inventario serán comprobaciones de realización, no requisitos de haber ejecutado W5 para aprobar W4.

### SEC-DEP-02 — OpenCode: cerrado

Resolución §5 y arquitectura §§4/7 eliminan `@opencode/plugin` como paquete instalado, imports npm runtime, peers, resolver, lock y herramientas ocultas de build/typecheck. Se conserva solo target de capacidad nativa 2.5.0 y ESM default `{id,setup}`, usando `ctx` del host.

El ledger anterior ya verificó docs V2 y `packages/core/src/plugin/module.ts` del tag, que acepta/adapta ese default sin brand de `define`. No hace falta investigar de nuevo el grafo npm eliminado. Feature detection/cleanup/degradación no actualizan el host ni convierten fixtures en native observed.

### SEC-TRUST-03 — Codex: cerrado al nivel de contrato soportado

Resolución §4 sustituye el supuesto Bash por una herramienta semántica PC-owned vía **stdio MCP local aprobado**, con protocolo fijo 2025-06-18 y stdlib. No es listener HTTP ni transport daemon, SDK instalado o nueva llamada de inferencia.

Contrastado independientemente en el tag `rust-v0.175.0`:

- `core/src/mcp_tool_call.rs:646–677,1526–1561,1640–1671`: el host crea `callId` y añade `threadId/sessionId` a request metadata, no a partir de argumentos de la herramienta; turn metadata queda en otro objeto, no sobrescribe esos IDs.
- `core/src/tools/context.rs:185–259`: el resultado MCP es `CallToolResult`, y `post_tool_use_response` serializa el resultado completo.
- `core/src/tools/handlers/mcp.rs:646–663`: `tool_use_id` procede de `invocation.call_id`.
- `rmcp-client/src/protocol_mode.rs:19–35`: Legacy ofrece 2025-06-18, no obliga a activar discovery moderno.

La fuente soporta el camino elegido, sin suponer thread_id en PostToolUse. Registro efectivo local/launch/revisión/epoch protegido + host IDs + resultado de herramienta cualificada + receipt issuer tuple constituyen la confianza, **no la mera existencia del recibo**. Modelo no elige los IDs nativos mediante argumentos.

V2 fija commit local antes de respuesta, ack síncrono/idempotente, rechazo de replay cruzado, `isError`, wrapper desconocido/truncado/texto extra/duplicados/locality desconocida o remota; root/spawn/hosted positivos con evidencia propia; next PreModelRequest por thread/request/attempt/turn, cierre de scope y uso tardío de snapshot. Bash/Code Mode/otros tools nunca se aceptan como binding. Falta de evidencia produce gap/exclusión del aggregate mixed, no reconstrucción de precisión.

El propio stdio/_meta no es autenticación criptográfica frente a procesos del mismo UID que controlen launch/hooks/ledger; v2 declara esa frontera correctamente. El set no promete native capture observado. Conformance del subconjunto MCP y run autorizado siguen W5/W6; no son defectos actuales de selección.

### SEC-HTTP-04 — worker/parser/DB: cerrado; origen/publicación sigue en §5

Arquitectura §14 especifica `sync`, 2 workers, 1 thread, timeout/graceful 5, backlog 8, keepalive 0; sin async/gthread/extras/proxy/reuse_port/HTTP2. El código etiquetado de Gunicorn confirma accept bloqueante, ausencia de heartbeat durante handle y arbiter que escala SIGABRT→SIGKILL por silencio. No se afirma deadline exacto 5s ni inmunidad a flood.

Están cerrados los límites preauth/header/body/encoded+decoded/gzip/lexical JSON/count, lectura incremental, CL fijo/sin TE, auth antes del cuerpo, sinks de error allowlist/core dumps off y roles/timeouts DB post-fork. El timeout del cliente incluye espera; no se confunde backlog nominal con límite exacto de residencia kernel. Fault/disconnect conserva incertidumbre y dedup; 200 solo tras COMMIT. Queda aceptada como diseño una política finita y degradable, no un claim de disponibilidad bajo ataque continuo.

## 5. Challenge, propiedad de endpoint y brecha restante

### Lo que sí cierra v2

Arquitectura 895–927 introduce Kproof/Kingest independientes, 256 bits y archivos privados; nonce fresco sin Authorization ni observaciones, HMAC-SHA256 de contexto canónico con domain separator, compare_digest, uso breve/único, Docker generation y lease durante challenge/send. No redirects ni proxy ambiental. Metadata pública health no autoriza envío.

**Correcto:** la prueba HMAC autentica posesión de Kproof y respuesta al nonce, **no el socket de la siguiente conexión**. No cifra, no es TLS ni channel binding y un relay puede retransmitir un challenge. La lease solo coordina lifecycle de PC; no es bloqueo del kernel frente a otros procesos. El contrato lo reconoce, requiere ownership además del MAC y deja fuera same-UID/Docker-admin con capacidad de leer claves/controlar la stack. No pido convertir esto en un protocolo criptográfico general.

La propiedad verificada debe ser real y actual, no «Docker describe el binding y por eso cualquier listener de ese puerto es nuestro». Para fake occupant inicial sin stack propia válida, wrong generation/nonce/MAC, restart, ownership desconocido o conflicto, el diseño **ya exige no enviar**, incluso con proof antiguo válido. Esta regla se conserva; no se aprueba un fallback que acepte un health/MAC aislado. Su realización debe probar fake listener, relay/cambio de generación y pérdida de ownership, sin false guarantee frente a carreras fuera de la frontera declarada.

### Lo que falta: guard de aislamiento de la plataforma host

Fuente nueva y decisiva: **Docker Engine, Port publishing and mapping**:

> “In releases older than 28.0.0, hosts within the same L2 segment … can reach ports published to localhost.”

La misma documentación explica NAT/PAT y casos `routed`, `nat-unprotected`, `allow-direct-routing`/trusted interfaces: publicación y ausencia de published DB port **no son prueba universal** de que no exista una ruta externa a puertos de contenedor. En particular, el problema <28 puede existir con `HostIp=127.0.0.1`, versión/hash/generation correctos y HMAC genuino. No requiere same-UID ni Docker-admin atacando la máquina: un vecino L2 basta en el caso advertido. No puede excluirse invocando la frontera single-local-user.

El perfil normativo de v2 no impone un backend seguro o guard equivalente. `host_capability_targets.docker_compose` dice solamente “existing approved host”, y los checks de arquitectura 901–905 verifican running state/generation/config/publication, no la salvedad de versión/routing. «No garantía contra local network interception» no autoriza exponer deliberadamente el servicio a una ruta no local: **OBX-006 sigue exigiendo local-loopback**.

**Cierre mínimo requerido, sin diseñar otra arquitectura:**

1. Seleccionar explícitamente un requisito de capacidad del motor/backend que excluya el defecto documentado: Engine >=28.0.0, o evidencia primaria de corrección/backport equivalente en el backend efectivo. Versión desconocida/antigua sin esa evidencia → stack no elegible para exposición/envío; conservar outbox/fallback y estado seguro. No instalar/actualizar Docker.
2. Fijar y verificar el perfil efectivo de red propiedad de la stack para que `routed`/`nat-unprotected`/direct-routing o forwarding incompatible no anulen el aislamiento. Si no puede establecerse dentro de permisos/presupuesto y contrato del host, no abrir/envíar ni cambiar su daemon/firewall/contexto para lograrlo. No basta una etiqueta o una IP declarada.
3. Incorporar el resultado al gate **antes** de autorizar start/exposición/drain, no solo al checklist posterior de release. Conservar proof+ownership+generation/lease y la negativa a cualquier fake/unknown occupant. Las pruebas reales de ese gate quedan W5/W6; basta cerrar ahora su contrato fail-closed.

Esto no impone un OS test matrix ni obliga al consumidor a actualizar su entorno: el comportamiento sin servicio ya existe en el PRD. Tampoco estoy afirmando que el Docker actual sea vulnerable: no se consultó su versión ni se ejecutó Docker.

## 6. Licencias, privacidad y preservación de confianza

Resolución §7 adopta la ruta cumplible del informe original: procesos independientes; AGPLv3 Grafana/plugin con Corresponding Source exacto, scripts/modificaciones e instrucciones equivalentes, no link genérico a main; §13 cuando corresponda a programa modificado; LGPLv3 y GPLv3 incorporada para Psycopg, notices/fuente y sustitución/rebuild/relink aplicable, sin prohibir debugging/reverse engineering.

El inventario legal incluye native libs, parche libpq y variantes RPM/OS, no se confía en auditwheel parcial como mapa completo. Los APK nuevos son Apache-2.0 y tienen origen/commit/version exactos observados. No hay incompatibilidad visible ni requisito de waiver; los bundles legales efectivos aún no están creados y deben cotejarse al distribuir.

No cambian los controles adecuados de allowlist antes de ledger/JSONL combinado/transporte, IDs opacos, no raw/errors/fingerprints, safe Status, OTLP canonical body estricto, DB read-only/roles separados, no host mounts/socket/privilege, fuentes PC-only y aggregates mixed excluidos, setup diff/consent/trust preservados, sin provider/config ajeno ni transport daemon. Los checks nuevos del perfil Docker tampoco deben convertirse en cambios globales. La brecha §5 no invalida esos cierres ni permite recortar privacidad.

## 7. Continuidad del rechazo y handoff

- Iteración 1: rechazo original por SEC-DEP-01/02/TRUST-03/HTTP-04, conservado con su hash y feedback; no se ha sobrescrito ni convertido en approve.
- Iteración 2: cierres confirmados arriba, con **único bloqueo restante de la familia HTTP/origen/publicación** en el perfil revisado y evidencia primaria nueva. No se renombran fallos para empezar otro loop.
- El voto lleva `prior_attempts` con referencia al feedback de iteración 1. Hay categoría `evidence_missing` y criterios compartidos con el rechazo anterior; **A1 debe consolidar repetición/escalación conforme al loop existente**, distinguiendo la evidencia Docker nueva de los subhallazgos ya cerrados. No iniciar automáticamente otra ronda ni presentar un user-risk-override como obtenido.
- Se necesita una revisión documental acotada de ese gate, no repetir scans ni W2/W3. A4 decide su propuesta; A1 coordina el retorno. No voto por A4/A5, no unanimity/committee adoption, W4.6 o historia aprobada.

Pruebas de packaging, firmas/solver/inventario, stack/listeners, auth/relay/ownership, privacidad, durability/SQL, MCP/native observed y UI real siguen pendientes en sus fases autorizadas. Su ausencia **no** es la razón de este rechazo; falta el contrato actual de compatibilidad/aislamiento seguro.

## 8. Fuentes verificadas para este delta

- Artefactos locales exactos y contratos: `dependency-resolution-v2.md` §§2–8 y `architecture.md` completo, particularmente §§13–14; hashes en §1.
- Ledger reutilizado: `dependency-security-review.md` §§2–7/9, `dependency-security-vote.json` iteración 1; `dependency-proposer-review.md` referido por resolución para wheels no cambiados.
- Cuatro APK: `https://dl-cdn.alpinelinux.org/alpine/v3.24/main/{x86_64,aarch64}/{libssl3,libcrypto3}-3.5.10-r0.apk`, cuatro GET de URLs concretas; hash y `.PKGINFO` leídos en memoria.
- https://raw.githubusercontent.com/grafana/grafana/v13.4.0/docs/sources/datasources/jaeger/_index.md
- https://raw.githubusercontent.com/openai/codex/rust-v0.175.0/codex-rs/core/src/mcp_tool_call.rs
- https://raw.githubusercontent.com/openai/codex/rust-v0.175.0/codex-rs/core/src/tools/context.rs
- https://raw.githubusercontent.com/openai/codex/rust-v0.175.0/codex-rs/core/src/tools/handlers/mcp.rs
- https://raw.githubusercontent.com/openai/codex/rust-v0.175.0/codex-rs/rmcp-client/src/protocol_mode.rs
- https://raw.githubusercontent.com/benoitc/gunicorn/27.0.1/gunicorn/workers/sync.py
- https://raw.githubusercontent.com/benoitc/gunicorn/27.0.1/gunicorn/arbiter.py
- https://raw.githubusercontent.com/benoitc/gunicorn/27.0.1/gunicorn/config.py (`Timeout`)
- **https://docs.docker.com/engine/network/port-publishing/**, warning Engine <28.0.0 y secciones Direct routing / Gateway modes. Documentación leída, ninguna instrucción de configuración ejecutada.

## 9. Telemetría propia

Inicio registrado con timestamp asignado actualmente, no reconstruido: evento `0e5e64995757423f88e4681bbad14144`, span `w4-2-a7-security-v2-ses_da0f3a4afffecQMaQX9qXWUqsM`, iteración 2 del mismo work/actor/contexto, `independence=not_required`. Cierre registrado sin errores: `a692de87875546219771668f7865ff37`, `outcome=completed`, `token_usage_source=unavailable`, sin conteos; completed describe la revisión, no adopción ni implementación.

Validación local del voto: JSON parseable, item con campos de vote.v1, feedback con claves/enums requeridos y prior_attempts de iteración 1, sin claves schema anidadas; los tres hashes siguen coincidiendo tras persistir los outputs. No se fabricó registro completo de comité.
