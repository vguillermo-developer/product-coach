# S1 — dictamen PO tras rechazo 3

**A2 → A1: `in_scope=yes`. F001 sigue siendo un bug de S1; recomiendo corrección dirigida únicamente tras nueva continuación explícita del stakeholder vía A1, o pausar. No hay autorización para attempt 4.**

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa frozen verificada válida para este pin:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Rol/cargas y reglas operativas desde ese snapshot; prompts live no adoptados.

## Alcance e impacto

Base: lectura completa de `reviews/S1-review-3.md` y `reviews/S1-handoff-3.json`, criterios S1 y contratos PRD de receipt/replay y persistencia offline; frozen `core/delivery.md` distingue corrección existente de requisito nuevo y exige escalar el fallo repetido.

El caso A8 registra semántica completada solo en common, restaura un checkpoint anterior y repite el mismo evento con common inaccesible. `semantic_record` crea un intent nuevo antes de comprobar continuidad; `enqueue` lo acepta como prueba del original. Resultado: dos receipt/record IDs comprometidos para el mismo hecho, aunque JSONL conserva una línea. No es evidencia de duplicación en PostgreSQL.

Afecta **S1-C1/C2/C3**: replay sin duplicación, offline con pending/uncertain honestos e identidad estable/medición una vez; contratos existentes OBX-005/007/021 y Q-DUR/Q-COMPAT. Criterios intactos. No requiere nuevos datos de producto, requisito, historia, amendment ni reinicio W4.

Tanto el registro genuinamente nuevo en fallback como un replay de original desconocido deben poder conservar metadata permitida de forma segura. Si no puede probarse continuidad, puede quedar **pending/uncertain**, pero un intent candidato no puede certificar su propia identidad histórica ni justificar un segundo original comprometido. Al recuperar prueba, reconciliar con receipt/body originales, sin borrar datos ni reescribir historia legacy. No deshabilitar registro common-only seguro ni inventar garantías de recuperación universal.

## Comprobación finita propuesta, no ejecutada

1. Repetir exactamente common-only semantic completado → restauración de checkpoint anterior → caída de common → mismo invocation/event/work/actor/timestamp/body. Mientras falte prueba original: metadata segura retenida, incertidumbre explícita, ningún segundo original comprometido; al volver common: receipt/body originales.
2. Cubrir el contraste con registro nuevo permitido en fallback y recuperación de un intent original ya evidenciado: preservar trabajo sin presentar un candidato nuevo como prueba histórica. Mantener conflictos, selección segura y límites existentes.
3. Retener evidencia vigente y regresiones focales pertinentes de native ownership/checkpoints, recuperación pending, rutas utilizables, mixed ack y dominios lógico/ejecutor/nativo distintos. **F002–F005 permanecen resueltos**; no reabrir ni repetir auditorías completas sin nueva evidencia.

## Autoridad y gates

Según A8: memoria revisión **15**, tres rechazos, `repeated_failure=true`, único bloqueante **F001**. La decisión `SD-OBX-S1-BOUNDED-CONTINUATION-20261214` consumió su única corrección/review; no cubre otra. A1 debe obtener una nueva decisión explícita antes de despachar corrección/review; la alternativa es pausa manteniendo el bloqueo.

Conservar familia e historial del loop `PRD-product-coach-v4-observability-export-01/S1/W5.2`, productor `ses_d9b010c37ffe2sGI2OQ0ihKIyN` y mismo A8 no productor `ses_d9b00838cffeafL90q7Q2OhKP1`. A4 determina el parche técnico; no esperé ni consulté su diagnóstico.

El riesgo Docker aceptado no dispensa continuidad, integridad ni atribución. S1 sigue rechazada: **sin interface freeze ni inicio S2**. Este memo no es aprobación A8, aceptación de producto ni permiso de retry. Única escritura: este registro operativo PO; sin fixes, tests ni cambios de PRD/PID, historias, planes, configuración, memoria o instalación.
