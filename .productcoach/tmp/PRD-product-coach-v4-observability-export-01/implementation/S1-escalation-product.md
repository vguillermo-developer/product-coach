# S1 — alcance PO de la escalación tras review 2

- Work: `PRD-product-coach-v4-observability-export-01`; Product Owner (`A2`).
- Contexto: `ses_da4e22dfcffe8V3I65O4fJHhRh`; `execution_mode=subagent`, `independence=not_required`.
- Lectura actual: `2026-12-14T10:15:05.223673+00:00`; no timestamps ni ejecución histórica reconstruidos.
- Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Raíz operativa frozen, sin cambio/refresh:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Reglas de alcance/continuidad/límites leídas allí; fuentes live solo como producto/documentación. Pin válido comunicado por A1.

## Decisión de alcance: **in_scope = yes**

**F001 y F005 son defectos de implementación de obligaciones ya acordadas en S1, no requisitos nuevos. Recomiendo a A1 proponer una continuación correctiva dirigida, con estrategia finita y mismos productor/reviewer/loop. La decisión del stakeholder para continuar esta escalación aún no se ha obtenido.**

No hace falta más información de producto, PRD/PID amendment, nueva historia, cambio de criterios, W4/readiness/committee adicional ni ampliar el riesgo aceptado. A4 resuelve el diagnóstico técnico en paralelo; este documento no prescribe ni aprueba su parche.

## Evidencia exacta y aceptación afectada

Leídos `reviews/S1-review-2.md` y **`reviews/S1-handoff-2.json`** (nombre real del handoff), historia S1 y contratos PRD de identidad, contexto y persistencia. Review-memory leída en revisión **12**.

- Review SHA256: `2fba9671bd28598613bff9925bdd6a0426dd45547d184837850001ea418c9e9e`.
- Handoff SHA256: `07fff2e129d92cdbcda2d5552da2605f6983ef8bcd320c4a8a6c16045580ffa4`.
- S1 acordada: `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`; criterios **S1-C1/C2/C3** intactos.

| Hallazgo | Obligación existente y consecuencia |
|---|---|
| **F001**, reiterado, bloqueante | S1-C1/C2/C3; OBX-004/005/007/016/018/021; C1/C3 y Q-DUR/COMPAT/LIGHT. PRD §Correlation and context exige receipt/identidad estable y replay; §Common root permite ledger común **o** fallback de proyecto permitido, sin fusionar proyectos. Según reproducción A8, recuperar A deja el checkpoint equivocado para B; el replay de la misma fuente en B cambia record/time. Además, falla registro pese a common ledger utilizable cuando solo el path del proyecto es inutilizable. Esto impide la continuidad local prometida antes de transporte, no solo una mejora futura del backend. |
| **F005**, nuevo y bloqueante | S1-C1/C3; OBX-001/004/021/023; C2 y Q-HONEST/COMPAT. `agent_context_id` significa contexto ejecutor según schema frozen v1; PRD línea 639 separa contexto/sesión nativa, pack lógico y actor. Exigir igualdad del pack con el ejecutor rechaza metadata válida o empuja a falsearla. Suprimir el pack conocido o copiar el executor ID no cumple aceptación. OBX-022/AC-014/028 son trazabilidad contextual posterior, no criterios nuevos añadidos a S1. |

Las limitaciones previstas de captura incompleta, identidad unresolved o pérdida **antes de persistencia** no autorizan cambiar un receipt ya persistido al repetir la misma fuente, colocar hechos de B en el checkpoint de A, inutilizar una ruta común válida ni colapsar identidades conocidas distintas. Tampoco se exige durabilidad universal, PostgreSQL, captura nativa o UI real para cerrar estos bugs locales.

## Verificación finita recomendada, solo tras autorizar continuación

1. **F001 positivo cross-project:** A→B→reabrir B→observar hecho nativo registrado de B→common inaccesible→replay en fallback B. Conservar receipt/record ID/observed time originales y una sola medición lógica; demostrar que el hecho de B no se checkpointa en A. Contar/inspeccionar registros por proyecto, no solo exit0.
2. **F001 rutas independientes/negativos:** common-only utilizable con path de proyecto denegado debe conservar registro permitido, con degradación/identidad honestas; B-fallback-only debe funcionar según contrato. Si una copia no pudo escribirse, no afirmar continuidad recuperable inexistente. Retener negativos de alias/intent conflict y privacidad, ubicaciones conocidas sin escanear ajenas, ack/cursor/leases y límites de batch/progreso.
3. **F005 positivo:** misma asociación válida de proyecto/work/workflow/actor/step/runtime con pack lógico, ejecutor y sesión nativa **distintos**, conservando cada valor conocido. No inferir creación/reutilización por rol ni igualdad por formato UUID.
4. **F005 negativos/regresión:** rechazar contradicciones reales dentro del dominio correspondiente; preservar checks corregidos work/workflow/actor/step/runtime y confianza del issuer. Corregir el test que codifica la igualdad falsa, no debilitar validaciones legítimas para conseguir verde.
5. A4 selecciona checks focales y consumidores afectados; el A8 persistente verifica el delta/pendientes/regresiones plausibles con evidencia válida reutilizable. **F002–F004 siguen resueltos** según review 2: no reabrirlos sin evidencia nueva ni repetir su auditoría completa por rutina. Baseline ignore/inventario S2 siguen separados; global aplicable aún debe quedar probado antes de QA.

Son comprobaciones locales de contratos con metadata/fixtures, no permiso para nuevas llamadas nativas/provider, Docker o navegador. A2 no ejecutó reproducciones, suites ni otra revisión técnica.

## Recomendación a A1 y límites actuales

- Conservar `repeated_failure=true`, categoría `code_defect`, familia original F001 y loop `PRD-product-coach-v4-observability-export-01/S1/W5.2`; F005 se vincula como regresión distinta, no como reset. El primer arreglo cubrió casos de un proyecto, pero no cerró la continuidad cross-project/ruta única utilizable: esa es la obligación pendiente para la escalación.
- **Solicitar decisión de continuación correctiva acotada**, no aprobación de nuevos requisitos ni aceptación tácita de los bugs. Si se autoriza, enlazar la referencia de autorización en el mismo loop antes de despachar el arreglo y posterior review. **No programar automáticamente attempt 3.**
- Mantener productor `ses_d9b010c37ffe2sGI2OQ0ihKIyN` y reviewer no productor `ses_d9b00838cffeafL90q7Q2OhKP1`, historial/prior_attempts y evidencias. No consulté ni lancé otro reviewer.
- S1 continúa rechazada/bloqueante según review 2; no interface freeze, inicio S2, QA, aprobación de producto o corrección demostrada por este memo.
- El riesgo Docker ya aceptado cubre solo su aislamiento de plataforma: **no se extiende a pérdida/corrupción de metadata, continuidad rota o atribución falsa**. No reabrir esa pregunta ni usarla como waiver de F001/F005.

Única escritura: este artefacto operativo PO bajo `implementation/`. PRD/PID, historias/plan, código/configuración, permisos, memoria de review y snapshot permanecen sin cambios por esta actuación.
