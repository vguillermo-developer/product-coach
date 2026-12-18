# Dependency security review — QA-Security Engineer (A7 / qa_security)

## Control y resolución

- Work: `PRD-product-coach-v4-observability-export-01`; Dependency evaluation (`W4.2`), modo `plan`.
- Proyecto y fuente operativa live: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- `base_actor_id=A7`, `overlay=qa_security`, `context_id=ses_da0f3a4afffecQMaQX9qXWUqsM`, `execution_mode=subagent`, `independence=not_required`.
- Contexto nuevo separado de productores A4 `ses_da4531ed9ffesQXmSRjU7NBLNr` y proposer_engineer `ses_da4425682ffepUHHLtAlsePIyr`. Esa separación no se presenta como independencia formal exigida por W4.2 ni como validación W6.
- Investigación HTTP y lectura estática: **2026-12-10**. Modelo de sesión identificado por el harness: `openai/gpt-6.1-sol`; solicitado comunicado: `github-copilot/gpt-6.1-sol#medium`, perfil `default`, tier `balanced`, fuente `project`. No afirmo conformance de selección por rol.
- Autoridad: PRD READY `docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md`, particularmente OBX-006/012/019/027/028 y contrato de líneas 554–800. Leídos `architecture.md`, `dependency-proposal.md`, `standards-effective.json` (`valid=true`) y `product-acceptance-input.md`.
- Candidato revisado: `planning/dependency-proposal.md`, SHA-256 **`3684435a49e0b65558a793d449961f2b123f58dfdae397f86b12401e6a29a118`**. El voto se refiere a este contenido, no a futuros cambios del proposer.
- Destinos declarados antes de escribir: únicamente este informe, `dependency-security-vote.json` y la telemetría propia posteriormente autorizada. No modifiqué producto, PRD/PID, configuración, snapshot, progreso ni votos ajenos.

**Voto: reject / FAIL al set tal como está propuesto.** No es rechazo de la topología ni del PRD. Hay dos cierres de dependencias finitos de W4.2: definir la mitigación completa del empaquetado Grafana y resolver/eliminar la adopción npm independiente de OpenCode. El input A5 posterior añade dos contratos de seguridad de arquitectura que deben quedar cerrados en la resolución, §9: issuer trust Codex y slow clients Gunicorn. No solicito pruebas W5 ejecutadas para aprobar W4; una revisión de propuesta con contratos concretos y evidencia primaria puede cerrar estos puntos.

No hay incompatibilidad visible de licencia que requiera por sí misma permiso del stakeholder. Los controles de privacidad, aislamiento y setup son adecuados como diseño, con las precisiones de §6. No se ha encontrado una razón para reemplazar PostgreSQL, añadir Collector/ORM/SDK/tokenizer, actualizar hosts ni cambiar el PRD.

## 1. Método y límites de evidencia

Se hicieron GET de documentación, fuentes etiquetadas, registros PyPI/npm, manifiestos/configs OCI y SBOM; POST a OSV exclusivamente de consulta. Se inspeccionaron en memoria ZIP de wheels y pequeños layers de imagen para metadatos/archivos, sin extraerlos al disco, importar librerías descargadas, cargar bibliotecas nativas, ejecutar sus binarios ni iniciar Docker.

- **Observado:** coincidencia de metadatos oficiales, releases estables, digests de manifiestos; hashes calculados de los dos wheels Psycopg; SBOM y cadenas estáticas de versión; consultas de avisos.
- **No observado:** firma criptográfica de imagen/plugin/npm verificada, resolver/install/import, escaneo de filesystem completo de imagen derivada, análisis de símbolos/callgraph compilado, explotación o pruebas nativas/Grafana/Compose/browser.
- Un hash recibido del mismo registro no prueba por sí solo autenticidad; la procedencia consistente por HTTPS y repositorio oficial proporciona evidencia de origen, no una certificación universal.
- SBOM de fuente, lockfile, dependencias de desarrollo y código efectivamente servido son poblaciones diferentes. No convierto cada resultado OSV de un monorepo en vulnerabilidad del runtime.
- La ausencia de avisos consultados es evidencia limitada; no se declara «sin vulnerabilidades». La falta de un scanner instalado tampoco constituye automáticamente un bloqueo W4.

## 2. Origen, estabilidad, pins y cierre de paquetes

