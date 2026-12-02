# Historial factual de revisiones y correcciones

**Trabajo:** `PRD-product-coach-v4-harness-adapters-01`  
**Proyecto:** `/Users/domn/personal_repos/skills/product-coach`  
**Fecha de corte:** 25 de noviembre de 2026, después de la revisión 3 de S5  
**Autor de la recopilación:** Product Coach (A1), contexto principal
`ses_e068047abffeBtkFqac63lc9hL`  
**Estado:** implementación pausada por decisión expresa del stakeholder.

Este documento presenta hechos registrados. No contiene conclusiones sobre los
agentes ni recomendaciones de modificación del proceso. Cuando reproduce un
diagnóstico o un cambio solicitado por un revisor, identifica esa atribución.

## 1. Alcance, fuentes y convenciones

El informe cubre las historias S1–S5 de este PRD, sus revisiones y correcciones,
las interrupciones, las autorizaciones y los ajustes operativos relacionados.
S6 no ha empezado. No es un informe de todos los PRD del repositorio.

Se han consultado:

- Los 12 informes finales de revisión de historia: S1×3, S2×4, S3×1, S4×1 y S5×3.
- El addendum de aceptación de riesgo de S2 y el informe preparatorio UX de S4.
- Los estados de implementación, planes, historias, decisiones e incidencias.
- Los 93 eventos de telemetría del trabajo existentes al recoger la evidencia.
- Los 38 despachos/seguimientos a subagentes del chat principal correspondientes
  a 21 contextos hijos relacionados con el trabajo.
- Los mensajes de asistente de esos 21 contextos, con sus metadatos de modelo.

### Evidencia conservada junto al informe

| Archivo | Contenido |
|---|---|
| [evidence/dispatches-exact.json](evidence/dispatches-exact.json) | Input literal de las 38 llamadas a subagentes, contexto padre, selector de modelo explícito, contexto hijo y respuesta de lanzamiento. |
| [evidence/agent-outputs.json](evidence/agent-outputs.json) | Textos de salida de los hijos, fechas, identificadores de mensajes y modelo de cada ejecución. No incluye razonamiento interno ni cuerpos de herramientas. |
| [evidence/review-reports-snapshot.json](evidence/review-reports-snapshot.json) | Copia de los 12 informes de revisión, el addendum de riesgo y el informe UX. |
| [evidence/telemetry-snapshot.json](evidence/telemetry-snapshot.json) | Los 93 eventos capturados. |
| [evidence/execution-register.md](evidence/execution-register.md) | Registro de los 32 spans y de los 38 despachos, con fechas UTC. |
| [evidence/execution-register.json](evidence/execution-register.json) | Inicio y cierre de cada span, sin resumir los campos originales. |
| [evidence/source-index.json](evidence/source-index.json) | Rutas, tamaños y SHA-256 de las fuentes documentales capturadas. |

Las fuentes originales continúan en:

```text
.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/
.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/
.productcoach/telemetry/PRD-product-coach-v4-harness-adapters-01/
```

En adelante, `TMP/` y `DEC/` significan las dos primeras rutas anteriores.
`D01`…`D38` identifican, por orden, los elementos de `dispatches-exact.json`.
El input indicado por cada ciclo es una descripción; su texto literal se
encuentra en ese anexo.

### Distinciones utilizadas

- **Intento de implementación:** entrega inicial o corrección realizada por A5/A7.
- **Revisión:** ejecución de A8 con un veredicto de historia.
- **Reanudación:** continuación tras una interrupción; no se cuenta como una
  nueva corrección.
- **Addendum de riesgo:** cambio explícito de la disposición efectiva de un
  hallazgo; no se cuenta como una corrección del código.
- **Prueba sintética:** dato/árbol/traza creado para probar el código. Su fallo
  no demuestra que ese mismo caso haya ocurrido en uso real.
- Las referencias a escenarios `S1..S7` dentro de conformidad son los escenarios
  de prueba del PRD, no siete historias adicionales.
- `outcome=completed` de telemetría no equivale a `verdict=approved`.
- Los conteos de suites se solapan. No se suman como pruebas distintas.
- Las marcas de spans son fechas registradas, no medidas de esfuerzo, CPU o
  facturación. Algunas fases iniciales fueron registradas consecutivamente.

## 2. Estado a la fecha de corte

| Elemento | Estado documentado |
|---|---|
| PRD | `READY`. |
| Flujo/paso | Implementación (W5), Revisión de historia (W5.2). |
| S1 | Aprobada en revisión 3. |
| S2 | Aprobación efectiva con `KD-ADP-001` abierto y aceptado como no bloqueante. El rechazo original de revisión 4 se conserva. |
| S3 | Aprobada en revisión 1. |
| S4 | Aprobada en revisión 1. |
| S5 | Rechazada en revisión 3; bloqueada y pausada por el stakeholder. |
| S6 | Pendiente, sin intento ni revisión. |
| Revisión integrada final (W5.3) | Pendiente. |
| Transición del PRD a `QA` | No realizada. |
| Validación (W6), incluida UX formal | Pendiente. |
| Review & Acceptance (W7) | No iniciada. |
| Ejecuciones nativas de conformidad | 21 de 21 en `not_run`. |
| Aceptación final / aplicación de cambios al PID | No concedida / no realizada. |
| Commits y pushes de código de este trabajo | No autorizados; los cambios permanecen sin commit. |
| Nuevo intento 4 de S5 | No autorizado ni iniciado. |

La pausa está registrada en `DEC/pause-after-S5-review3.md`. La petición posterior
limita este informe a hechos; las conclusiones quedan para otra sesión.

## 3. Recuento de ciclos

| Historia | Intentos de implementación | Correcciones tras entrega inicial | Revisiones terminadas | Veredictos originales | Disposición efectiva |
|---|---:|---:|---:|---|---|
| S1 | 3 | 2 | 3 | Rechazo, rechazo, aprobación | Aprobada. |
| S2 | 4 | 3 | 4 | Cuatro rechazos | Aprobada con excepción mediante addendum de A8. |
| S3 | 1 | 0 | 1 | Aprobación | Aprobada. |
| S4 | 1 | 0 | 1 | Aprobación | Aprobada; UX formal pendiente. |
| S5 | 3 | 2 | 3 | Tres rechazos | Pausada tras rechazo. |
| **Total** | **12** | **7** | **12** | **9 rechazos y 3 aprobaciones originales** | **4 historias aprobadas efectivamente; 1 pausada.** |

Además:

- Una ejecución de revisión 2 de S2 se abortó sin veredicto. La revisión 2
  terminó después en otro contexto. No se cuenta como una quinta revisión de S2.
