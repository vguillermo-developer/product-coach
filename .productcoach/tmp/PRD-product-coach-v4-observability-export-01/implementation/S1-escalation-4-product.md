# S1 — dictamen PO tras rechazo 4

**Product Owner (A2) → A1: `in_scope=yes`. F001 sigue siendo un defecto de S1. Recomiendo continuación correctiva unificada y acotada solo tras nueva autorización explícita del stakeholder vía A1; alternativa: pausa manteniendo el bloqueo. No autorizo attempt 5 ni acepto el defecto como riesgo.**

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa frozen:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Reanudación del mismo dictamen el 2026-12-16 tras interrupción por uso; pin válido confirmado por A1. Sin nueva investigación, loop ni instrucciones live.

## Alcance e impacto

Base ya leída: `reviews/S1-review-4.md`, `reviews/S1-handoff-4.json`, criterios S1, contratos PRD, reglas frozen de alcance/continuidad y decisión de continuación consumida.

El guard de originalidad funciona con work UUID, pero normalizar el nombre canónico PRD persiste **W2 antes del guard**. Con checkpoint antiguo y upstream inaccesible, el replay queda honestamente pendiente, sin nuevo receipt/intent/observación; aun así deja W2 distinto del W1 original. Restaurar common falla `identity_conflict` y no recupera receipt R, observación/body O e identidad work W1 originales. JSONL conserva una línea: eso no demuestra recuperación correcta.

Es la obligación existente de continuidad estable proyecto/work/evento/alias/receipt y recuperación de **S1-C1/C2/C3**, Q-DUR/Q-COMPAT. Nombre canónico y UUID son entradas soportadas; componer el fallo con ambas no añade criterios. No requiere nuevos datos de producto, requisito, historia, amendment ni reinicio W4.

## Recomendación y comprobación finita

Apoyo como dirección la propuesta A4 de **preflight unificado de identidad y admisión de escrituras durables**, no otro parche aislado. A4 determina su diseño y límites técnicos; este apoyo de alcance no certifica el arreglo.

- Verificar la secuencia exacta common-only canónico → checkpoint anterior → common inaccesible → mismo evento → restauración, inspeccionando aliases además de intents/receipts. Reabrir durante y después: no persistir un alias rival bajo incertidumbre; recuperar exactamente R/O/W1 y tiempo originales al volver la prueba.
- Mantener controles UUID y canónico prerregistrado, registro legítimamente nuevo en fallback, common-only seguro y recuperación de parciales admitidos/legacy. Con original desconocido, conservar metadata/source permitidos y pending/uncertainty explícitos, sin falsa identidad comprometida.
- Preservar conflictos reales y evidencia: no sobrescribir mappings, borrar W2/datos, reescribir historia, sustituir identidad por hash ni debilitar privacidad, selección segura o límites. Retener regresiones focales pertinentes de ownership/delivery y **F002–F005 resueltos**, sin reabrirlos sin evidencia nueva.

## Autoridad, consecuencias y conservación

Según A8: memoria **17**, **cuatro rechazos**, `repeated_failure=true`; **F001 único bloqueante**. `SD-OBX-S1-SEMANTIC-REPLAY-CONTINUATION-20261215` consumió su única corrección/review. Otra requiere decisión explícita nueva vía A1; esta reanudación del memo no la concede ni reinicia contadores.

Conservar loop `PRD-product-coach-v4-observability-export-01/S1/W5.2`, productor `ses_d9b010c37ffe2sGI2OQ0ihKIyN` y mismo A8 no productor `ses_d9b00838cffeafL90q7Q2OhKP1`, historial y autoridades previas. S1 sigue rechazada: **sin interface freeze, S2 ni QA**. Pausar conserva el defecto de recuperación y esos bloqueos; no equivale a deferral o aceptación. Ningún riesgo Docker aceptado dispensa continuidad, integridad o atribución.

Warnings/fallos conocidos de ignore/layout e inventario S2 siguen separados; no hay global PASS. Conforme a `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/closure-evidence-retention.json`, preservar tmp/exchanges/decision logs/telemetry y evidencia histórica, incluso tras aceptación/DONE, sin purga normal ni reconstrucción de datos faltantes.

Única escritura: este dictamen operativo PO. Sin fixes, tests, cambios de definición/plan/configuración, ejecución externa ni aprobación de review.