| Componente exacto | Comprobación propia y conclusión |
|---|---|
| `grafana/grafana:13.4.0` | Release oficial `v13.4.0`, `prerelease=false`, publicada 2026-12-08. Registro e índice coinciden con `sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2`. OSS, no Enterprise. La imagen no congela por sí sola el catálogo de plugins. Ver §3. |
| `grafana-postgresql-datasource@14.1.0` | Release estable 2026-12-08; catálogo activo, `signatureType=grafana`, `signedByOrg=grafana`, commit `d9af7e6f377b2fc002334b6a841d49c45c4b43d2`; `verified=false` sigue siendo false. `grafanaDependency >=12.3.0-0` admite 13.4.0 estable. |
| `postgres:18.7-bookworm` | Registro/índice coinciden con `sha256:e742a2668255221388004f3a42b6150a2103f5054ab3a4a93ae9e4f01e551c35`. Config identifica `PG_VERSION=18.7-1.pgdg12+5`, `PGDATA=/var/lib/postgresql/18/docker`, volumen `/var/lib/postgresql`. Rama mantenida; no se exige saltar al major 19. |
| `python:3.14.11-slim-bookworm` | Registro/índice coinciden con `sha256:b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7`. Config identifica Python 3.14.11. Base de receiver, no instalación host. |
| `gunicorn==27.0.1` | PyPI no yanked; Python >=3.10; dependencias Requires-Dist únicamente para extras no seleccionados. No instalar gevent/http2/fast/testing. MIT. |
| `psycopg==3.3.10`, `psycopg-binary==3.3.10` | PyPI no yanked, Python >=3.10. Con CPython 3.14 Linux no se seleccionan `typing-extensions` condicionado a Python<3.13 ni `tzdata` de Windows. `binary` incorpora exactamente la segunda distribución; sin pool/c/test/dev. Ver §4. |
| `opentelemetry-proto==1.46.1`, `protobuf==7.37.0` | PyPI no yanked; >=3.10. Closure Python: proto requiere `protobuf>=5,<8`, satisfecho; protobuf no declara runtime Requires-Dist adicional. Apache-2.0 y BSD-3-Clause respectivamente. No es adopción de OTel SDK/Collector. |
| `@opencode/plugin@2.5.0` como **nuevo paquete runtime** | Origen npm/MIT y release estable oficiales confirmados. Los siete peers UI/Vite/Electron/OpenTUI son **optional**, no dependencias obligatorias de servidor. Sin embargo los siete dependencies normales sí existen: `effect`, `@opencode/ai`, `@opencode/util`, `@ai-sdk/provider`, `@opencode/client`, `@opencode/schema`, `@opencode/protocol`. No hay lock runtime completo revisado del nuevo paquete. Fuente etiquetada permite eliminar esa instalación, §5. |
| Docker/Compose, Codex 0.175.0, Copilot CLI 1.0.124 / API referencia 2.0.11 | Herramientas host **existentes**, no nuevas dependencias redistribuidas ni órdenes de upgrade. APIs de releases Codex/Copilot/SDK confirman `prerelease=false`. Versión realmente instalada/injectada sigue por observar. API experimental de Copilot es riesgo de compatibilidad que requiere feature detection/degradación, no permiso para adoptar SDK prerelease o instalar otro host. |

Plugin hashes oficiales Linux: amd64 `7c1afcd550ba1887bd5de6d30674e3ce7ccd452c39639e2488db9a53b34d9d27`; arm64 `f5a207aa40b516b25ee07d0f15986eedf95949c98776b8f056ca9968b90a914f`. No descargué/verifiqué esos ZIP ni su firma. La verificación del paquete concreto es un paso W5 de packaging, no un PASS ya obtenido.

Manifiestos de plataforma observados, para mantener trazabilidad sin imponer matriz SO:

| Imagen | linux/amd64 | linux/arm64 |
|---|---|---|
| Grafana | `sha256:39ea0b320e028714b493a24fe8b3fc6223bbced72c3af22016fa485e74c0d2f5` | `sha256:29478ca8425f05ea44b0ddb1499d8fa856dcdbe272bf0ca2a225645d9436b1f9` |
| PostgreSQL | `sha256:e7213419f07ddec4185ba84d357ab644cf19c52e7ef95ac59ff37cb6c8e1c763` | `sha256:d7248351f1bd64a582662497b1a447f970d384fd386e095e44ef0b8170a69ed7` |
| Python | `sha256:8113e7fe6bf6713f1db2c837e440008dee31fa8455f28f7cc9b087044436edba` | `sha256:50cd40b67cca53cd2d1a860661893145a5e44e81d3beadcddb9577f0d28e69dc` |

## 3. Grafana: CVEs, autoactualización y composición real

### Avisos primarios actuales

1. **CVE-2026-88965**, high 7.4: el advisory oficial sí está disponible, HTTP 200. Rango corregido incluye **>=13.4.0**. Escalación por signup/invitaciones pendientes; signup deshabilitado no está afectado. Se cierra la incertidumbre de la propuesta sobre esta URL; 13.4.0 no requiere delta por este CVE.
2. **CVE-2026-89048**, Jaeger path traversal: advisory indica expresamente que **13.2+ sigue afectado y no existe aún plugin corregido**. Requiere datasource Jaeger configurado; no es un defecto del plugin PostgreSQL. La topología PC no necesita Jaeger. Mitigación válida de diseño: no instalar/cargar/provisionar Jaeger y no permitir incorporarlo mediante catálogo. Loopback por sí solo no es la mitigación.
3. **CVE-2026-111006**, exposición no autenticada de credenciales en URLs de plugins: el listado de versiones corregidas **no incluye 13.4.0**. No atribuirle el fix de 88965. La exposición exige URL con credenciales en `preinstall`, `preinstall_sync` o `GF_INSTALL_PLUGINS`. El diseño puede eliminar completamente esa precondición: paquetes integrados durante build aprobado, sin URLs con secretos, sin instalación al arrancar.

Los puntos 2/3 no prueban una explotación de esta topología (no hay stack ejecutada ni Jaeger/URLs privadas configuradas). Sí impiden describir el candidato upstream como totalmente corregido y exigen cerrar explícitamente las precondiciones dentro de la definición adoptada, no dejarlas como riesgo abierto.