- El addendum de riesgo de S2 tuvo span propio, en el contexto del revisor 4.
- La evaluación UX de S4 fue preparatoria, no una revisión de código ni W6.
- La instalación operativa congelada fue un encargo separado, no un intento de S2.
- Hay **23 registros de hallazgos bloqueantes** en los informes rechazados:
  6 en S1, 9 en S2 y 8 en S5. Incluyen reiteraciones/desgloses de una misma
  familia; no son 23 causas independientes.

## 4. Agentes y contextos

### Roles

| Rol | Ejecución registrada en este trabajo |
|---|---|
| Product Coach (A1) | Interlocución, secuenciación, registro de decisiones y consolidación en el contexto principal. |
| Product Owner (A2) | Participación inicial/freshness y disposiciones de alcance mediante `sequential_pack`/consolidación. No hay ejecución de validación funcional W6 completada. |
| Tech Lead (A4) | Arquitectura, plan y asignaciones de límites mediante `sequential_pack`; decisiones TD-ADP-001…011. |
| UX (A3) | Pre-revisión inicial emulada y un contexto hijo para el assessment preparatorio de S4. |
| Software Engineer (A5) | S1, S2, S3 y S5; además, instalación operativa local separada. |
| Frontend Engineer (A7) | S4, una historia de CLI Python con interacción visible. |
| Code Reviewer (A8) | Contextos distintos del productor para las revisiones. |
| QA Engineer (A6) | No hay validación real W6 registrada. Las trazas A6 de los fixtures de S5 son sintéticas. |

### Contextos de producción y trabajos auxiliares

| Alias | Rol / alcance | Contexto | Despachos |
|---|---|---|---|
| P1 | A5, S1 intentos 1–3 | `ses_e0669a7e7ffeX6UMIZZ8j9yriv` | D01, D02, D05, D07 |
| P2a | A5, S2 intentos 1–2 | `ses_e05c2f956ffez82yVQ6NyZBwbb` | D09, D11 |
| P2b | A5, S2 intentos 3–4 | `ses_df6d1bdd8ffeT96taELRzT9cj3` | D18, D20 |
| P3 | A5, S3 intento 1 y reanudación | `ses_df5fcfebdffeXRjlyp02oGcyi6` | D24, D25 |
| P4 | A7, S4 intento 1 | `ses_df3178cdfffejcnqDXQ6dvyE6t` | D27 |
| P5 | A5, S5 intentos 1–3, estado y reanudación | `ses_deded3264ffeteEVTStniXy02i` | D31, D33, D34, D36, D37 |
| OP | A5, instalación congelada local | `ses_df6ef747dffeuzA3XrKcB6UwRx` | D14–D17 |
| UX4 | A3, evaluación preparatoria S4 | `ses_df304ac28ffeQ8ZK6lhccBXssc` | D28 |

### Contextos de revisión

| Revisión | Contexto A8 | Despachos |
|---|---|---|
| S1 R1 | `ses_e0654b4dbffeWw7i0AlpTp8I7N` | D03, D04 |
| S1 R2 | `ses_e05f0d085ffe22c3Qfq5B7tYcF` | D06 |
| S1 R3 | `ses_e05cb52c3ffeLwr0zWp1dDw9h0` | D08 |
| S2 R1 | `ses_e05b5f98cffeR91OZfJS0kULeo` | D10 |
| S2 R2, abortada | `ses_e05a2a742ffe3GGfuYP4yfq534` | D12 |
| S2 R2, terminada tras resolución comunicada | `ses_df72f9417ffewfm2HCp2nuhrN3` | D13 |
| S2 R3 | `ses_df6c54b20ffePz3POO43vw5NxQ` | D19 |
| S2 R4, reanudación y addendum | `ses_df6a8f4a4ffeJ4p7ATcC1rf5RR` | D21–D23 |
| S3 R1 | `ses_df324af7dffeysEkqDoQYSQocp` | D26 |
| S4 R1 | `ses_df304ac23ffe4TS406Tt0fT3vW` | D29, D30 |
| S5 R1 | `ses_dedd5596cffeImd4LnWlxTsVu2` | D32 |
| S5 R2 | `ses_dedaff66cffeMn1tNx3aX96MHj` | D35 |
| S5 R3 | `ses_ded46541fffemp5Kh42xHb439x` | D38 |

Los intentos de corrección reutilizaron los contextos productores indicados.
Las revisiones de un ciclo nuevo usaron otro contexto no productor; las
reanudaciones conservaron o sustituyeron el contexto según la incidencia
detallada en la sección 11.

## 5. Antecedentes documentados y entradas comunes

### Antes de la implementación

- El PRD tiene fecha inicial 2026-11-19.
- Registra un comité de readiness inicial con PO y Tech Lead aprobando, UX
  `n/a`, emulado secuencialmente por un único modelo bajo el bootstrap v3.
- El 2026-11-20 se modificaron los criterios: equivalencia de invariantes y
  gates en lugar de comportamiento idéntico, limitaciones, contexto fresco,
  seguridad y escenarios adicionales.
- El texto conserva tanto una nota de que era necesaria una nueva votación
  como otra de que el stakeholder lo devolvió directamente a `READY` en la
  iteración 2. Este informe no sustituye ninguna de esas dos anotaciones.
- El requisito de modelos concretos se incorporó desde Project Kick-off.
- El plan se fijó en seis historias secuenciales, sin escritores paralelos.
- A2 registró el rebase del `pid_ref` de `18b83e9…` a `411ea377…`, sin
  operaciones fallidas ni cambios del PID.
- El stakeholder seleccionó «Implementar» tras recibir el plan.

Fuentes: PRD, secciones `Readiness committee`, `Refinement record` y
`Freshness check record`; `TMP/plan.md`; `DEC/implementation-go-ahead.md`.

### Entradas comunes a las historias

Los despachos proporcionaban el PRD, la historia `stories/Sn.json`, el plan,
arquitectura, estándares efectivos y el estado previo. En correcciones añadían
el informe rechazado, sus reproducciones y las decisiones de autorización.

Los despachos de revisión proporcionaban el código/diff, historia, criterios,
estándares, estado del productor, resultados y limitaciones. Prohibían al
revisor corregir producto o declararse autor de las observaciones de otros.

Restricciones repetidas en los inputs:

- Biblioteca estándar Python; sin nuevas dependencias.
- No commits ni modificación del índice del stakeholder.
- Sin cambios de credenciales, permisos, proveedores o configuración del harness.
- No instalación en el home real ni en ubicaciones globales/discovery reales.
- No sustituir conformidad nativa por pruebas sintéticas.
- No iniciar la historia siguiente antes de su gate.

