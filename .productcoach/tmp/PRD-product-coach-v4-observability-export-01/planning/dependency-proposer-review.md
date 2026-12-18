# W4.2 — Proposer Engineer (A5)

## Atribución y alcance

- Work: `PRD-product-coach-v4-observability-export-01`; fecha: 2026-12-10.
- `base_actor_id=A5`, `overlay=proposer_engineer`, `execution_mode=subagent`,
  `independence=not_required`; contexto `ses_da4425682ffepUHHLtAlsePIyr`.
- Proyecto y fuentes W4:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Raíz futura W5/W6 comunicada como verificada, sin check/refresh en W4:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Conservar exactamente este tuple proyecto/work/runtime en los roles posteriores.
- Leídos AGENTS/SKILL, A5 y loads, overlay, evaluate-dependency/vote/feedback,
  W4, PRD READY completo, arquitectura completa, aporte PO y estándares efectivos
  válidos (61 reglas). El impedimento histórico de roles no se reabre.
- Continuación de la misma misión/primer intento, no una nueva ronda por el
  usage limit. Modelo heredado disponible `openai/gpt-6.1-sol`; solicitado
  `github-copilot/gpt-6.1-sol#medium`, profile `default`, tier `balanced`.
  No se verificó conformance nativa de selección por rol.
- Destinos autorizados: **este archivo y `dependency-proposer-vote.json`**,
  temporales bajo `.productcoach/tmp/<work>/planning/`, no fuentes de producto.
  Autorización adicional recibida: mis propios step_start/end mediante
  `tools/telemetry.py`. El span `w42-a5-proposer-ses_da4425682ffepUHHLtAlsePIyr-resumed`
  empieza al habilitarse ese registro; no reconstruye tiempos anteriores.
- Investigación: GET HTTP oficiales y lectura/hash de archives **en memoria**,
  usando stdlib. Sin instalar/importar/ejecutar código de paquetes, Docker,
  harness nativo, browser, cambios globales/config, código, commits o subagentes.

## Dictamen y conjunto exacto votado

**Voto A5: reject / FAIL; recomendación a A4: `continue-search` sobre el
conjunto original, no rechazo del PRD ni de la topología.**

Referencia votada: `dependency-proposal.md`, §2 A–F, SHA256
`3684435a49e0b65558a793d449961f2b123f58dfdae397f86b12401e6a29a118`,
con contrato de integración `architecture.md`, SHA256
`22b474d6203dbd5f31a8252e823f16a5789fde890ec7377cd66eee0f4c98870c`.
Incluye las tres imágenes, datasource, cinco distribuciones Python y
`@opencode/plugin@2.5.0`; hosts existentes no se convierten en SDK adoptados.
**No emito aprobación condicionada del paquete npm original ni voto de A4/A7.**

Dos cambios finitos impiden aceptar el original tal como está:

1. **B1 — cerrar la elección OpenCode:** el original todavía adopta un paquete
   npm de runtime con siete dependencias directas, sin cierre transitivo.
   La evidencia obtenida permite **eliminar esa adopción** mediante la interfaz
   nativa descrita abajo, sin UI peers ni nuevo resolver npm. A4 debe incorporar
   esa elección explícita al conjunto consolidado; no basta llamarlo
   «server-only» dejando el paquete/lock original.
2. **B2 — corregir binding Codex:** `architecture.md:701–709` presupone
   session/thread/agent en PostToolUse y deja por validar su wrapper. El tag
   elegido no entrega `thread_id` allí; Bash entrega string truncable, no el
   objeto Code Mode. La comprobación de recibo actualmente especificada solo
   fija proyecto/productor, no demuestra por sí sola el emisor nativo.
   Congelar las condiciones de aceptación/join/rechazo antes de prometer
   binding preciso; véase §Codex. No resolverlo recogiendo sesiones ajenas.

Seguridad/licencias/SBOM quedan bajo el voto propio de `qa_security`; no lo
suplanto ni lo doy por aprobado. Las pruebas Docker/import/native futuras no
son una carencia de definición que exija ejecutarlas en W4.

## Pins contrastados y lock inputs