**Delta de planificación SEC-DEP-01:** conservar 13.4.0 es viable si A4 adopta explícitamente:

- `[plugins] preinstall_disabled=true`, `preinstall_auto_update=false`; listas `preinstall`/`preinstall_sync` vacías; ausencia de `GF_INSTALL_PLUGINS` en runtime y de credenciales en URLs de build/provisioning.
- `plugin_admin_enabled=false`; deshabilitar carga de Jaeger mediante el ID real de plugin de ese release y omitir sus paquetes/datasources. No basta ocultar un botón o no dibujar un panel. Mantener solo el datasource adicional aprobado; ningún bypass de firma.
- `[analytics] reporting_enabled=false`, `check_for_updates=false`, `check_for_plugin_updates=false`; Assistant/Cloud y exportación propia de Grafana deshabilitados como ya propone arquitectura. No confundir update checks con auto-update; son controles distintos.
- Congelar el conjunto efectivo de plugins y paquetes OS de la imagen derivada, no solo el tag base. La realización/verificación efectiva corresponde a W5/W6.

`defaults.ini` etiquetado confirma todos los ajustes de preinstall/plugin admin y sus defaults inseguros para este objetivo. No hace falta inventar una versión nueva ni downgrade masivo de Grafana para esas mitigaciones.

### SBOM y separación build/runtime

El release publica `grafana-v13.4.0.spdx.json` (4199 paquetes). Consulté sus **4195 purls npm/Go** contra OSV, en batches válidos de hasta 1000; una consulta inicial de 1195 devolvió 400 y fue sustituida por 1000+195. Hubo coincidencias: **no es un scan limpio**.

No atribuyo automáticamente esas coincidencias al binario: el SBOM mezcla herramientas/paquetes y versiones antiguas. Ejemplo importante: lista OTel Go 1.46.0 y kin-openapi 0.146.0 con avisos; `go.mod` del tag tiene **OTel 1.47.0 y kin-openapi 0.153.0**, fuera de los rangos de los avisos examinados. Hugo, cross-spawn, glob o Vitest en un SBOM no demuestran servidor Node en producción. AWS SDK v1 tiene avisos de `s3crypto`; no se usa S3/encryption en la topología local.

El lock del datasource 14.1.0 muestra `cross-spawn@7.1.2` con **`dev=true`**. La nota de fix CVE-2026-137199 no demuestra riesgo runtime previo/actual del datasource. Sus 462 entradas npm no-dev producen algunos avisos (i18next antiguo, minimatch, DOMPurify, react-router), pero tampoco todas se envían al navegador.

Para afinar esa distinción leí los **tres sourcemaps publicados del plugin** (`module`, `156`, `sql-query-editor`), asocié sus rutas al lock etiquetado y consulté los **31 módulos JS identificados**: OSV sin coincidencias. i18next es external AMD del host; DOMPurify/minimatch/react-router de ese lock no aparecen en esos bundles. `grafana-public-path.js` es módulo virtual del build, no un paquete npm externo sin evaluar. Se observaron además externals Grafana/React/RxJS y código Assistant; por eso el host y la desactivación de Assistant siguen en alcance. Los **115 módulos de `go.mod` del plugin** tampoco tuvieron coincidencias OSV. No se hizo análisis de símbolos del ejecutable; estos resultados no son cobertura completa de Grafana ni de Go stdlib.

### OS dentro de la imagen

La config/historia y lectura en memoria de `lib/apk/db/installed` en layers pequeños de **ambas arquitecturas** muestran Alpine 3.24.4 y:

- `libcrypto3/libssl3=3.5.9-r0`; el repositorio estable ofrece **3.5.10-r0**.
- `curl/libcurl=8.23.0-r0`, `musl=1.2.6-r3`, `bubblewrap=0.12.0-r0`.
- `busybox=1.37.0-r31`, `zlib=1.3.2-r1`; repositorio estable ofrece 1.37.0-r32 / 1.4-r0.

Alpine secdb y OpenSSL primario muestran fixes posteriores a 3.5.9-r0 (por ejemplo 107493/107496 y 120666/84786). No certifico todos los paquetes OS. **Recomendación mínima de packaging:** actualizar/pinear solo `libssl3` y `libcrypto3` a 3.5.10-r0 en la imagen derivada aprobada, o registrar por advisory la no alcanzabilidad en su perfil final; no un `apk upgrade` flotante en cada arranque. Una revisión de esa receta puede cerrar el punto antes del build.

No fuerzo actualizaciones por falsas coincidencias: CVE-2026-140044 trata `busybox-extras-openrc`/httpd privilegiado, no el proceso Grafana de UID 472; CVE-2026-41163 afecta bubblewrap <0.11.2 en setuid, no 0.12.0; CVE-2026-4738 corresponde a GDAL/infback9, no demuestra uso vulnerable del zlib normal. BusyBox/zlib más nuevos son opciones de higiene, no deltas obligatorios por esos tres avisos.

## 4. PostgreSQL, Python y Psycopg: native closure

La tabla de seguridad PGDG identifica 18.7 como versión corregida para los avisos recientes de la rama 18, entre ellos CVE-2026-120154..120141 y 116336/116335/116333..116303, según componente/rango individual. No confundir número del servidor con todas las librerías del contenedor.