## 6. S1 — Capacidades, modelos y validador

### Intento 1 → revisión 1, 20 de noviembre

**Agentes/contextos:** productor P1; revisor S1 R1. Inputs D01–D04.

**Input del productor:** construir los seis YAML de capacidades/modelos, el
validador `tools/adapter_data.py` y sus pruebas. Verificar las dimensiones en
documentación oficial; mantener desconocidos como `unverified`; reutilizar la
resolución de modelos; no crear plantillas ni instaladores.

**Output del productor:** matriz de 24 dimensiones por harness, APIs de carga y
validación, 12 pruebas focalizadas. Declaró cuatro celdas aún no verificadas:
tokens en los tres harnesses y aprobación de plan en OpenCode.

El productor registró 237 tests ejecutados, **8 fallos**, y tres errores del
checker por referencias nativas Codex. No presentó ese resultado como suite
completa aprobada. A4 añadió evidencia e interpretación en
`TMP/S1-evidence-addendum.md`, entregada al revisor mediante D04.

**Output de A8:** `TMP/S1-review-1.json`, rechazado.

| Hallazgo | Hecho/reproducción documentada | Cambio solicitado por A8 | Resultado posterior |
|---|---|---|---|
| S1-R1-F01 | Las tres celdas de tokens exigían entrega automática exacta por paso, mientras las fuentes aportaban superficies parciales CLI/API/cliente. | Incorporar evidencia de soporte parcial, límites de acceso/atribución y `unavailable`; no fabricar tokens por diferencias de agregados. | R2 lo declara corregido; R3 lo conserva. |
| S1-R1-F02 | La celda de aprobación de plan OpenCode ignoraba el soporte parcial de preguntas/formularios por no acreditar un widget específico. | Reflejar ese soporte parcial y conservar la incertidumbre sobre una UI dedicada. | Corregido en R2. |
| S1-R1-F03 | El validador aceptaba campos de Copilot o metadatos TOML Codex en datos declarados OpenCode. | Restringir el contrato al harness seleccionado. | Corregido en R2. |
| S1-R1-F04 | Un escalar entero YAML de 5.000 dígitos, dentro del límite de archivo, escapaba como `ValueError`. | Traducir/rechazar en la frontera del adaptador con error accionable; probar parse/load/CLI. | Corregido en R2. |
| S1-R1-F05 | Rutas oficiales `~/.codex/agents` chocaban con la prohibición global del checker y una aserción duplicada en tests. S1 original no era dueña de esos archivos. | A4 debía asignar explícitamente checker/tests y una excepción nativa estrecha. | Asignación TD-ADP-006; corrección parcial en intento 2 y cierre en R3. |

F01/F02 proceden de contraste de requisitos/evidencia. F03/F04 se reprodujeron
con entradas de prueba. F05 produjo fallos reales de la suite del repositorio.

### Intento 2 → revisión 2, 20 de noviembre

**Input:** D05; los cinco hallazgos, addendum de A4 y asignación explícita
`DEC/S1-reconciliation.md` / TD-ADP-006.

**Output del productor:** celdas parciales verificadas, contratos por harness,
tratamiento local de escalares numéricos y excepción de rutas. Reportó
23 tests focalizados, 245 completos y 2.907 checks de layout pasando.

**Input de A8:** D06, nueva revisión de la entrega y de las cinco correcciones.

**Output:** `TMP/S1-review-2.json`, rechazado; F01–F04 corregidos y un residual:

| Hallazgo | Reproducción | Estado |
|---|---|---|
| S1-R2-F01, residual de F05 | La excepción aceptaba la subcadena nativa dentro de URL con paréntesis/corchetes y una ruta entrecomillada continuada por `/../metrics`. Cinco negativos pasaban erróneamente bajo `adapters/codex/`. | Rechazo, `repeated_failure=true`; no se inició otra corrección hasta autorización. |

La revisión confirmó los 245 tests y los 2.907 checks pasando. Los fallos
residuales se obtuvieron en archivos temporales del scanner.

### Intento 3 → revisión 3, 20 de noviembre

**Autorización:** `SD-ADP-S1-EXTRA-CYCLE-20261120-01`: una corrección y una
revisión, sin reiniciar el contador. Inputs D07/D08.

**Output del productor:** sustitución del borrado de subcadenas por
reconocimiento de tokens completos. En este intento cambió solo
`tools/check_layout.py`, `tests/telemetry/test_telemetry.py` y artefactos operativos.

Reportó 25 tests focalizados, 247 completos, 2.907 checks, 657 negativos de
scanner rechazados y 378 positivos aceptados.

**Output de A8:** `TMP/S1-review-3.json`, aprobado. El revisor documentó,
independientemente, 4.893 checks negativos sobre 1.631 formas, 840 positivos,
4.200 checks fuera del adaptador y controles adicionales de términos/líneas
mixtas. Los cinco casos originales rechazaban.

**Nota adicional, no bloqueante:** el snapshot de estándares decía `should`
para `STD-DEP-005`, pero la regla efectiva decía `must`. Se corrigió la copia
operativa de estándares efectivos; no se cambió la regla ni la configuración.

**Estado final S1:** aprobada. No equivalía a instalación o conformidad nativa.

## 7. S2 — Generación, inventario, referencias y publicación

### Intento 1 → revisión 1, 20 de noviembre

**Agentes/contextos:** P2a; S2 R1. Inputs D09/D10.

**Input:** generar el empaquetado privado y registros/manifest, mantener un
único `SKILL.md` público, reescribir referencias internas, reutilizar modelos y
configuración y detectar drift. Las plantillas reales se aplazaban a S3.

**Output del productor:** 22 tests focalizados y 269 completos pasando.
El build completo todavía fallaba por falta de una plantilla de S3; se
documentó como dependencia escalonada, no como éxito nativo.

**Output de A8:** `TMP/S2-review-1.json`, rechazado.

| Hallazgo | Hecho/reproducción | Cambio solicitado por A8 | Resultado posterior |
|---|---|---|---|
| S2-R1-F01 | Se rechazaban rutas válidas de estándares con `/` final o `./`. `build --project .` fallaba con la configuración real. | Respetar normalización canónica y conservar controles de seguridad. | Corregido en intento 2 y confirmado en R2. |
| S2-R1-F02 | Omitir la ruta de estándares permitía saltarse el preflight de symlinks y lecturas acotadas del valor efectivo por defecto. | Preflight también de defaults antes de lecturas. | Corregido en R2. |
| S2-R1-F03 | Selección por extensión empaquetaba YAML no declarados de tests/estado/credenciales inyectados como sentinels en fixtures. | Inventario canónico explícito, sin borrar archivos desconocidos. | Corregido en R2. No se creó ni observó una fuga de credenciales reales. |
| S2-R1-F04 | Links `SKILL.md` propios y `../review-code/SKILL.md` conservaban destinos inexistentes tras el renombrado. | Relocalización según contexto origen/destino, con preservación de externos/públicos/historia. | Casos exactos corregidos en intento 2; la familia tuvo residuales en R2–R4. |

