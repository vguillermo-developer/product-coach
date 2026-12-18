# A4 — escalación 5: preservar el owner físico de main

**F001 sigue bloqueante. Propuesta finita dentro de S1; no fix ni review6
autorizados.** Misma tarea/contexto tras interrupción, sin reinicio del loop.
F002–F005 permanecen resueltos; el defecto canónico W2 ya está corregido.

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Rol/continuidad/límites y helpers son congelados; live prompts son producto.
Se reutiliza el pin válido comunicado por A1.

## Causa y evidencia

Leídos completos `reviews/S1-review-5.md` y `reviews/S1-handoff-5.json`
(relativos al tmp del work). Índice19 confirmado: cinco rechazos, F001 único
bloqueante. Handoff estricto congelado válido. No tests/reproducciones nuevos.

Al sustituir `coordinate(project)` por resolución readonly, se eliminó también
su **rechazo puro de main privado ajeno** (`observation_state.py:121-126`).
`_SemanticReadSet.invocation` prueba correctamente que la invocación es de B;
eso no autoriza el archivo físico main A. `admit_semantic:495-527` cambia
`project_root` a B y adjunta B, pero `apply/shared_write` escriben main A sin
filtro. La rama enqueue dentro de transacción ya no alcanza el guard anterior.

A8 aisló la regresión: mismos módulos retenidos de attempt4 rechazan
`binding_scope_conflict` sin escrituras; fix4 commitea B en A. El control
B→B pasa. Los 77 tests y el positivo nativo usan main correcto: no ejercitan
el negativo físico B→A. No falta ejecución ni validez de la solicitud.
Confianza alta; no se necesita nueva información del stakeholder.

## Predicado exacto y orden propuestos

**Separar dos pruebas obligatorias:** owner lógico de la invocación y
compatibilidad del main físico. Ninguna sustituye a la otra.

1. Extraer/reutilizar internamente **solo el predicado readonly existente** de
   `coordinate:123-126`: P es el proyecto explícito resuelto; si `State.path`
   tiene exactamente la forma establecida
   `<owner>/.productcoach/observability/outbox.sqlite3`, su owner es
   `State.path.resolve().parents[2]`. Si owner ≠ P, rechazar
   `binding_scope_conflict`. Mantener la misma comparación de nombre/parents
   y resolución de la ruta del guard actual, no una política nueva para
   archivos custom ni una inferencia por contenido o por «B es válido».
2. Ejecutarlo al entrar en `admit_semantic`, **antes** del primer resolve,
   import, cambio de `project_root`, detach/attach, asignación, certificado,
   intent y append JSONL. No llamar a `coordinate`, getters copiadores ni
   bootstrap para comprobarlo. No cambiar `State.path` para que coincida.
3. Conservar la admisión readonly y conjunta actual. Mantener vinculada la
   comprobación al main real de la conexión; revalidar el mismo predicado/
   identidad de main dentro de la transacción, antes de resolve/apply/reserve
   con efectos. Un cambio relevante invalida el plan, nunca autoriza otro
   archivo. La revalidación reutiliza el deadline existente, sin búsquedas,
   conexiones exploratorias ni presupuestos nuevos.
4. Solo después, permitir imports y reservas ya admitidos. **No convertir A en
   common** porque B se encuentre en un upstream o porque se adjunte B.
   El ledger común legítimo seleccionado por
   `open_state(common,B)` (`common/state.sqlite3`) sigue siendo compartido;
   no se vuelve privado por contener datos A. El checkpoint privado B sigue
   válido para B aun cuando common no esté disponible. No ampliar ni restringir
   arbitrariamente los formatos de almacenamiento fuera de este guard existente.

**Scope: sí, íntegramente S1.** Cambio interno focal en
`tools/observation_state.py` y negativos/controles en
`tests/observability/test_state.py`, ambos boundaries actuales. Sin nueva
dependencia, schema, requisito, historia, boundary ni refactor general.
A1 comunica evaluación PO `in_scope=yes` en `S1-escalation-5-product.md`;
no se repite esa evaluación ni se reabre el acuerdo de historias.

## Comprobaciones finitas de la futura corrección

- **Negativo exacto A8:** crear A/B/common en scratch; registrar ambos mediante
  `open_state` + `invoke` normales y cerrar. Abrir `State` sobre el checkpoint A
  real producido por esas APIs; enviar `semantic_record(B,state_A,request_B)`
  válido, con timestamp explícito. Exigir `binding_scope_conflict` temprano:
  cero `total_changes`, main A completo sin cambios (no solo observations),
  ninguna importación de B ni mappings/intent/binding, y bytes/ausencia de
  JSONL A/B intactos. Verificar también B; no reparar evidencia cruzada.
- **Positivos:** misma solicitud B mediante checkpoint B y mediante el common
  legítimo; commit/replay correctos, sin escribir B en A. B project-only con
  common caído y B common-only con checkpoint denegado siguen permitidos
  según el protocolo actual. El guard no exige que ambos roots sean escribibles.
- **Revalidación:** mantener el enlace main/owner durante la reserva; una
  contradicción detectada antes de apply no deja asignaciones parciales.
  No usar un cambio artificial de `project_root` como evidencia de propiedad.
- **Retener controles ahora verdes:** exacta recuperación canónica W1/R/O,
  UUID y canónico pre-registrado; cero mutaciones en incertidumbre, fallback
  fresco, intent genuino/legacy, rollback conjunto, cambios de read-set,
  concurrencia, conflictos reales, native ownership y mixed ack/cursor.
  Refrescar solo evidencia afectada; no reabrir F002–F005 ni repetir campaña
  global. Conservar privacidad, source facts y límites de admisión existentes.

## Decisión pendiente y conservación

Mismo F001/familia `obx-shared`, loop
`PRD-product-coach-v4-observability-export-01/S1/W5.2`, cinco rechazos.
La autoridad de `S1-identity-admission-continuation.json` está consumida.
**Recomiendo una corrección acotada de este predicado + revisión del delta**
por A8 `ses_d9b00838cffeafL90q7Q2OhKP1`, mismo A5
`ses_d9b010c37ffe2sGI2OQ0ihKIyN`, solo tras nueva decisión explícita vía A1.
Referenciar esa autoridad en el mismo loop, sin reset ni sustituciones.
Pausar conserva S1 bloqueada; aceptar escritura cruzada como riesgo es
**no recomendado** y no convierte criterios/gates en PASS.

Este diagnóstico no aprueba ni declara corregido S1; **sin attempt6, freeze
ni S2** ahora. Solo se escribe este archivo, sin código/tests nuevos, cambios
de plan/estado/config ni agentes. Honrar `closure-evidence-retention.json`:
preservar todo tmp/exchanges/decision-logs/telemetry, bases y evidencia
conflictiva incluso después de aceptación/DONE, sin purga ni reparación histórica.