Los OCI oficiales contienen attestations SPDX-2.3 y SLSA vinculadas por subject a manifiestos concretos. En amd64, Python registra 159 paquetes; PostgreSQL 226. Ejemplos:

- Python: libc6 `2.36-9+deb12u15`, libssl3 `3.0.22-1~deb12u2`, SQLite `3.40.1-2+deb12u2`, zlib `1:1.2.13.dfsg-1+deb12u1`.
- PostgreSQL: libc6 `2.36-9+deb12u14`, igual OpenSSL/SQLite; libpq5 **`19.0-2.pgdg12+1`**, aunque el servidor seleccionado es 18.7. No afirmar que todo el native closure es 18.7.
- Python arm64 también tiene SPDX observado con 159 paquetes y esas versiones seleccionadas. No se extrapola inventario de una arquitectura a otra ni se afirma verificación criptográfica de attestations.

Debian tracker contiene avisos abiertos para OpenSSL, glibc y SQLite. No los oculto detrás de un número upstream ni los convierto todos en exposición PC: los avisos OpenSSL revisados necesitan CMS/AES-SIV tardío/DANE/DTLS/PEM con stack aportado por caller, no el HTTP loopback ni el SQL interno de esta propuesta; varios SQLite requieren SQL, DB/WAL o extensiones maliciosas, que no son formatos de importación permitidos. Mantener configuración fija, UTF-8/JSON, sin bases importadas/SQL arbitrario/extensions ni parámetros de librería elegibles por entrada. No hace falta cambiar Python/PG a otro major para esos caminos no usados. La imagen final debe registrar su inventario real; no afirmo auditoría de todos los avisos Debian.

**Closure PyPI concreta:** las cinco distribuciones de receiver tuvieron `vulnerabilities=[]` en PyPI y consulta exacta OSV sin resultados. Esas consultas no cubren automáticamente native libs.

Leí en memoria los dos wheels CPython 3.14 manylinux de Psycopg y **calculé**:

- amd64: SHA256 `0ab32f513244d792440112e7b3b43e75de9acfb04cd2c2b6e590aaafe6530e92`;
- arm64: SHA256 `e5760c06f67e009734b6c60dfe715ca5bc00779d9b9720cb272011de1837bed3`.

Ambos coinciden con PyPI. Contienen extensiones `_psycopg`/`pq`, libpq, OpenSSL, Kerberos/GSSAPI, LDAP/LBER, SASL, keyutils, com_err y crypt. La cadena estática de libcrypto en ambos es **`OpenSSL 3.5.10 1 Dec 2026`**; no la versión OpenSSL de Debian. No ejecuté esas bibliotecas.

El tag de build fija libpq **18.7**, OpenSSL **3.5.10**, Kerberos **1.22.2**, OpenLDAP **2.6.16** y prueba versiones de libpq; su script aplica además un parche a libpq para GSS por defecto deshabilitado. Esto es evidencia de receta, no prueba de correspondencia byte-a-byte de todos los native libs.

El `auditwheel.cdx.json` incluido **no es SBOM exhaustivo**: enumera principalmente RPM de soporte, omitiendo varias bibliotecas compiladas manualmente. amd64 registra cyrus-sasl-lib `2.1.26-24.el7_9`, keyutils `1.5.8-3.el7`, com_err `1.42.9-19.el7`; arm64 registra SASL `2.1.27-6.el8_5`, keyutils `1.5.10-9.el8`, com_err `1.45.6-7.el8_10`, libxcrypt `4.1.1-6.el8`. No equiparo versión upstream antigua a RPM sin parches ni declaro estos paquetes escaneados/limpios.

Para esta adopción no hay evidencia de un CVE explotable específico de esos wheels: DB fijo de la stack, autenticación limitada, sin servicios GSS/LDAP configurados por payload, ni DSN recibido del cliente. El control de W5 es mantener ese perfil, registrar el closure nativo y sus fuentes/notices, y revisar nuevas discrepancias antes de distribuir. **No bloqueo W4 únicamente por no ejecutar import/scan.**

Alternativa mínima si el empaquetador no puede mantener ese closure: quitar solo `psycopg-binary`, conservar `psycopg==3.3.10` y usar libpq distro mantenido/pineado en el receiver. La documentación etiquetada admite la implementación Python con libpq dinámico; no exige compilador. Esa sustitución necesita su propia versión exacta/closure revisado y evaluación de rendimiento posterior; no está adoptada automáticamente.

## 5. OpenCode: delta mínimo SEC-DEP-02

Las fuentes V2 primarias resuelven la duda del origen del runtime:

- `packages/plugin/src/promise/plugin.ts`: `define(plugin)` **devuelve el objeto**; interfaces `Plugin`/`Context` están tipadas.
- `packages/plugin/src/runtime.ts`: el host registra los módulos que proporciona y rechaza cargas de copias ajenas en node_modules con mensaje explícito de usar los módulos `effect`/`@opencode/plugin` del host.
- `runtime-modules.ts`: descubre expresamente esos módulos del host; excluye runtime/internal/gui de exposición normal.