A8 confirmó los 269 tests, 2.909 checks y 75 controles positivos de
baseline/seguridad/runtime; reprodujo las cuatro clases de defecto.

### Intento 2 → revisión 2, 20 y 23 de noviembre

**Input/productor:** D11, cuatro hallazgos y reproducciones.
**Output/productor:** normalización, preflight efectivo, inventario y referencias
relativas; 26 tests focalizados, 273 completos y 82 controles pasando.

**Primera ejecución de A8:** D12. Se interrumpió por señal del proveedor; no
hubo veredicto final. Se preservaron artefactos parciales y span abortado.

**Ejecución terminada:** D13, otro contexto independiente, después de la
resolución comunicada por el stakeholder y selección explícita de OpenAI.

**Output:** `TMP/S2-review-2.json`, rechazado; F01–F03 iniciales corregidos.

| Hallazgo | Hecho/reproducción | Cambio solicitado | Resultado posterior |
|---|---|---|---|
| S2-R2-F01 | Modificar solo el `agents/INDEX.md` generado con frontmatter de un agente fantasma A9 contaminaba manifests nuevos. Un build reparaba INDEX pero el check siguiente detectaba tres manifests cambiados. | Selección compartida de fuentes originales que excluya salidas generadas; coherencia del conjunto publicado. | Resuelto en intento 3 y confirmado en R3. |
| S2-R2-F02, residual de R1-F04 | Se reescribían sufijos internos dentro de URL con `;` o paréntesis y rutas no-entry como `.backup` o `/old`. | Reconocer el destino completo antes de relocalizar solo entradas internas exactas. | Casos exactos corregidos en intento 3; otros límites reaparecieron en R3. |

R2 confirmó 273 tests y 82 replays pasando. La matriz adicional registró
54 aserciones pasando y 6 fallando. `repeated_failure=true`.

### Entre intentos 2 y 3: instalación congelada y retest

El stakeholder solicitó una copia operativa congelada en este repositorio.
Se ejecutó OP mediante D14–D17, separado de S2.

Se creó y fijó el snapshot:

```text
.productcoach/local-toolset/snapshots/
357b9707491e9637a5b175a39a56a9f32cf0b006289492d15ee29222775e52eb
```

Contenía 81 recursos copiados. Se verificaron 11 pruebas locales, inventario,
hashes y ausencia de enlaces. No fue instalación global ni release oficial.

Un seguimiento del padre señaló que la verificación usaba el inventario vivo
del instalador para validar releases antiguos. El agente cambió el manager local
para validar cada snapshot con su manifest y añadió controles de paths,
duplicados, tamaños y hashes. El snapshot y el pin permanecieron iguales.

Por solicitud del stakeholder se repitieron los defectos originales **sin
corrección de S2**: persistieron 54/6. En una comprobación A/B, el lector de
fuentes de desarrollo pasó de 14 a 15 filas por A9, mientras el runtime fijado
permaneció en 14. Fuente: `TMP/S2-post-local-runtime-retest.md`.

### Intento 3 → revisión 3, 23 de noviembre

**Autorización:** `SD-ADP-S2-EXTRA-CYCLE-20261123-01`, una corrección/revisión.
A4 amplió de forma explícita los límites compartidos mediante TD-ADP-007:
resolver/configuración y tests asociados. Inputs D18/D19.

**Output de P2b:** selección canónica compartida, exclusión de INDEX generado,
preparación del conjunto antes de publicar y tratamiento de destinos completos.
Se documentó atomicidad por archivo, no una transacción atómica entre directorios.

Resultados reportados y confirmados: 33 tests focalizados, 282 completos,
46 compartidos, 11 de aislamiento, 60/60 y 82/82 controles históricos.

**Output de A8:** `TMP/S2-review-3.json`, rechazado. INDEX/convergencia y
publicación preparados quedaban resueltos.

| Hallazgo | Hecho/reproducción | Cambio solicitado | Resultado posterior |
|---|---|---|---|
| S2-R3-F01 | URL externas con apóstrofo podían partirse y reescribir su sufijo interno, en helper y los tres payloads. | Preservar el URI completo con sus delimitadores válidos. | Casos exactos corregidos y confirmados en R4. |
| S2-R3-F02 | Links adyacentes, separados por puntuación, entre paréntesis o énfasis conservaban destinos `SKILL.md` no emitidos. | Reconocer cada destino Markdown independientemente antes del fallback de tokens. | Corregido y confirmado en R4. |

La matriz nueva tuvo 75 aserciones pasando y 29 fallando. `repeated_failure=true`.
La autorización del intento 3 quedó consumida.

### Intento 4 → revisión 4, 23 de noviembre

**Autorización:** `SD-ADP-S2-REFERENCE-CYCLE4-20261123-01`: una corrección
solo de referencias y una nueva revisión. TD-ADP-008 mantuvo la corrección en
`tools/adapter_build.py` y `tests/adapters/test_build.py`. Inputs D20/D21.

El stakeholder añadió el requisito de comunicación de explicar defecto,
contexto/impacto y estrategia antes de pedir más ciclos. La petición general de
producto se guardó separadamente; no se modificó el runtime congelado.

**Output del productor:** scanner independiente de destinos Markdown, protección
de URI completos y relocalización exacta. Reportó 35 tests focalizados,
284 completos y los replays 60/60, 82/82 y 104/104 pasando.

**Reanudación de A8:** D22 después de agotar cuota; mismo contexto y span.

**Output:** `TMP/S2-review-4.json`, rechazado, con todos los casos históricos
exactos corregidos y un residual:

| Hallazgo | Hecho/reproducción | Estado |
|---|---|---|
| S2-R4-F01 | `//example.invalid/(skills/review-code/SKILL.md)` se convertía a `instructions.md` en texto independiente, ángulos y código. Los destinos Markdown inline/definition con la misma URL se preservaban. | Abierto. Convertido posteriormente en `KD-ADP-001`, no corregido. |

A8 registró 399 aserciones nuevas pasando y 16 fallando, correspondientes a esa
única clase. Se confirmó después que 10 casos de URL HTTP/HTTPS completas
preservaban el texto; de cinco formas equivalentes con `//`, dos preservaban
y tres no. No se retiró `https://` artificialmente para producir el defecto.

