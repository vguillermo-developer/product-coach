# Plan de implementación — listo para presentación W4.6

**W4.5 completado.** Diez historias con contenido aprobado por PO y TL,
persistidas y validadas estrictamente. **No se ha autorizado W5 ni completado
freshness/go-ahead W4.6.** A2 comprobará freshness y A1 presentará el plan.

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.

## Qué se propone construir

Una stack local de **tres componentes: receiver aislado → PostgreSQL → Grafana**.
El trabajo continúa offline: metadata segura durable, estado visible y replay
acotado sin daemon transportador. Ack solo tras commit final atómico con dedup.
Se preservan JSONL/validate/reporte actuales y los pins/mitigaciones/licencias
exactos revisados; ningún paquete de servicio se instala en tooling stdlib.

| Orden / historias | Resultado |
|---|---|
| S1 | Evidencia segura offline, reopen/status, identidad y replay; foundation con valor propio. |
| S2 | Ingesta durable real y consulta Grafana de dos proyectos, paquete y vistas básicas. |
| S3 / S4 / S5 | Captura nativa específica OpenCode / Codex / Copilot, con fuente/binding y limitaciones explícitas. |
| S6 | Contextos/handoffs/lifecycle y tablas de traza lógica/física. |
| S7 | Tiempo/waits/llamadas sin sumar concurrencia como wall time. |
| S8 | Proceso/resultados junto a tokens, fórmulas/cohortes y reporte compatible. |
| S9 | Historia/versiones y recorrido con filtros/foco/as-of conservados. |
| S10 | Import opcional idempotente y continuidad/retención de historia. |

Solo S3–S5 proponen trabajo de código/fixtures paralelo, tras contratos S1/S2
estables, con archivos y scratch resources disjuntos. Integración generada,
SQL/reporte/métricas/UI compartidos y ensayos Docker/provider/native se serializan.
Ramas/worktrees están **declarados, no creados**; no hay commits ni cambios globales.

Ocho vistas suministradas: resumen, proceso, tokens, contextos, tiempo, historia,
cobertura y detalle. Fuente/coverage/attribution, n/N/null, coarse excluido y
estados permanecen visibles; solo metadata, nunca contenido de conversaciones.
Los 18 oráculos de métricas son independientes de SQL/reporte. M1/M2 comprueban
composición/regresión de valor ya entregado, no esconden una última feature.

## Evidencia, riesgo y permisos que deben presentarse

- Cobertura de planificación: **28 requisitos, 36 AC, 8 UC**. No son pruebas
  ejecutadas. Captura nativa AC-012 exige cada run autorizado real, no fixtures
  ni integración que solo devuelva unavailable.
- A6 capturará UI implementada, A3 decidirá post-review y A7 validará desde
  contexto fresco no productor; A8 conservará revisión de código separada y
  persistente. Teclado/contraste/targets/reflow requieren evidencia manual real.
- Se conserva la decisión **Aceptar el riesgo Docker**:
  `SD-OBX-DOCKER-ISOLATION-RISK-20261210`. No se añade el guard Engine/red
  rechazado. Binding `127.0.0.1`, autenticación/ownership y privacidad siguen;
  aislamiento efectivo **no verificado/riesgo aceptado**, no AC-006 PASS.
  Comité permanece `2/3`, `fail`, `continue-search`, QA reject; no unanimidad
  fabricada ni nueva pregunta sobre el mismo riesgo.
- A1 debe distinguir autorización W5 y tests stdlib de permisos posteriores
  para pull/build/ejecución de stack propia en scratch, setup/discovery nativos
  y provider/paid runs. Acceso UI manual requiere operador autorizado.
  **Browser/E2E automático no está autorizado.** Tampoco instalación real
  home/global, cambios de host/provider/credenciales/trust, pushes o commits
  en la rama del usuario. La política temporal de worktrees/commits W5 exige
  su autoridad correspondiente; nada se ejecutó aquí.

## Artefactos y validación

Bajo `.productcoach/tmp/PRD-product-coach-v4-observability-export-01/`:
- `stories/S1.json` … `stories/S10.json`: `planning_version=2`, acuerdos
  genuinos A2/A4 y `status=pending` de implementación.
- `stories/execution-plan.json`: contenidos y bundle/mapas/recursos/permisos.
- `planning/plan-persistence-result.json`: refs de aprobación, hashes por
  archivo/contenido y resultados reales de validación.

Hash del plan final:
`ae10a33f5f5e1606f076811c743d09f886beab5f7ee5e390dde582f71fdb60b7`.

Cada historia: validator `story.v1` **OK** (10/10).
`python3 -B tools/delivery.py plan --input <stories/execution-plan.json>`:
**`{"valid":true,"errors":[]}`**, strict joint por defecto, sin `--legacy`.
DAG, límites paralelos/recursos, criterios/refs/estándares y acuerdos comprobados.
Los `story_content_ref` coinciden con A2 y TL; candidato original
`458388e4…` y arquitectura/resolución revisadas permanecen intactos.

W5/W6 operarán con snapshot pin
`537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`,
no instrucciones live en cambio. No hubo refresh, implementación ni ejecución
de stack/native/browser en esta persistencia.