Por tanto, el delta más pequeño y preferido no es instalar/resolver toda la closure npm: **dejar de proponer `@opencode/plugin@2.5.0` como nueva dependencia runtime independiente**. El input A5 D1 propone una solución aún más pequeña: ESM JavaScript con default `{id, setup}`, sin imports npm ni tipos/build instalados. Contrasté después el loader etiquetado `packages/core/src/plugin/module.ts`: su schema acepta `id` string y `setup` función y `loadServer` lo convierte mediante `PluginPromise.fromPromise`, sin brand que requiera ejecutar `define`. **D1 es una eliminación segura y soportada documentalmente**, no un SDK casero. Importar `Plugin.define` desde host es otra ruta evidenciada, pero D1 no necesita depender de ella. No asumir inyección de Copilot por analogía: aquí hay fuente específica de OpenCode.

La versión objetivo API 2.5.0 debe conservarse como referencia compatible/documentada, con feature detection/fallo seguro en un host que no exponga el contrato. No se debe cambiar/actualizar el OpenCode instalado para forzarlo. Si A4 decide de verdad distribuir una instalación npm autónoma, debe aportar lock completo de dependencias normales y justificarla contra el loader del host; los peers optional no son excusa para omitir esas dependencies.

La propuesta original llama a este paquete «actual new package candidate», deja su closure abierta y remite el análisis de removal al proposer. Su D1 posterior ya respalda eliminarlo, pero no sustituye la resolución consolidada de A4 ni constituye mi voto por una versión revisada aún no escrita.

## 6. Revisión de controles de seguridad del diseño

**Adecuado en W4, pendiente de realización y prueba W5/W6:**

- **Privacy end-to-end:** selección allowlist antes de ledger/JSONL combinado/subproceso, helper estricto y receiver estricto; no serializar v1 completo. Legacy `reason`, `evidence_ref`, ref, model/tool/custom IDs no son privados por ser schema-valid. IDs opacos registrados y cotas de longitud/tipo; ningún hash de contenido. Errores enumerados/paths de schema fijos y counts, nunca valores/cuerpos, incluidos logs Gunicorn/DB/Grafana.
- **Tamaño transient:** únicamente en alcance PC registrado; no conservar buffers/contextos/handoffs ni devolverlos al modelo para cálculo. Unknown OTLP envelope puede ignorarse sin almacenarlo; cuerpo PC sigue cerrado. No permitir que OTLP resource/scope/headers eludan allowlist.
- **HTTP local:** puertos publicados solo `127.0.0.1`; DB no publicado. Capacidad de ingestión aleatoria privada, auth server-side antes de procesar cuerpo; no credenciales de provider. Sin CORS, rechazar Origin inesperado o `null`, Host inesperado y preflight no autorizado; aceptar ausencia de Origin en cliente helper nativo. Evitar DNS rebinding: Host/endpoint exactos, no redirects/proxies ambientales.
- **Identidad del servicio:** health instance ID es diagnóstico, no autenticación frente a otro proceso local que lo copie. No enviar capacidad ni observaciones a un puerto reutilizado solo porque un JSON público repite ese ID. Concretar comprobación de propiedad de la stack/listener o challenge autenticado que no revele la capacidad antes del primer POST. No se promete aislamiento frente a procesos maliciosos del mismo UID capaces de leer secretos privados.
- **Bounds:** Gunicorn estricto, sin flags de parser permisivo ni forwarding trust externo; límites de línea/headers/tiempo/concurrencia y lectura incremental del cuerpo. ≤100 registros y ≤256 KiB **descomprimidos**, además de límite comprimido, profundidad/string/número y rechazo de encoding desconocido, gzip concatenado/bomba y duplicados JSON ambiguos. Content-Length/Transfer-Encoding no deben crear desincronización. Cotas son de parser y memoria, no solo validación posterior al parse.
- **Secretos locales:** directorios/archivos privados, no secretos en URLs/argv/status/telemetría ni volcado de env; separar capacidad de ingestión, DB writer, Grafana reader y admin propio. No mounts de home/proyecto/providers/socket Docker, privileged ni host network.
- **SQL/DB:** reader SELECT solo vistas `pc_read`, sin DML/DDL/superuser/roles de lectura de archivos/program execution, sin CREATE heredado de PUBLIC; timeout/result limits. Writer sin administración Grafana. Bind SQL receiver y quoting `sqlstring` de variables; sin identificadores/raw SQL elegidos desde payload. Edición/desarrollo Grafana no equivale a permisos DB.
- **Fuentes mezcladas:** filtrar sesiones PC antes de inspeccionar contenido; dispatch bindings inmutables y receipts locales verificados, no confianza en stdout arbitrario. Non-PC y aggregates mixed quedan excluidos con coverage gap; no atribución por actor actual, parentId cronológico o ubicación del plugin.
- **Setup/trust:** dry-run/diff/consent por revisión, conflictos/stale consent/managed restrictions degradan; preservar hooks/plugins/providers/credentials/permissions/OTel ajenos. Ningún trust bypass/global flag experimental para lograr captura. No inferencia pagada, run nativo ni upgrade autorizados por este informe.
- **Sin daemon/import:** envío oportunista/finito, sin sleep/poll/background transporter. Import solo path explícito JSONL/OTLP conocido, lectura streaming acotada y errors seguros; sin archivos DB, archives/transcripts/Markdown, recursive scan ni ejecución de herramientas antiguas. La historia persistida no se purga.

Las precisiones de esta sección son contratos de implementación derivados de los límites ya definidos, no nuevos requisitos de producto ni fallos probados de código inexistente. Incorporarlas al plan/verificaciones; no exigirlas ejecutadas para el voto de adopción revisado.