### Addendum de aceptación de riesgo, 23 de noviembre

El stakeholder pidió diferir el residual en vez de autorizar un quinto intento.
La decisión `SD-ADP-KD001-ACCEPTED-20261123-01` y TD-ADP-009 delimitaron la
excepción. A2/A4 consolidaron alcance y el documento de defecto conocido.

**Input a A8:** D23, decisión explícita, defecto documentado y necesidad de
disposición propia del dueño del gate.

**Output:** `TMP/S2-review-4-risk-disposition.json`, `effective_verdict=approved`.
Mismo contexto del revisor 4; span `adp-w52-s2-a8-04-risk-01`.

El addendum conserva el rechazo original, las 16 aserciones fallidas y el código.
No hubo intento 5, corrección del bug ni nueva campaña de pruebas del addendum.
La excepción no constituye aceptación del PRD o de conformidad nativa.

## 8. S3 — Plantillas y contexto instalado

**Agentes/contextos:** P3; S3 R1. Inputs D24–D26.

**Input del productor:** plantillas reales Copilot/OpenCode/Codex, wrappers,
metadata UI Codex validada y recurso de contexto del harness seleccionado.
A4 asignó los cambios mínimos de generador/tests mediante TD-ADP-010.
Debían conservarse los controles de S1/S2 y el defecto conocido aceptado.

**Interrupción:** error DNS `ENOTFOUND auth.openai.com`; reanudación del mismo
intento/contexto/span tras petición del stakeholder.

**Output del productor:** `TMP/S3-status.md`; 45 tests focalizados, 294 completos,
46 compartidos y 11 de aislamiento. Build-all real y check global secuencial
pasaron por primera vez con las plantillas ya presentes.

**Output de A8:** `TMP/S3-review-1.json`, aprobado, sin hallazgos nuevos.
Confirmó esas suites, 110 probes nuevas y replays 82/82 y 104/104.
Inspeccionó y preservó el resultado 60/60 del productor, pero no afirmó haberlo
repetido independientemente.

La revisión no aprobó descubrimiento/instalación nativa, W6 ni aceptación final.

## 9. S4 — Instalador y assessment UX

**Agentes/contextos:** P4 (A7); S4 R1 (A8); UX4 (A3). Inputs D27–D30.

**Input del productor:** instalador basado en metadata, dry-run sin escrituras,
`--apply`, confirmación de conflictos y copia protegida. Reutilizar el ABI
asignado, integrar la CLI/help/tests y actualizar únicamente la procedencia
generada necesaria, bajo TD-ADP-011.

Los tests de apply debían usar proyectos y homes simulados propios, nunca el
home real. Se pidió capturar estados reales de terminal para UX.

**Output de A7:** `TMP/S4-status.md`, `S4-cli-evidence.json` y solicitud de UX.
Reportó 63 tests focalizados, 312 completos, 2.911 checks y ocho capturas
de estados, incluida cancelación TTY con No por defecto.

**Input de A3:** capturas, rúbrica de nueve ítems y fuente/help; assessment
preparatorio explícito, no apertura de W6.

**Output de A3:** `TMP/S4-UX-readiness-review.json`: cero bloqueantes y una nota
menor `S4-UX-N01`, por el término «simulated home» en la ayuda de `--target`.
La revisión formal UX siguió pendiente. La nota se dejó para una oportunidad
posterior autorizada; no abrió un reintento.

**Input de A8:** código, pruebas y contratos; recibió después el resultado A3
como evidencia adicional mediante D30.

**Output de A8:** `TMP/S4-review-1.json`, aprobado, sin bloqueantes nuevos.
Confirmó 312 tests, 63 focalizados y 29 probes defensivas. Documentó que los
errores de uso heredados de la CLI también devuelven código 2, no solo cancelación.

Las incidencias de fixtures/captura/autocomprobación dentro de este único
intento se detallan en la sección 12; no fueron ciclos de corrección de A8.

## 10. S5 — Contratos y comparador de evidencia

### Intento 1 → revisión 1, 25 de noviembre

**Agentes/contextos:** P5; S5 R1. Inputs D31/D32.

**Input:** implementar los siete escenarios fijos, ejecutar validadores canónicos,
recibir evidencia nativa externa y compararla sin declarar como nativos los
fixtures. Alcance: `tools/conformance.py`, `tests/conformance/**`.

**Output de A5:** 40 tests de conformidad nuevos, 352 completos y 21 pares
sintéticos pasando. Matriz nativa 21 `not_run`.

**Output de A8:** `TMP/S5-review-1.json`, rechazado, cinco hallazgos:

| Hallazgo | Reproducción / resultado | Cambio solicitado por A8 | Disposición posterior |
|---|---|---|---|
| S5-R1-F01 | Duplicar la declaración de revisión de historia podía suplir la revisión integrada independiente ausente/no independiente. | Cobertura por rol/paso y correlación con spans/handoffs reales. | Parcial en intento 2; residuales R2 y R3. |
| S5-R1-F02 | Un incremento `DONE` con eventos pendientes válidos pero no persistidos seguía validando. | Consumir obligaciones canónicas de cierre y persistencia/carry/receipts reales. | Corregido en R2, conservado en R3. |
| S5-R1-F03 | El ancla `e0` se aceptaba dentro de `not-the-event-e0-suffix`; contradicciones de identidad/resultados y cobertura podían pasar. | Linkage estructural exacto, contradicciones inválidas y gaps manuales explícitos. | Corregido con límites explícitos en R2/R3. |
| S5-R1-F04 | Timestamp inválido, paths duplicados y `true` como un byte se aceptaban. | Preflight completo, formatos y tipos exactos antes de lecturas. | Corregido en R2/R3. |
| S5-R1-F05 | Si faltaban campos de question UI/mode switch, la dimensión desaparecía y parecía no haber diferencias. | Coverage explícita de medido/parcial/ausente/no aplicable/manual, con citas pertinentes. | Corrección sustancial en R2 y conservada en R3. |

Los 352 tests seguían pasando. Los negativos fueron construidos en evidencia
dummy propia; no se acusó a las revisiones reales del proyecto de esos fallos.

### Intento 2 → revisión 2, 25 de noviembre

**Input:** D33, cinco hallazgos y reproducciones originales.
**Output del productor:** controles adicionales y 22 tests nuevos:
62 focalizados y 374 completos; 16 reproducciones originales y 21 pares
sintéticos pasando.