Todas estas consultas devolvieron 200 el 2026-12-10. Las etiquetas concretas
coinciden con el original. Son candidatos estables, no alias/latest ni upgrades
del host. Metadatos de registry de imágenes **no** equivalen a bajar/verificar
capas, firma o SBOM.

| Imagen | Digest de índice observado en Docker Hub oficial |
|---|---|
| `grafana/grafana:13.4.0` | `sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2` |
| `postgres:18.7-bookworm` | `sha256:e742a2668255221388004f3a42b6150a2103f5054ab3a4a93ae9e4f01e551c35` |
| `python:3.14.11-slim-bookworm` | `sha256:b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7` |

Fuentes consultadas:
[Grafana tag](https://hub.docker.com/v2/repositories/grafana/grafana/tags/13.4.0),
[Postgres tag](https://hub.docker.com/v2/repositories/library/postgres/tags/18.7-bookworm),
[Python tag](https://hub.docker.com/v2/repositories/library/python/tags/3.14.11-slim-bookworm).
Índices incluyen Linux amd64 y arm64. Manifests hijos observados:

| Imagen | Linux amd64 | Linux arm64 |
|---|---|---|
| Grafana | `sha256:39ea0b320e028714b493a24fe8b3fc6223bbced72c3af22016fa485e74c0d2f5` | `sha256:29478ca8425f05ea44b0ddb1499d8fa856dcdbe272bf0ca2a225645d9436b1f9` |
| PostgreSQL | `sha256:e7213419f07ddec4185ba84d357ab644cf19c52e7ef95ac59ff37cb6c8e1c763` | `sha256:d7248351f1bd64a582662497b1a447f970d384fd386e095e44ef0b8170a69ed7` |
| Python | `sha256:8113e7fe6bf6713f1db2c837e440008dee31fa8455f28f7cc9b087044436edba` | `sha256:50cd40b67cca53cd2d1a860661893145a5e44e81d3beadcddb9577f0d28e69dc` |

[PostgreSQL 18.7](https://www.postgresql.org/docs/18/release-18-7.html)
es mantenimiento publicado 2026-11-12, no el major más reciente.
[Python 3.14.11](https://www.python.org/downloads/release/python-31411/)
es mantenimiento publicado 2026-12-08.
Las APIs de release consultadas para
[Grafana v13.4.0](https://api.github.com/repos/grafana/grafana/releases/tags/v13.4.0)
y [datasource v14.1.0](https://api.github.com/repos/grafana/grafana-postgresql-datasource/releases/tags/v14.1.0)
indican `draft=false, prerelease=false`.

### Datasource real y reproducible

[Catálogo oficial 14.1.0](https://grafana.com/api/plugins/grafana-postgresql-datasource/versions/14.1.0):
commit `d9af7e6f377b2fc002334b6a841d49c45c4b43d2`,
`grafanaDependency >=12.3.0-0`, sin plugins dependientes;
`signatureType=grafana`, `signedByOrg=grafana`, `verified=false`.
13.4.0 satisface el rango; no confundir firma declarada con verificación local.

- Linux amd64 SHA256:
  `7c1afcd550ba1887bd5de6d30674e3ce7ccd452c39639e2488db9a53b34d9d27`.
- Linux arm64 SHA256:
  `f5a207aa40b516b25ee07d0f15986eedf95949c98776b8f056ca9968b90a914f`.
- Descargas concretas: añadir `?os=linux&arch=amd64` o
  `?os=linux&arch=arm64` al endpoint de versión `/download`. No usar por
  accidente el paquete `any` o Darwin.

[Docs PostgreSQL](https://grafana.com/docs/grafana/latest/datasources/postgres/)
confirman driver PGX, SQL, tablas/time series/variables y PostgreSQL ≥9.0;
no hay datasource inventado. Confirman externalización desde 13.2 y updates
al reiniciar. [defaults.ini v13.4.0](https://github.com/grafana/grafana/blob/v13.4.0/conf/defaults.ini)
incluye `preinstall_disabled`, `preinstall_auto_update`, `preinstall_sync`,
reporting/update checks. Preempaquetar el plugin exacto en imagen derivada;
deshabilitar preinstall y auto-update, no solo el check visual. No solicitar
preinstall_sync de catálogo durante arranque normal. Registrar digest derivado
al construirlo en W5 autorizado; no inventarlo ahora.

### Cierre Python para Linux CPython 3.14 convencional

Consulté los JSON PyPI enlazados y descargué los wheels indicados a memoria:
**SHA256 calculado coincide con registry**, METADATA/WHEEL leídos, sin imports,
instalación, scripts o resolución ejecutada. Son entradas de lock completas
para este target, **no** un requirements.lock generado por package manager.

| Distribución / wheel | SHA256 contrastado |
|---|---|
| [gunicorn 27.0.1](https://pypi.org/pypi/gunicorn/27.0.1/json), `gunicorn-27.0.1-py3-none-any.whl` | `378b26b9a38adcf4592f28828233c1716acc55e833ea06bf48719782efaa0d10` |
| [psycopg 3.3.10](https://pypi.org/pypi/psycopg/3.3.10/json), `psycopg-3.3.10-py3-none-any.whl` | `a0c6910e905c0bf28ece8a5c6374ecacdb21c32938dc376090add4b59b433440` |
| [psycopg-binary 3.3.10](https://pypi.org/pypi/psycopg-binary/3.3.10/json), `psycopg_binary-3.3.10-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` | `0ab32f513244d792440112e7b3b43e75de9acfb04cd2c2b6e590aaafe6530e92` |
| mismo, `psycopg_binary-3.3.10-cp314-cp314-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl` | `e5760c06f67e009734b6c60dfe715ca5bc00779d9b9720cb272011de1837bed3` |
| [opentelemetry-proto 1.46.1](https://pypi.org/pypi/opentelemetry-proto/1.46.1/json), `opentelemetry_proto-1.46.1-py3-none-any.whl` | `434cad6e36f5a009a35805abb0feb3fd7a061a9ab43fcf8b33312d2a550b9793` |
| [protobuf 7.37.0](https://pypi.org/pypi/protobuf/7.37.0/json), `protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl` | `b711b8fea9ed92527a2239b1fc22b6f70a05ef1d58ff602d4698e35f10b271c7` |
| mismo, `protobuf-7.37.0-cp310-abi3-manylinux2014_aarch64.whl` | `368db08a4a6eacc7e49aef867bda17fb7c41cf1e96acab55dd199647717a5a9c` |

Resolución documental, no supuesto «pip pasó»:

- Todos declaran Python ≥3.10. Gunicorn tagged docs exigen ≥3.12; 3.14.11
  cumple ambas fuentes. No extras Gunicorn: **cero** dependencias obligatorias.
- `psycopg[binary]==3.3.10` implica exactamente `psycopg-binary==3.3.10`
  para CPython; typing-extensions solo Python<3.13, tzdata solo Windows.
  Sin pool/c/test/dev. Binary no tiene Requires-Dist.
- OTel requiere `protobuf>=5.0,<8.0`; protobuf 7.37.0 no requiere otro paquete.
  Total: **cinco distribuciones**, sin packaging/typing-extensions implícitos
  para este target. No compilador/sdist/apt-libpq necesario con binary.
- cp314/cp314 corresponde a CPython normal, no cp314t/PyPy; cp310-abi3 sirve
  al CPython posterior. Bookworm glibc satisface floors manylinux ≤2.28.
  No sustituir por Alpine/musl ni ampliar targets silenciosamente.
- Wheel OTel `logs_service_pb2.py` declara gencode Python **5.26.1** y
  descriptor embebido. No aplicar sin más la ventana V/V+1 de Java:
  [garantía específica Python](https://protobuf.dev/support/cross-version-runtime-guarantee/#python)
  soporta gencode ≥3.20 hasta al menos 8.x. No se detecta incompatibilidad
  documental con runtime 7.37.0.
- [Install docs tag Psycopg 3.3.10](https://github.com/psycopg/psycopg/blob/3.3.10/docs/basic/install.rst)
  documentan Python 3.10–3.15 y PostgreSQL 10–19. No usar la página mutable
  3.4.0.dev1 como prueba de ese tag.

En implementación: package manager genera/verifica el lock con hashes por
arquitectura, `only-binary` y sin extras nuevos; luego import/arranque/SQL en
contenedor autorizado. No editar manualmente un lock generado (STD-DEP-005).
Las dos arquitecturas son variantes de artefacto, no campaña de SO.

## OpenCode: resolver B1 sin arrastrar paquetes de UI

Se cargó la skill OpenCode y docs **V2** antes de investigar.
[npm 2.5.0](https://registry.npmjs.org/@opencode/plugin/2.5.0) confirma:

- Siete deps directas exactas del original y **todos los siete peers UI
  optional=true** (`vite`, `electron`, `solid-js`, OpenTUI core/solid,
  `@opencode/theme`, `vite-plugin-solid`). No son peers requeridos ocultos.
- El tarball 2.5.0 leído en memoria coincide con el SRI publicado
  `sha512-wU8OO4hwgK5KzGvE4jSmWZTsuIpjTN8QrD5GnU+U6l7OyGGG7jMrwUj9upY7riCsXKwQ09SZpi3OVdlmW0CmAg==`.
  No se verificaron firmas/SLSA. Optional UI peers no cierran los transitivos
  de effect/ai/client/schema/etc.; no declaro un npm lock resuelto.
- **Hecho, no semántica inventada:** `dist/promise/plugin.js` contiene
  `export function define(plugin) { return plugin; }`, igual a
  [source v2.5.0, líneas 69–76](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/plugin/src/promise/plugin.ts#L69-L76).
- [Loader tagged module.ts, líneas 97–109 y 184–201](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/core/src/plugin/module.ts#L97-L109)
  valida `default.id` y `default.setup` función (o `effect`); adapta Promise
  usando `PluginPromise.fromPromise`, sin brand que requiera ejecutar define.
- [Documentación V2 server, sección compatibilidad](https://opencode.ai/docs/build/plugins/server)
  dice expresamente que V2 lee `id` y `setup()`/`effect()` del default export.
  [Load local](https://opencode.ai/docs/build/plugins) admite directorios y
  entrypoints `.js`. No necesito una API privada ni replicar un SDK.

**Delta D1 propuesto:** plugin local ESM JavaScript, default `{id, setup}`,
únicamente parte servidor; usa el `ctx` entregado y JSON Schema literal para
su herramienta. Cero imports npm de runtime, cero deps/peers a instalar,
sin `package-lock.json` de terceros ni TUI/GUI. `package.json` propio solo si
se necesita declarar `type=module`/exports; no es una adopción npm.
No se requiere importar tipos para ejecutar; cualquier typecheck futuro que
instale herramientas vuelve a evaluarse, no queda aprobado por este delta.

La ruta host-resolved también existe en
[runtime.ts](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/plugin/src/runtime.ts)
y [runtime-modules.ts](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/plugin/src/runtime-modules.ts),
pero no la necesito como promesa portable para resolver D1.
Contrato versionado: host objetivo 2.5.0, feature-detect métodos/eventos y
degradar versiones no verificadas, nunca auto-upgrade del host. Registrar
cleanup/abort; scope por sesión PC, no por ubicación del plugin.

[token-usage.ts](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/schema/src/token-usage.ts)
y [usage.ts](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/core/src/session/usage.ts)
confirman bases disjuntas y ajuste por contextTokens/defaulted zero.
D1 no cambia accounting ni equivale a carga nativa observada.

## Codex: resultado y binding que falta fijar (B2)

Fuentes **rust-v0.175.0**, no main:

- [PostToolUse input schema](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/hooks/schema/generated/post-tool-use.command.input.schema.json):
  session_id, turn_id, tool_use_id, tool_name/input/response; agent_id/type
  opcionales; **no thread_id**.
- [Model-request schema](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/hooks/schema/generated/model-request.command.input.schema.json):
  thread_id separado de session_id, request_id identifica generación a través
  de retries/fallback; attempt_number/kind/turn_id; nullable Post token_usage.
- [hook_runtime.rs:399–423,1199–1227](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/hook_runtime.rs#L399-L423):
  PostToolUse recibe session_id compartido; solo ThreadSpawn añade agent_id
  igual al thread. Hosted workers pueden compartir root sin ese agent_id.
  [session.rs:686–694](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/session/session.rs#L686-L694)
  distingue expresamente ambas identidades.
- [tools/context.rs:521–546](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/core/src/tools/context.rs#L521-L546):
  Bash post response es **Value::String**, con truncation policy; no hay post
  payload mientras process_id sigue vivo o falta hook_command. El objeto
  `{exit_code,session_id,output,...}` pertenece a **Code Mode**, líneas 549–579,
  no a PostToolUse. No buscar JSON dentro de stdout arbitrario.
- [post_tool_use.rs:150–178,201–270](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/hooks/src/events/post_tool_use.rs#L150-L178):
  input del hook y output del hook son contratos distintos. El observador
  registra su side effect local y devuelve éxito vacío; no devuelve
  `pc_binding_receipt.v1` como supuesto output-control nativo ni
  updatedMCPToolOutput (no soportado). No añadir additionalContext.

**Delta D2 exigido a A4:** especificar fixture/contrato positivo de recibo
compacto, string completo que decodifica **un solo** JSON esperado, comprobado
contra ledger local y revisión aprobada, con identidad del tool call emisor y
consumo idempotente por contexto. Ni nombre `Bash` ni existencia de receipt
en el proyecto autentican por sí solos qué herramienta/contexto lo produjo.
Rechazar truncado, texto adicional, receipt ajeno/reutilizado en otro contexto,
remoto/ownership desconocido y múltiples receipts/bindings incompatibles.
No interpretar scripts de shell ni archivar sus argumentos/resultados.

Fijar observador PostToolUse **síncrono** cuando se requiera terminar el bind
antes del siguiente PreModelRequest. Hacer explícita la ruta de root y de
ThreadSpawn donde la identidad esté demostrada; no copiar session_id a
thread_id universalmente. Hosted/ambiguous/mixed scopes quedan coarse o
excluidos. Request-start snapshot se guarda por
`source_instance+thread_id+request_id+attempt_number`; uso tardío no toma
el rol actual ni retroatribuye la petición anterior al registro.

Esto no exige un Codex SDK ni hace inviable capturar uso nativo: el hook de
modelo sí trae counters/IDs. Exige resolver el registro PC y el join antes de
anunciar precisión. All-unavailable no es implementación ni PASS de AC-012.

## Copilot y helpers compartidos

[Extensions v2.0.11](https://github.com/microsoft/copilot-sdk/blob/v2.0.11/nodejs/docs/extensions.md)
confirma resolver host-injected, `joinSession()` foreground existente,
observador eager (sin sidecar demand-driven), shutdown acotado y sin instalar
SDK. No `CopilotClient`/createSession alternativo.
[Eventos tagged](https://github.com/microsoft/copilot-sdk/blob/v2.0.11/nodejs/src/generated/session-events.ts):
usage incluye accounting.sourceSessionId/sequence/usageId y request IDs
opcionales, pero no turnId; model.call_finished sí tiene turnId y duración
de dispatch lógico, no N llamadas HTTP. No model.call_started. ParentId es
cronología; occurredAt y timestamp de copia no son intercambiables.

El límite coarse explicitado en arquitectura es correcto: no join por cercanía,
ni convertir native agentId en actor PC, ni asignar consumo compartido a cada
work. Forwarded child y evento original usan identidad accounting de **origen**,
no solo ID nuevo en parent; checkpoints/parent totals son reconciliación,
no hojas extra ni recuperación de precisión perdida. Campos internos/
experimentales opcionales no se convierten en garantías del CLI instalado.

Helpers STD-STK-001 siguen stdlib. Recibo, bind y observe comparten selección
metadata-only antes de ledger/errores; leer raw stdin de hooks transitoriamente
no autoriza reenviar raw JSON. El helper no puede usar cwd/nombre de agente/
arrival time para decidir que toda una sesión es PC. Un recibo registra una
operación PC; no prueba retrospectivamente que el aggregate entero lo sea.

## Viabilidad finita de receiver y consulta

Mantener **tres servicios**, WSGI thin → PostgreSQL → Grafana, y las versiones
Python contrastadas. Framework-native/stdlib/primera parte ya evaluados antes
de añadir driver/servidor/bindings. No beneficio evidenciado de FastAPI/Flask/
ORM/Collector/SDK/tokenizer ni de reimplementar HTTP, PG wire o protobuf.

[Gunicorn 27.0.1 run](https://github.com/benoitc/gunicorn/blob/27.0.1/docs/content/run.md)
acepta WSGI callable sin framework.
[Deploy](https://github.com/benoitc/gunicorn/blob/27.0.1/docs/content/deploy.md)
advierte DoS por slow clients con sync directo sin proxy: header/body limits
no bastan contra trickle. A4/A7 deben cerrar worker/timeouts/conexiones bajo
amenaza loopback; no añadir silenciosamente cuarto proxy/extra ni afirmar
que gthread.timeout limita toda petición (docs dicen lo contrario).
Psycopg binary evita toolchain/libpq apt añadido, pero requiere revisión de
sus bibliotecas nativas. Conexiones creadas por worker, no compartidas por fork.

[OTLP](https://opentelemetry.io/docs/specs/otlp/) confirma el mapping hex/enums/
unknown envelope fields y 200 `{}` sin partialSuccess. El diseño conserva
atomicidad COMMIT+dedup en almacenamiento final, un requisito PC adicional.
Concretar también errores 4xx/5xx como JSON **google.rpc.Status** seguro
(puede emitirse perfil fijo `{"message":"<enum seguro>"}` con stdlib, sin
details), 413 para oversize y MIME correcto. No añadir
googleapis-common-protos implícitamente para details opcionales, ni responder
errores arbitrarios/tracebacks y llamarlo conformance OTLP general.

Consultas SELECT sobre pc_read, variables SQL escapadas, roles separados y
fsync/synchronous_commit constituyen una ruta real y verificable. Prueba futura:
commit/lost-ack/replay/restart/conflict y `/api/ds/query` con expected rows,
sin GPU ni Docker necesario **ahora** para decidir ese diseño.

## Seguridad visible y salida para A4

Licencias visibles: Grafana/datasource AGPL-3, Psycopg/binary LGPL-3.0-only,
Gunicorn MIT, OTel Apache-2.0, protobuf BSD-3-Clause, Python PSF, PostgreSQL
License; OpenCode MIT si se conservara el paquete. No establezco compatibilidad
de distribución por el mero carácter OSS.
En wheels binary observé libpq `.so.5.18`, libssl/libcrypto 3, Kerberos,
LDAP/SASL y otras `.so`; sus nombres no prueban patchlevels ni ausencia de CVEs.
Release notes Grafana/plugin/PG declaran fixes, no una revisión completa.
Remitir imágenes/catálogo/wheels exactos a A7; no esperar ni simular su voto.

**Cierre finito solicitado, sin nueva pregunta de producto:**

1. A4 consolida D1: `use-framework-native` para OpenCode local JS target2.5.0,
   elimina adopción/runtime npm y lock de ese paquete. Si decide conservarlo,
   necesita cierre transitivo real; el SRI y los peers opcionales no lo sustituyen.
2. A4 incorpora D2 con positivo/rechazos, mapping root/spawn/hosted y alcance
   PC-only demostrable. Mantener el coarse Copilot, no fabricar join.
3. Usa los hashes/markers anteriores para el set de cinco wheels y plugin,
   fija errores OTLP y política Gunicorn; A7 decide seguridad/licencias
   independientemente. Imagen derivada/import/SQL/native siguen pruebas W5/W6.
4. Presentar conjunto consolidado exacto y votos atribuibles a los participantes;
   mi rechazo aplica al original identificado, **no** aprueba automáticamente
   un conjunto futuro. No reabrir W2/W3 ni llamar al PRD no implementable por
   estas correcciones W4.2.

No cierro W4.2 del comité, W4.3/4.6 ni apruebo plan/historias. PO debe leer su
contenido final; W5 espera go-ahead. Captura observada por harness/API/provider
y revisión visual real siguen pendientes, distintas de esta evidencia documental.