## 7. Licencias y compatibilidad con distribución real

**Grafana y plugin: AGPLv3**, confirmado en LICENSE de ambos tags; Psycopg/Psycopg-binary: **LGPL-3.0-only**, según PyPI y licencia etiquetada/wheel. No llamarlos permisivos.

La topología mantiene procesos/paquetes independientes y comunicación SQL/HTTP; no hay copia de código Grafana en helpers ni librería AGPL enlazada dentro de Product Coach. Distribuir Compose/recetas/dashboards y agregados de programas independientes **no obliga automáticamente a relicenciar todo Product Coach ni el proyecto consumidor** (AGPL §5, aggregate). No se identificó licencia/EULA de Product Coach que imponga condiciones incompatibles; tampoco se presume una licencia permisiva inexistente en la raíz.

Ruta cumplible que A4 debe incorporar a packaging, sin pedir waiver al usuario:

1. Conservar licencias/notices y avisos legales de Grafana/plugin y dependencias, sin branding engañoso ni convertir OSS en Enterprise.
2. Si se redistribuye una imagen/plugin binario o derivado, suministrar Corresponding Source exacto y scripts de build/instalación/modificaciones conforme AGPL §§4–6, mediante fuente acompañada o acceso equivalente con instrucciones claras. Un enlace genérico a `main` no es fuente correspondiente ni descarga disponible garantizada.
3. Si se modifica programa cubierto AGPL y usuarios interactúan remotamente con él, cumplir §13: ofrecer prominentemente fuente correspondiente de esa versión a esos usuarios. No suponer que «localhost» elimina las obligaciones al distribuir; tampoco publicar observaciones/datos privados como si fueran código fuente.
4. Psycopg: incluir LGPLv3 **y GPLv3 incorporada**, notices y fuente exacta de la biblioteca/modificaciones. Mantener mecanismo dinámico reemplazable por versión compatible y permitir modificaciones/reverse engineering para depurarlas (LGPL §4); no imponer EULA que lo impida ni sellar la imagen contra sustitución. Si no se usa mecanismo adecuado de biblioteca compartida, cumplir la ruta de relink/Corresponding Application Code aplicable.
5. Native libs requieren sus propias licencias/fuentes/notices. El libpq parcheado en la receta debe incluir ese parche/fuente; auditwheel parcial no sustituye el inventario legal. No interpretar expresiones genéricas de SBOM Debian como prueba de que cada archivo es GPL.
6. Documentar opción de rebuild/reemplazo y ubicación de las fuentes junto al paquete distribuido. La comprobación de esos entregables pertenece a packaging/review posterior; el análisis W4 sí identifica una ruta compatible.

MIT/Apache/BSD/PSF/PG llevan sus notices aplicables; Apache NOTICE si existe. El SDK Copilot MIT no convierte la licencia del binario CLI en MIT. Aquí no se redistribuyen Docker Desktop, Codex ni Copilot; rigen los términos de la instalación existente y no se cambia su configuración/licencia.

**Conclusión de licencia: ajuste visible viable; no blocker autónomo ni petición automática de permiso AGPL/LGPL.** Cambiar a embedding/copia/modificación sustancial de componentes cubiertos fuera de estas fronteras requeriría reevaluación; no es la propuesta actual.

## 8. Cierre finito solicitado a A4

| ID | Cambio mínimo antes de nuevo voto | Qué no se exige ahora |
|---|---|---|
| **SEC-DEP-01** | Adoptar expresamente el perfil Grafana de §3: Jaeger no cargado/provisionado, ninguna instalación startup/URL con credenciales, catálogo runtime deshabilitado y conjunto derivado congelado; registrar tratamiento de OpenSSL Alpine 3.5.9-r0 mediante pin 3.5.10-r0 o justificación primaria específica de no alcanzabilidad. Corregir el resumen de CVE-88965: su advisory está disponible y el fix sí incluye 13.4.0. | No arrancar Docker, ejecutar exploit, demostrar config efectiva ni escanear imagen final antes de W4. La receta y justificación deben estar cerradas; W5 prueba su realización. |
| **SEC-DEP-02** | Retirar `@opencode/plugin` como instalación runtime nueva; D1 ESM default `{id,setup}` sin imports npm está respaldado por loader 2.5.0 y es preferido. Alternativa: módulo público suministrado por host, sin instalación separada. Si se retiene instalación autónoma, cerrar lock/closure y justificarla frente al loader. Preservar version target y prueba posterior. | No instalar npm/SDK, actualizar OpenCode, verificar proveedores ni ejecutar native capture ahora. No investigar peers UI como si fueran obligatorios. |

El nuevo voto debe identificar el candidato revisado exacto y no promover este rechazo a aprobación condicional. No bloqueo por ausencia de pruebas W5, por licencias cumplibles, por vulnerabilidades de herramientas build no enviadas o por una búsqueda imposible de «cero CVEs».

La futura validación mantiene pendientes, separadamente: hashes/firmas efectivos y locks, imagen derivada/SBOM, privacidad/bounds/auth, persistencia/roles/query real, native observed por cada harness y revisión visual. **No son resultados PASS ni riesgos de adopción dispensados.**

A4 consolida con su juicio y el proposer, conserva autoría individual y actualiza la decisión abierta. W4.3/4.4/4.6 siguen su propio gate; no W5, cambio de estado, commit, refresh ni instalación home/global por este informe.