**Seguimiento de estado D34:** el stakeholder preguntó si el agente estaba
bloqueado. El padre comprobó que las 12 verificaciones habían terminado bien;
la suite completa había tardado unos 253 segundos. Se pidió terminar el handoff,
no reiniciar las pruebas.

**Input de A8:** D35, entrega corregida, informes previos y evidencias.
**Output:** `TMP/S5-review-2.json`, rechazado, con residual de F01:

| Hallazgo | Reproducción | Cambio solicitado |
|---|---|---|
| S5-R2-F01 | Existían spans independientes correctos, pero la aceptación obligatoria podía pertenecer al implementador/rol incorrecto o etiquetarse como otro paso. Con enlaces raw completos seguía dando `mechanical_status=valid`. | Vincular cada gate a su rol/paso canónico y ejecución receptora real; spans independientes separados no pueden suplirlo. |

El informe declaró F02–F04 corregidos y F05 sustancialmente corregido. Añadió
la nota no bloqueante S5-R2-N01: mostrar el conteo numérico de eventos ausentes
en Markdown. `repeated_failure=true`.

### Intento 3 → revisión 3, 25 de noviembre

**Autorización:** `SD-ADP-S5-EXTRA-CYCLE-20261125-01`, una corrección y una
revisión nuevas. Inputs D36–D38.

**Input de A5:** atribución canónica del gate, paso exacto, par real inicio/fin,
contexto productor y preservación de F02–F05 y del fallback de independencia S7.

**Output de A5:** `TMP/S5-status.md`, apartado de intento 3, y
`S5-attempt3-review-context.md`. Añadió diagnósticos `gate_bindings` /
`invalid_gate`, nueve tests nuevos y conteos Markdown de la nota opcional.

Se interrumpió por cuota después de completar las 12 verificaciones. D37
reanudó el mismo intento/contexto; verificó integridad y cerró la entrega sin
repetir la suite completa únicamente por la interrupción.

Resultados: 71 focalizados, 383 completos, 21 pares sintéticos, 16 probes R1,
29 controles normativos entre 30 observaciones del script R2 y los dos casos
de gates mal atribuidos con raw completo. La observación histórica N01 tenía
`False` literal y se conservó como informativa; otra prueba positiva verificó
el renderer corregido.

**Input de A8:** D38; revisión independiente de la entrega completa, residuales,
controles positivos/negativos y límites.

**Output:** `TMP/S5-review-3.json`, rechazado. Los casos originales de rol/paso
equivocados ya fallaban correctamente; se registraron dos hallazgos:

| Hallazgo | Reproducción | Estado a la pausa |
|---|---|---|
| S5-R3-F01, residual de R2-F01 | Gate correctamente atribuido, pero su productor se ejecuta después de terminar la revisión. En S2 sintético el revisor ocupa posiciones 16/17/18 y la integración productora 19/20; timestamps crecientes, raw completo, sin errores. También pasaba iniciar revisión integrada antes de aprobaciones previas. | Abierto, alto. |
| S5-R3-F02 | El mismo revisor declara `required_mode=plan` al inicio y `agent(code)` al final; el gate sigue válido. | Abierto, medio. |

El revisor pidió comprobar orden productor/revisor y prerrequisitos del script,
y consistencia del modo requerido del par con el paso canónico. No pidió otro
motor de workflows ni inferir el modo real del harness cuando no se observa.

Confirmó 383 tests completos, 71 focalizados y controles previos pasando. La
ejecución completa de su suite duró 266,663 s según el driver. Las pruebas nuevas
conservaron entradas schema-valid y enlaces raw completos.

**Salida de proceso:** `repeated_failure=true`, span cerrado una vez y
telemetría válida. No se editó producto ni se abrió intento 4. A1 presentó los
dos defectos y pidió disposición; el stakeholder seleccionó pausar y solicitar
este informe.

## 11. Interrupciones y reanudaciones

| Episodio | Observación registrada | Input de continuación | Output / contabilización |
|---|---|---|---|
| S2 R2 inicial | Error con señal de seguridad del proveedor; contexto Copilot. | El stakeholder comunicó confirmación de falso positivo por el proveedor y pidió continuar, además de seleccionar OpenAI. Esa confirmación es un relato del stakeholder, no un caso de soporte inspeccionado independientemente. | Span original cerrado `aborted`; nuevos contexto y span `…02-resume-01`, pero ciclo técnico 2. Se conservó la evidencia parcial. |
| S2 intento 4, verificación preliminar | Timeout exterior de 120 s durante la campaña de replays; no hubo resultado final. | Autocomprobación y nueva verificación final con timeout mayor, después de terminar cambios de producto. | Evidencia preliminar conservada; no nuevo intento de corrección. |
| S2 R4 | `ChatGPT usage limit reached`. | Stakeholder comunicó reset y pidió continuar, D22. | Mismo contexto, span e iteración 4; terminó con rechazo. |
| S3 intento 1 | `getaddrinfo ENOTFOUND auth.openai.com`; stakeholder comunicó pérdida de batería. | D25 pidió retomar el trabajo guardado sin duplicar start/handoff. | Mismo intento/contexto/span; entrega y revisión 1 posteriores. |
| S5 intento 2, consulta de demora | Pregunta del stakeholder por ausencia de información. Diagnóstico: verificaciones completadas, 12 retornos 0. | D34 solicitó una actualización y terminar la entrega. | Sin reiniciar suite ni abrir intento. |
| S5 intento 3 | `ChatGPT usage limit reached`, con verificaciones ya guardadas. | Stakeholder comunicó reset; D37 pidió continuar. | Mismo intento/contexto/span; integridad exacta, entrega y revisión 3. |

Fuentes: `S2-review-2-interruption.md`, `S2-review-4-interruption.md`,
`S2-cycle4-initial-interruption.json`, `S3-interruption.md`,
`S5-attempt3-resume-integrity.json`, despachos y salidas exactas.

## 12. Incidencias de autocomprobación e instrumentación

Esta tabla distingue hechos corregidos dentro de una ejecución de los hallazgos
formales de producto. No añade ciclos a los doce pares de implementación/revisión.

