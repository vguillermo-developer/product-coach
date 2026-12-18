# W4.4 — candidato para co-definición PO/TL

**Borrador A4, no plan aprobado ni go-ahead.** Work
`PRD-product-coach-v4-observability-export-01`, `2026-12-11`, mismo contexto
`ses_da4531ed9ffesQXmSRjU7NBLNr`; reanudación, no nuevo loop/replan.
Proyecto `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.

Contenido exacto: `planning/joint-plan-candidate.json`, SHA256
`458388e4b895406d360d45dc6c57acd10928afda81aeb9389d9d98a8721a2555`.
Ruta relativa a `.productcoach/tmp/PRD-product-coach-v4-observability-export-01/`.
El JSON incluye contenidos, casos/expected/verificación, boundaries, contratos,
61 estándares efectivos, trazabilidad completa y refs TL por historia.

## Cortes propuestos para que A2 confirme o ajuste

| Story / owner | Resultado sobre dependencias | Dependencias |
|---|---|---|
| S1 / A5, foundation | **F+V1 fusionados:** evidencia segura offline, reopen/status, warning global y replay acotado demostrable con receptor de contrato; v1 intacto. | — |
| S2 / A6 | Dos proyectos → receiver/PG durable → consulta SQL/Grafana; paquete, autenticación/ownership, overview/cobertura/detalle básicos. Hito consultable, no seis perspectivas completas aún. | S1 |
| S3 / A5 | OpenCode PC-only ESM nativo, accounting y binding; fixture y run propio requerido. | S1,S2 |
| S4 / A5 | Codex issuer MCP stdio/receipt/ack síncrono y siguiente request snapshot; sin Bash/transcripts. | S1,S2 |
| S5 / A5 | Copilot en sesión existente, dedup origen/parent reconciliation y coarse honesto sin unión usage→turn inventada. | S1,S2 |
| S6 / A6 | Contextos/handoffs/lifecycle y traza lógica/física: reporte explícito, SQL y perspectiva/tablas. | S2 |
| S7 / A6 | Tiempo/waits/calls: reporte, SQL y perspectiva tiempo con límites/n/missing. | S6 |
| S8 / A6 | Proceso/resultados + tokens/cohortes: fórmulas explicables, reporte compatible, perspectivas y overview equilibrado. | S7 |
| S9 / A6 | Historia/versiones/provenance y navegación completa conservando filtros/foco/as-of. | S8 |
| S10 / A5 | Import opcional idempotente y continuidad/retención >30d, moves/copies y fuente eliminada. | S9 |

Cada corte entrega un resultado propio; no historias DB/API/UI sin outcome.
**M1** verifica ocho vistas ya implementadas en sus cortes, no aplaza su valor a
una última historia. **M2** es revisión/regresión integrada, no feature faltante.

## Secuencia, ownership y evidencia

- Solo **S3/S4/S5** proponen paralelismo de código/fixtures, después de congelar
  helper/receipts S1 y setup/inventory genérico S2. Directorios/tests propios,
  registro/outbox/native-home separados; planner local obligatorio.
- Ramas/worktrees temporales declarados en JSON, **no creados**. A4 integrará
  serialmente solo bajo futura autorización/política W5. Build/install/manifest
  compartidos tienen owner S2; los adapters solo consumen esa API. Dist generado,
  nunca mantenido a mano.
- SQL, métricas, reporte y dashboards se extienden serialmente S2→S6→S7→S8→S9.
  S10 toma después sus límites concretos. Los ensayos Docker/provider/native son
  serializados y sujetos a permisos, no recursos compartidos ocultos del grupo.
- Evidencia nativa pendiente no se transforma en story completa. Tras integrar
  código/fixtures de adapters, análisis puede avanzar sobre S2 sin esperar
  proveedor; AC-012 sigue pendiente por cada harness anunciado.
- Propuesta: A8 persistente, contexto separado de productores; A7 validación
  fresca no productora; A6 captura UI real y A3 decide post-review. No agentes
  lanzados. Checks focales y de consumidores por impacto; global una vez por
  fingerprint integrado, no campaña duplicada por actor.

## Cobertura y restricciones conservadas

- **28/28 OBX, 36/36 AC, 8/8 UC** contrastados con IDs canónicos. Mapas PID→OBX→
  stories y AC→criterios/facetas/checks en JSON. Es cobertura de planificación,
  no cumplimiento probado.
- 18 filas del diccionario tienen `OBX-ORACLE-*` con expected independiente
  PO/PRD y story responsable. SQL/reporte se contrastan con esos valores; A7
  valida oráculos independientemente. Paridad de dos implementaciones no basta.
- Las ocho UIDs, filtros heredados vs foco detalle, URLs multivalor, query-as-of
  por frame, aviso coarse a scope superior, applicability/estados y tablas
  obligatorias están en C5/C6 y criterios propios. M1/VIS-01..07 requieren UI real;
  JSON/API/wireframe no prueban teclado/contraste/reflow. E2E no autorizado.
- Pins/closure por arquitectura, Grafana mitigado y obligaciones de fuentes/
  notices/replace-rebuild pertenecen a S2/C7; herramientas stdlib y receiver
  aislado, sin devdeps. Fixtures source-version no son native observed.
- W4.2 continúa **por excepción explícita**: comité `2/3`, `fail`,
  `continue-search`, QA reject intacto. Riesgo Docker aceptado sin guard extra,
  sin host changes; binding127.0.0.1/auth/ownership/fallback siguen obligatorios.
  AC-006 separa checks futuros de configuración/listeners de aislamiento efectivo
  **no verificado/riesgo aceptado**; no PASS global.
- Leído memo A2 `docker-risk-override-product-disposition.md`: disposición
  entregada, no hace falta otra elección ni W2/W3. Su registro y nota post-W3
  no aprueban contenidos de historias. Decisión durable y disposición A4
  referenciadas desde inputs; arquitectura/resolución revisadas intactas.
- Permisos futuros P-W5/P-STACK/P-NATIVE/P-PROVIDER/P-MANUAL/P-TREES separados:
  no implementación, Docker, paid/native, configuración home/global, browser
  automático ni commits implícitos. W5/W6 operarán con snapshot pin
  `537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`;
  cambios live de instrumentación serán producto, no instrucciones operativas.

## Validación del borrador y retorno a PO

JSON, referencias, cobertura, estándares, DAG y disjunción de archivos/recursos
del grupo native comprobados. Refs `story_content_ref` calculadas con el helper
real: `tl_contributions.S1..S10`, IDs `A4-W44-CANDIDATE-1-S1..S10`.
Bundle compartido:
`sha256:702ce273077c1c8f3432bc2e53d02bbe4aed82aae95bc1a433c14605b0e5aec5`.

**Admisión estricta aún pendiente:** `workflow_rules.check_plan(require_joint=True)`
devuelve exactamente diez faltas de `planning_agreement`. Es intencional: no
inventar `po_ref`, acuerdo bilateral ni schema-final PASS; no se usa `--legacy`.
Ninguna prueba de producto/stack/native/UI fue ejecutada.

A2 debe leer estos bytes, ajustar cortes/criterios/poblaciones/límites y confirmar
cada contenido final por hash. A4 recalculará los afectados y solo después
persistirá contenidos acordados en W4.5. W4.6 freshness/presentación/go-ahead
siguen pendientes. Esta entrega crea únicamente candidato y resumen, no
`stories/`, producto, PRD/PID/config, ramas o runtime.