## Fuentes primarias consultadas

- Grafana release y configuración: https://api.github.com/repos/grafana/grafana/releases/tags/v13.4.0 ; https://raw.githubusercontent.com/grafana/grafana/v13.4.0/conf/defaults.ini ; https://raw.githubusercontent.com/grafana/grafana/v13.4.0/go.mod ; https://raw.githubusercontent.com/grafana/grafana/v13.4.0/package.json
- Grafana advisories: https://grafana.com/security/security-advisories/ ; https://grafana.com/security/security-advisories/cve-2026-88965/ ; https://grafana.com/security/security-advisories/cve-2026-89048/ ; https://grafana.com/security/security-advisories/cve-2026-111006/
- SBOM Grafana: https://github.com/grafana/grafana/releases/download/v13.4.0/grafana-v13.4.0.spdx.json
- Plugin: https://grafana.com/api/plugins/grafana-postgresql-datasource/versions/14.1.0 ; https://api.github.com/repos/grafana/grafana-postgresql-datasource/releases/tags/v14.1.0 ; https://raw.githubusercontent.com/grafana/grafana-postgresql-datasource/v14.1.0/package-lock.json ; https://raw.githubusercontent.com/grafana/grafana-postgresql-datasource/v14.1.0/go.mod ; https://raw.githubusercontent.com/grafana/grafana-postgresql-datasource/v14.1.0/.config/webpack/webpack.config.ts
- Artefactos JS primarios del plugin: `https://plugins-cdn.grafana.net/grafana-postgresql-datasource/14.1.0/public/plugins/grafana-postgresql-datasource/{module.js.map,156.js.map,sql-query-editor.js.map,go_plugin_build_manifest}` (cuatro GET; build manifest enumera hashes de fuentes, no SBOM de módulos).
- Registros de imágenes: https://hub.docker.com/v2/repositories/grafana/grafana/tags/13.4.0 ; https://hub.docker.com/v2/repositories/library/postgres/tags/18.7-bookworm ; https://hub.docker.com/v2/repositories/library/python/tags/3.14.11-slim-bookworm ; OCI `https://registry-1.docker.io/v2/<repo>/manifests/<digest>` y `/blobs/<digest>` con token anónimo de pull.
- SBOM blobs amd64: Python `sha256:f68c03dd841c29075aef36ca6ceebed7362f7876483e684ab1303d265845a7ee`; PostgreSQL `sha256:d2af17bca293649bc996b636388e6fb74f5cb977ad261e3ccb63af79f6a44a6f`. Python arm64 `sha256:d3d3f0ad9da3f6b4ec48c752db7e4871cc8749e412c9399a571080f58a692b4f`.
- PG/security: https://www.postgresql.org/support/security/ ; https://www.postgresql.org/support/versioning/
- Debian/Alpine: https://security-tracker.debian.org/tracker/data/json ; https://security-tracker.debian.org/tracker/CVE-2026-107493 ; https://secdb.alpinelinux.org/v3.24/main.json ; https://pkgs.alpinelinux.org/package/v3.24/main/aarch64/openssl ; https://pkgs.alpinelinux.org/package/v3.24/main/aarch64/busybox ; https://pkgs.alpinelinux.org/package/v3.24/main/aarch64/zlib
- Avisos con alcance específico: https://www.openssl.org/news/vulnerabilities-3.5.html ; https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/140xxx/CVE-2026-140044.json ; https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/41xxx/CVE-2026-41163.json ; https://api.osv.dev/v1/vulns/CVE-2026-4738
- PyPI: `https://pypi.org/pypi/<distribution>/<version>/json`, cinco GET para gunicorn 27.0.1, psycopg/psycopg-binary 3.3.10, opentelemetry-proto 1.46.1 y protobuf 7.37.0; archivos wheel oficiales enlazados por esos JSON, hashes arriba.
- Psycopg: https://raw.githubusercontent.com/psycopg/psycopg/3.3.10/.github/workflows/packages-bin.yml ; https://raw.githubusercontent.com/psycopg/psycopg/3.3.10/tools/ci/build_libpq.sh ; https://raw.githubusercontent.com/psycopg/psycopg/3.3.10/docs/basic/install.rst
- OpenCode V2: https://opencode.ai/docs/build/plugins ; https://opencode.ai/docs/build/plugins/server ; https://registry.npmjs.org/@opencode/plugin/2.5.0 ; https://raw.githubusercontent.com/anomalyco/opencode/v2.5.0/packages/plugin/src/promise/plugin.ts ; https://raw.githubusercontent.com/anomalyco/opencode/v2.5.0/packages/plugin/src/runtime.ts ; https://raw.githubusercontent.com/anomalyco/opencode/v2.5.0/packages/plugin/src/runtime-modules.ts
- Host releases: https://api.github.com/repos/anomalyco/opencode/releases/tags/v2.5.0 ; https://api.github.com/repos/openai/codex/releases/tags/rust-v0.175.0 ; https://api.github.com/repos/github/copilot-cli/releases/tags/v1.0.124 ; https://api.github.com/repos/microsoft/copilot-sdk/releases/tags/v2.0.11
- Consulta de avisos: https://api.osv.dev/v1/querybatch ; detalles https://api.osv.dev/v1/vulns/GO-2026-6975 y `GHSA-q7gw-24fr-5p69`, `GHSA-23vg-4cjm-66q5`, `GO-2022-0635`, `GO-2022-0646`, `GHSA-337j-9hxr-rhxg`, `GHSA-7m2v-44vx-v55w`, `GHSA-2xp8-p559-r942`, `GHSA-m6qr-m48x-3xhh`. Se consultaron como datos; no se ejecutaron PoC incluidos en ellos.
- Licencias: https://raw.githubusercontent.com/grafana/grafana/v13.4.0/LICENSE ; https://raw.githubusercontent.com/grafana/grafana-postgresql-datasource/v14.1.0/LICENSE ; https://raw.githubusercontent.com/psycopg/psycopg/3.3.10/LICENSE.txt ; https://www.gnu.org/licenses/agpl-3.0.txt ; https://www.gnu.org/licenses/lgpl-3.0.txt ; https://grafana.com/licensing/