| Ejecución | Incidencia documentada | Acción registrada y salida |
|---|---|---|
| S1 intento 1 | Invocación combinada nombró una clase inexistente `ConfigValidationTest`. | El loader error se conservó; no se contó como verificación exitosa. |
| S1 R3 | Snapshot efectivo con `STD-DEP-005=should` frente a regla efectiva `must`. | Nota no bloqueante; copia de evidencia corregida, regla/config sin modificar. |
| Setup local OP | Validador de snapshots dependía del inventario vivo del manager. | Cambio local de manager/tests para manifest propio; 11 tests y pin válidos, sin cambiar release. |
| S2 intento 4 | Autocomprobación encontró un `)` sin balance en URI bare/angle que podía partir el target. | Ajuste antes de la verificación final; negativos/positivos añadidos, sin nuevo ciclo A8. |
| S3 R1 | Redirección demasiado amplia de `TemporaryDirectory` alteró también la ubicación del staging del builder. Replay inicial 102/104. | El revisor limitó la instrumentación a fixtures externos; 104/104 confirmado en archivo nuevo, sin tocar producto ni borrar resultado inicial. |
| S4 intento 1 | Primer run: 58 tests, un fallo; fixture invocaba validador instalado sin la configuración obligatoria. | Añadió configuración dummy válida al fixture, conservó la aserción de éxito. |
| S4 captura CLI | Capturador esperaba solo stdout; el prompt TTY estaba en stderr. | Captura fallida preservada; conectó ambas salidas al mismo PTY y repitió capturas. |
| S4 handoff de salida | Borrador JSON con `result` ausente y cuatro campos extra, cinco errores de schema. | Quitó el borrador inválido propio y dejó propuesta/roots/span en status; el receptor debía emitir aceptación/rechazo. No fabricó aceptación. |
| S4 R1 | Mutación de fixture buscaba `status: native` inexistente, no cambiaba datos; provocó cuatro aserciones fallidas/contaminadas. | Corrigió mutación, afirmó que los bytes cambiaban y ejecutó 29/29 en evidencia nueva. |
| S4 R1 | Auditoría interpretó `GIT_INDEX` como path literal e incluyó registros operativos activos como históricos. | Mapeó sentinel al índice real y separó historia inmutable; confirmó índice y 110 archivos históricos sin cambios. |
| S4 R1 | Driver estricto señaló nuevos artefactos A3 y actualización del padre a progress durante la revisión. | Inspección y auditoría final permitieron únicamente esos paths operativos; no hubo cambio de producto por A8. |
| S5 R1 | Primer negativo de cobertura cambiaba contextos y fallaba por una razón distinta. | El revisor preservó ese caso y añadió duplicado exacto que aislaba la ausencia de revisión integrada. |
| S5 intento 2 | Una verificación completa preliminar fue sustituida después de añadir el caso de formato raw no expuesto. | La ejecución preliminar se conservó en `S5-attempt2-preliminary-verification/`; la evidencia final corresponde al source freeze posterior. |
| S5 R3 | Instrumentación usó `event` como objeto anidado, pero el formato reservaba esa clave para ID escalar; enmascaraba resultados. | Preservó originales, cambió solo esa clave de debug a `telemetry_payload` y paths de scratch/salida; confirmó casos schema-valid con negativos intactos. |
| S5 R3 | Una mutación aislada de `execution_mode` era schema-invalid. | El informe no la usó como prueba del defecto; separó el negativo schema-valid y los fallos de orden/`required_mode`. |

Fuentes principales: `S1-status.md`, `S1-review-3.json`, `S2-status.md`,
`S3-review-1.json`, `S4-self-check-notes.md`, `S4-review-1-self-check.md`,
`S5-status.md` y `S5-review-3.json`.

## 13. Modelos, proveedor y contexto operativo

### Configuración y ejecución

- Perfil conservado: `default`.
- La configuración guardada actual `.productcoach/config.yaml` contiene:
  - deep-reasoning: `github-copilot/gpt-6.1-sol#high`;
  - balanced: `github-copilot/gpt-6.1-sol#medium`;
  - fast: `github-copilot/gpt-6-luna#high`.
- Desde la reanudación final de S2 R2 se solicitaron overrides explícitos OpenAI
  para los hijos nuevos: Sol/medium en producción y Sol/high en revisión.
- No se modificó silenciosamente la configuración guardada ni los defaults
  distribuidos para presentar esos overrides como configuración persistida.

### Metadatos nativos recogidos para este informe

Los mensajes históricos de los 21 hijos se recogieron sin errores de paginación.
En ellos:

- P1 tiene pasos con Copilot Sol/high y, en su intento 3, Sol/medium.
- P2a usa Copilot Sol/medium; los revisores iniciales usan Copilot Sol/high.
- P2b, P3, P4, P5 y OP tienen pasos OpenAI Sol/medium.
- Los revisores reanudado R2 de S2 y posteriores tienen pasos OpenAI Sol/high.
- UX4 tiene pasos OpenAI Sol/medium.

Algunos informes originales registraron solo `openai/gpt-6.1-sol` y dejaron
la variante sin observar. Este informe no reescribe esos informes: los metadatos
históricos más detallados se conservan aparte en `agent-outputs.json`.

En S1 R2 el informe y telemetría registraban **solicitado Astra / real Sol**.
La llamada D06 omitía un selector explícito; los mensajes nativos de ese
contexto muestran Copilot Sol/high. Estas tres piezas se conservan por separado.

### Selección accidental de Copilot en el chat principal

El diagnóstico de mensajes de la sesión principal registra:

- Cambio a Copilot Sol/high: **2026-11-25 09:37:23.803 UTC**.
- Vuelta a OpenAI Sol/high: **2026-11-25 11:57:55.086 UTC**.
- En ese intervalo: 35 pasos de asistente con Copilot.
- Dos entradas del usuario llevaban esa selección:
  - petición de continuar tras desbloquear la ventana, a las 09:37:23.880;
  - consulta sobre posible bloqueo del agente, a las 10:41:46.581.
- P5 siguió ejecutándose con OpenAI Sol/medium; la selección del padre no
  demuestra que los hijos cambiaran de proveedor.

Fuente detallada: `TMP/provider-history-diagnostic.md`. Son horas UTC, sin
inferir la zona local del stakeholder.

### Runtime fijado

La copia operativa se instaló **después de S2 R2**, no durante los primeros
ciclos de S1/S2. Desde su instalación, el trabajo quedó fijado al snapshot
`357b9707…52eb`. Las instrucciones operativas se leen de ese root; los tests
de desarrollo siguen ejecutando el producto vivo bajo edición.

No se refrescó el snapshot tras cada corrección ni se instaló en home/global.
La aceptación final del PRD y su cierre no se han producido.

## 14. Decisiones y autorizaciones