## Telemetría propia

Inicio registrado al recibir autorización adicional, sin retrofecha: evento `27c349c97a584411a29b1a3f320fe8a0`, span `w4-2-a7-security-ses_da0f3a4afffecQMaQX9qXWUqsM`, mediante `tools/telemetry.py record --root <proyecto> --work-id <work>`. El intervalo no representa todo el tiempo previo de investigación. Cierre registrado sin errores: evento `bff4e516473b42c9b69ebb2b521684ce`, `outcome=completed`, `token_usage_source=unavailable`, sin conteos; no decisiones ni tiempos de otros actores. Completed describe esta revisión terminada, no aprobación del candidato ni cierre W4.2 del comité.

## 9. Delta de contexto recibido después de redactar el primer voto

Se leyó `dependency-proposer-review.md` y su voto A5. Se conserva **primer intento/iteración 1**, mismo candidato original y rechazo; no se convierte esta continuación de investigación en otro loop ni se adopta su voto como propio. Al comprobar los artefactos, `dependency-resolution-v2.md` aún no existía y el SHA de `dependency-proposal.md` seguía coincidiendo. A4 está preparando la resolución en sus propios archivos; no los edito ni afirmo haber revisado/aprobado v2.

Además de verificar D1 en el loader como se añadió a §5, contrasté por HTTP las fuentes primarias siguientes:

- Codex `rust-v0.175.0`, `post-tool-use.command.input.schema.json`: **no hay `thread_id`**; `session_id`, `turn_id`, `tool_use_id` están presentes y `agent_id` es opcional. `tool_target_is_remote=true` prohíbe lecturas locales del target; ausencia deja ownership desconocido.
- Codex `core/src/tools/context.rs:521–579`: Bash `post_tool_use_response` es `JsonValue::String` truncado y puede omitirse si el proceso continúa; `output/exit_code/session_id` objeto es resultado de **Code Mode**, no ese hook.
- Gunicorn tag `27.0.1`, `docs/content/deploy.md`: advierte DoS por slow clients con workers sync directos sin buffering. Cota de bytes no limita cuánto puede tardar un cliente en entregarlos.

**SEC-TRUST-03, ligado a A5-B2:** un recibo existente en ledger acredita una operación local, no por sí solo el contexto nativo que lo presenta. El original de arquitectura presupone más identidad/wrapper de la que da PostToolUse. A4 debe fijar issuer/join permitido, aceptación de un solo recibo completo, rechazo de output truncado/adicional o ownership remoto/desconocido y de replay cruzado, ordering antes del siguiente dispatch y degradación cuando falte identidad suficiente. La prohibición de mezclar PC/non-PC no se resuelve simplemente cambiando `thread_id` por `session_id`. No diseñé un join alternativo ni exijo analizar/persistir comandos o transcript para autenticarlo. Es un cierre concreto de confianza/privacy antes de aceptar la revisión, no prueba de robo/explotación ya ejecutada.

**SEC-HTTP-04, ligado a la observación Gunicorn de A5:** no hay CVE conocido identificado en 27.0.1 por la consulta, pero la configuración elegida debe resolver el modo de agotamiento documentado. A4 debe definir worker/concurrencia y un límite efectivo de ocupación/lectura de conexión, incluyendo pre-auth/headers/body y cola; `timeout` de worker async/gthread no se puede presentar sin más como deadline total por request. Aceptable un perfil finito justificado para amenaza loopback, sin añadir silenciosamente proxy/gevent/extras. La prueba slow/trickle/timeout quedará W5/W6; **la política debe estar resuelta ahora**, no su prueba ejecutada.

Estos dos puntos son contratos de seguridad a verificar en la resolución que prepara A4, junto con SEC-DEP-01/02. No reabren W2/W3, no autorizan implementación, no duplican el diseño de A4 y no implican aprobación futura.

Fuentes adicionales verificadas:

- https://raw.githubusercontent.com/anomalyco/opencode/v2.5.0/packages/core/src/plugin/module.ts
- https://raw.githubusercontent.com/openai/codex/rust-v0.175.0/codex-rs/hooks/schema/generated/post-tool-use.command.input.schema.json
- https://raw.githubusercontent.com/openai/codex/rust-v0.175.0/codex-rs/core/src/tools/context.rs
- https://raw.githubusercontent.com/benoitc/gunicorn/27.0.1/docs/content/deploy.md