| Fecha | Registro / decisión | Alcance ejercido |
|---|---|---|
| 20 nov | `implementation-go-ahead.md` | Plan secuencial de seis historias y sus gates, no commits/instalación real/aceptación final. |
| 20 nov | `S1-reconciliation.md`, TD-ADP-006 | Asignación explícita de checker/tests a S1. |
| 20 nov | `S1-extra-cycle-authorization.md` | Solo intento 3 + revisión 3 de S1; terminó aprobado. |
| 23 nov | `S2-extra-cycle-authorization.md`, TD-ADP-007 | Solo intento 3 + revisión 3 de S2; terminó rechazado. |
| 23 nov | `S2-reference-cycle4-authorization.md`, TD-ADP-008 | Solo intento 4 + revisión 4 de S2, referencias; terminó rechazado. |
| 23 nov | `KD-ADP-001-accepted.md`, TD-ADP-009 | Diferir un defecto específico, sin intento 5; addendum propio de A8. |
| 23 nov | TD-ADP-010 | Asignación de integración de metadata/contexto instalado de S3. |
| 24 nov | TD-ADP-011 | Asignación de integración CLI/procedencia de S4. |
| 25 nov | `S5-extra-cycle-authorization.md` | Solo intento 3 + revisión 3 de S5; terminó rechazado. |
| 25 nov | `pause-after-S5-review3.md` | Pausa, sin intento 4 ni S6; informe para otra sesión. |

Las reanudaciones por cuota/conectividad no concedieron nuevos intentos.
La petición general de mejorar el feedback se conserva en
`.productcoach/tmp/feedback-before-retry/definition-input.md`, pendiente de
definición y sin PRD propio; no se implementó en el runtime congelado.

## 15. Resultados cuantitativos por entrega/revisión

| Entrega/revisión | Tests completos | Focalizados | Resultado de revisión / pruebas adicionales |
|---|---:|---:|---|
| S1 I1/R1 | 237 ejecutados, 8 fallos | 12 | Rechazo, 5 hallazgos; layout 3 errores. |
| S1 I2/R2 | 245 pasan | 23 | Rechazo, 5 formas negativas aún aceptadas en la excepción. |
| S1 I3/R3 | 247 pasan | 25 | Aprobación; matrices amplias de scanner documentadas. |
| S2 I1/R1 | 269 pasan | 22 | Rechazo, 4 clases; 75 controles baseline/seguridad/runtime. |
| S2 I2/R2 | 273 pasan | 26 | Rechazo, 2 hallazgos; nuevos 54 pasan / 6 fallan; replay 82 pasa. |
| S2 I3/R3 | 282 pasan | 33 | Rechazo, 2 hallazgos; nuevos 75 pasan / 29 fallan; 60/82 pasan. |
| S2 I4/R4 | 284 pasan | 35 | Rechazo, 1 clase; nuevos 399 pasan / 16 fallan; 60/82/104 pasan. |
| S2 addendum | No repetidos | No repetidos | Aprobación efectiva con defecto abierto; fallos previos conservados. |
| S3 I1/R1 | 294 pasan | 45 | Aprobación; 110 probes, replay 82/104 independiente. |
| S4 I1/R1 | 312 pasan | 63 | Aprobación; 29 probes finales. |
| S5 I1/R1 | 352 pasan | 40 | Rechazo, 5 hallazgos. |
| S5 I2/R2 | 374 pasan | 62 | Rechazo, residual de atribución; replay R1 pasa. |
| S5 I3/R3 | 383 pasan | 71 | Rechazo, orden y modo declarado; controles históricos pasan. |

Los 21 pares de contrato de S5 son sintéticos. No son 21 ejecuciones reales.
Los informes distinguen validez mecánica de evidencia aportada de demostración
de origen/discovery nativos.

## 16. Estado de los defectos a la pausa

| Registro/familia | Estado documentado |
|---|---|
| S1 clasificación tokens/UI y validador por harness/errores numéricos | Corregidos; verificados en R2 y retenidos en R3. |
| S1 excepción de rutas nativas | Corregida en R3. |
| S2 paths válidos/default preflight/inventario | Corregidos desde intento 2. |
| S2 fuentes canónicas/INDEX/manifests/publicación preparada | Corregidos y confirmados desde R3. |
| S2 referencias relativas/sufijos/apóstrofos/links Markdown vecinos | Casos históricos exactos corregidos y confirmados en R4. |
| S2 esquema relativo en texto/ángulos/código | **Abierto: KD-ADP-001**, aceptado como no bloqueante. |
| S3 | Sin nuevos hallazgos de revisión registrados. |
| S4 | Sin bloqueantes nuevos de revisión; nota menor S4-UX-N01 pendiente. |
| S5 persistencia, raw linkage, preflight y coverage | Correcciones conservadas según R3. |
| S5 cobertura y rol/paso de aprobación | Casos originales corregidos; familia de ejecución con residual de orden. |
| S5-R3-F01, orden productor/revisor/prerrequisitos | **Abierto**, bloqueante alto. |
| S5-R3-F02, `required_mode` contradictorio | **Abierto**, bloqueante medio. |
| S5-R2-N01, conteos Markdown | Corregido en intento 3, confirmado en R3. |

## 17. Límites de la información

- Este es un registro elaborado por el contexto coordinador; no una nueva
  evaluación independiente del proceso. No se lanzó otro agente para emitir
  conclusiones ni otra revisión de código para elaborar el informe.
- Los tests no se han repetido para este informe. Se citan ejecuciones históricas
  y sus evidencias, manteniendo productor/revisor separados.
- Los inputs y outputs de los hijos recogidos son los expuestos por la API
  nativa. No incluyen una reconstrucción del razonamiento interno.
- La telemetría inicial no incluye `agent_context_id` en todos sus eventos.
  Los contextos faltantes se identifican en despachos/reportes, sin insertar
  retrospectivamente ese campo en los eventos originales.
- Las variantes solicitadas, las declaradas en los informes y las observadas en
  mensajes nativos se conservan como fuentes distintas.
- No se atribuyen costes ni tokens por paso desde contadores acumulados.
- No se afirma que las reproducciones sintéticas hayan ocurrido en documentos
  canónicos o uso real salvo donde este informe lo especifica.
- No se hicieron pruebas nativas de conformidad, instalaciones reales ni
  cambios al código de producto para confeccionar este informe.

## 18. Referencias de entrada para otra sesión

Para revisar los hechos sin reanudar implementación:

1. Este documento y `CONTEXTO-PARA-OTRA-SESION.md`.
2. `evidence/execution-register.md`, para fechas/spans/despachos.
3. `evidence/dispatches-exact.json`, para el input literal de cada agente.
4. `evidence/agent-outputs.json`, para outputs y modelo por mensaje.
5. `evidence/review-reports-snapshot.json`, para cada hallazgo y su feedback.
6. `TMP/progress.md` y `DEC/pause-after-S5-review3.md`, para el estado pausado.

La existencia de este informe no autoriza reanudar S5, iniciar S6, modificar
el runtime congelado, ejecutar conformidad nativa ni hacer commits.
