# A4 — escalación técnica S1, rechazo W5.2 attempt 2

**Recomendación para A2/A1: continuación explícitamente autorizada de una
corrección acotada de F001/F005 y revisión del delta por el mismo A8.**
Este documento diagnostica y propone; **no autoriza fix, tercer review,
freeze de S1, inicio de S2 ni avance de estado**.

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa exclusiva:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Rol/loads, delivery/continuidad, límites, W5 y telemetría son congelados;
fuentes live son producto/evidencia. A4: `ses_da4531ed9ffesQXmSRjU7NBLNr`.

## Evidencia y continuidad

Leídos completos `reviews/S1-review-2.md` y `reviews/S1-handoff-2.json`
(rutas relativas al directorio temporal de este work); review-memory rev12
retiene `repeated_failure=true`, dos rechazos, `action=escalate`.
Loop único: `PRD-product-coach-v4-observability-export-01/S1/W5.2`;
familia `obx-shared`. **OBX-S1-F001** permanece bloqueante en
`fallback-ledger-continuity`; **OBX-S1-F005** es el nuevo bloqueante relacionado.
**F002/F003/F004 siguen resueltos** según A8; no se reabren por este diagnóstico.
Productor: `ses_d9b010c37ffe2sGI2OQ0ihKIyN`;
A8 persistente no productor: `ses_d9b00838cffeafL90q7Q2OhKP1`.

Identidad comprobada con helper congelado: handoff estricto OK; plan SHA256
`95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`;
S1 content_ref `sha256:6b1afcaa9f893a266dc95ca1eefb50d68982358676c292d50e8c4853d4b27d90`.
A8 verificó 15/15 targets y fingerprints de fix1: **no faltó ejecutar el
fix entregado**. Sus reproducciones y resultados se reutilizan, no se repiten.
Confianza técnica alta: las rutas de código y los oráculos de tests explican
ambos resultados; no falta una API ni información del stakeholder.

## Por qué el primer fix no cerró la obligación

**F001 — estado de recuperación confundido con ownership de escritura.**
`open_state` coordina B y después `recover_known` llama `coordinate(A)`,
dejando A como `peer_path`/alias `continuity`
(`observation_state.py:121-157,383-434,892-908`). `enqueue` copia al peer
actual (`:327-330`), no al checkpoint propietario de la observación.
`semantic_record(project,...)` vuelve a coordinar el proyecto, ocultando ese
estado residual en casos semánticos; `observe(state,...)` valida scope pero
no restablece el destino (`observability.py:249-264,565-573`).
El test semántico de un proyecto y el test de rotación que solo inspecciona
lo recuperado no prueban **la siguiente escritura nativa de B tras recuperar A**.
Por eso el replay en fallback B no encuentra el original y admite otro ID/time.

El mismo diseño convierte el checkpoint complementario en requisito:
`State(peer_path)` puede fallar antes de devolver un common utilizable;
`invoke` coordina antes de su manejo de identidad degradada (`:195-205`).
La disponibilidad especificada «common **o** fallback permitido» pasó a
«ambos escribibles». No es un fallo de proveedor ni de rendimiento.

**F005 — igualdad entre dominios que el contrato separa.**
`observability.py:292-302` compara logical_context_id con agent_context_id.
El segundo identifica al ejecutor semántico; no al paquete lógico ni a la
sesión nativa (v1 schema; PRD línea639; arquitectura §13 PO-2).
`S1-fix1-contract-delta.md:48-56` hizo explícita esa suposición equivocada y
`test_state.py:281-314` la convirtió en oráculo verde: fabrica igualdad y
rechaza la diferencia. No demuestra el contrato de producto. Corregir ese
oráculo no debilita los checks genuinos de F002.

## Arquitectura correctiva finita propuesta, solo tras autorización

**Sí cabe íntegramente dentro de los boundaries actuales de S1.**
Objetivos: `tools/observation_state.py`, `tools/observability.py` y los tests
S1 `test_state.py`, `test_delivery.py`, `test_identity.py` afectados.
No requiere schema/API pública nueva, dependencia, servicio, migración
destructiva, cambio de requisitos/criterios, nueva historia ni otro acuerdo
PO/TL de historias. A2 evalúa scope por separado; no se inventa su decisión.

### F001: separar destino activo, fuente de recuperación y evidencia durable

1. **Destino explícito estable:** mantener por operación el proyecto/checkout,
   namespace y ledger propietario probados. Una selección de recuperación NO
   cambia ese destino. Usar un handle/conexión de recuperación separado y de
   vida acotada para el ledger registrado seleccionado; no reutilizar el alias
   mutable de escritura. Cerrar ese handle en éxito/error/timeout sin cambiar B.
   No basta un `coordinate(B)` añadido solo al final de la ruta feliz.
2. **Lookup y copia por ownership:** leer el original de main y del checkpoint
   correcto antes de admitir un replay con nuevos ID/time. En `observe`,
   binding/snapshot e invocación privada determinan el scope, nunca cwd,
   tiempo ni «último peer». Verificar propietario de cada fila al copiar
   observations, aliases/mappings, intents, bindings y snapshots. Recuperar A
   hacia common es válido; copiar sus hechos al checkpoint B o usar A como
   prueba de un receipt B no lo es. Los batches comunes pueden contener varios
   proyectos: checkpoint/ack/cursor de cada fila solo en su ledger propietario,
   no todos en el checkpoint de la invocación que ejecuta sync.
3. **Dos rutas independientes de disponibilidad:** seleccionar un ledger
   utilizable sin que la inicialización/coordinación del otro lo invalide.
   Con ambos disponibles, conservar el commit local coordinado FULL/DELETE
   existente para hechos de ese propietario. Si falla el peer antes del commit,
   rollback/descartar la coordinación fallida y usar el ledger viable, con
   degradación explícita de cobertura; jamás presentar un commit parcial como
   doble checkpoint. Reconciliar un resultado ambiguo por su clave estable
   antes de reintentar, sin emitir otra identidad. Mantener el rechazo seguro
   de conflictos y perfiles incompatibles: no convertirlos en vacíos.
4. **No prometer datos físicamente inaccesibles:** common-only permite registro
   durable en common; si el JSONL del proyecto no puede escribirse, el registro
   combinado conserva intent/receipt pending, no finge completar ese append.
   Project-only usa el checkpoint B autorizado, no A. Un receipt previamente
   checkpointed en B debe sobrevivir a la caída de common. Si el único original
   está inaccesible y no puede probarse continuidad, indicar incertidumbre/
   pending y no generar un segundo receipt como si fuera el original.
5. **Conservar controles existentes:** known locations/cursor de rotación
   persistentes y justos, ubicación ausente retenida sin recrearla ni escanear,
   recuperación de una ubicación y batch/progress budgets existentes;
   aliases conflictivos y parcial→completo solo con prueba concordante.
   Preservar cuerpos/provenance/receipt/tiempos originales, estados pending/
   blocked/uncertain, leases vigentes/expiradas, backoff y ack durable antes
   del cursor, sin saltar pendientes anteriores. Copiar no es ack.
   Status/backlog as-of deduplicado y unknown si falta cobertura; no borrar
   evidencia, ni globalizar warning-ack fallback. Paths/aliases privados,
   allowlist antes de persistir, sin daemon, sleeps, nuevas búsquedas o datos raw.

### F005: validar por dominio, sin inventar una asociación nueva

- Conservar `event.agent_context_id` como ejecutor; `binding.logical_context_id`
  como pack lógico; native source/session/thread/request como dominio nativo.
  Tres UUID diferentes pueden ser válidos; igualdad accidental tampoco prueba
  vínculo. No quitar metadata conocida, renombrarla ni sustituirla para pasar.
- El event v1 no aporta un hecho de pack lógico: no deducirlo de su executor.
  Validar formato del pack suministrado y, donde exista, concordancia con
  binding/intent/snapshot lógico registrado para esa misma clave. Si no hay
  segundo hecho del mismo dominio, no inventar una igualdad cruzada.
- Mantener antes de los commits los checks F002 de project/invocation, work
  normalizado, workflow, actor, step span/parent y runtime/role contract.
  Replay de la misma clave conserva los hechos del ejecutor y del binding.
  Un conflicto lógico real contra evidencia registrada rechaza sin sobrescribir.
  No cambiar verificación de issuer/ack/dispatch ni ampliar atribución nativa;
  actor preciso sigue requiriendo snapshot probado.

## Estrategia positiva/negativa y oráculos de salida

Tests offline públicos con raíces explícitas de scratch, sin Docker/proveedor:

| Caso finito | Resultado exigido |
|---|---|
| A→B→reopen-B, forzando recuperación de A; registrar binding B y `observe` nativo B válido; caída de common; reopen fallback B y replay misma measurement/source/revision con ID/time candidatos distintos; restaurar common y reabrir | Desde antes de la caída: fila B en checkpoint B, ninguna fila B en A. Replay devuelve exactamente record_id, observed_at, cuerpo/provenance y receipt/binding originales; una identidad del hecho al recuperar, sin ack ni cursor fabricados. |
| Repetir selección de A con A ausente/busy o interrupción de recuperación; luego escritura B | Destino B inalterado también en error; ubicación A retenida/unknown, no recreada. Mismas claves aparentes en A/B no fusionan namespaces ni receipts. |
| Common escribible, solo `.productcoach` B denegado/inutilizable | `open_state` no desecha common; invoke/observación válida persisten allí con identidad probada o unresolved honesto. Sin doble checkpoint pretendido; semantic intent pending si JSONL falla. |
| Common inutilizable, solo B escribible; fallback-first y common→fallback→common | Registro/reopen/replay en B estable con evidencia disponible; common recupera originales al volver. No requiere escribir A ni confirmar warning global desde fallback. |
| Fallo antes/después de commit coordinado, intent parcial y ack local; además ambos roots denegados | Sin nuevo receipt por resultado ambiguo; reconciliación probada o pending. Sin cursor antes del ack ni antes de pendientes previos; leases/backoff/aliases conservados. Ambos denegados: pending/error explícito, nunca durable-success. |
| Pack lógico L, ejecutor E, sesión nativa N conocidos, L≠E≠N; matching work/actor/step/runtime; replay/reopen | Registro válido, IDs originales preservados en sus campos; no «arreglar» L=E ni omitir L. Ausencia de L queda desconocida, no se rellena con E/N. |
| Mismo event/intent/binding/request con conflicto en su propio dominio | Cambio de executor del mismo evento, pack contra binding lógico ya registrado o sesión contra binding/snapshot probado rechaza con conflicto seguro, sin sobrescribir evidencia. No rechazar L≠E como supuesto conflicto. |
| Regresiones focales por impacto | Retener negativos genuinos F002 work/workflow/actor/step/runtime y originales F001 semantic replay/alias/intent/budget; mantener F003 framing y F004 listas tipadas. Reusar evidencia aún válida; refrescar solo checks cuyos inputs cambien, no reabrir hallazgos resueltos sin nueva evidencia. |

El primer caso debe fallar rojo contra fix1 antes de la futura corrección;
igual para L≠E. Expected IDs/receipts salen de la primera persistencia de las
fixtures, no de normalizadores que reescriban el oráculo al replay.
Controlar filas por namespace en **ambos checkpoints**, no solo totals common,
y assertions exactas antes/después de caída/restauración. Los límites de batch,
progreso y backlog existentes se mantienen; no hay campaña exploratoria nueva.
Entrega futura: diff concreto, rationale F001/F005, resultados esperados/
observados y fingerprint de inputs actuales para el mismo reviewer.

## Disposición propuesta y límites de decisión

| Opción para A1 presentar tras evaluación A2 | Consecuencia |
|---|---|
| **Recomendada: autorizar explícitamente la corrección acotada anterior y review del delta por el mismo A8** | Habilita solo ese trabajo, no acepta los defectos. Misma S1, F001/familia, F005 y loop; conservar dos rechazos, evidencia y resoluciones. La referencia de autorización debe acompañar el loop y la siguiente entrega; no iniciar automáticamente attempt3. |
| Aceptar riesgo de los defectos sin corregir (**no recomendado**) | Deja posible duplicación/pérdida de continuidad y rechazo de metadata válida. No convierte criterios en PASS ni sustituye invariantes, independencia o aceptación del producto; no habilita S2 automáticamente. Es distinto de una excepción de continuación por límite, y distinto del riesgo Docker existente. |
| Pausar | S1 permanece rechazada/bloqueante, S2 no inicia; conservar código, evidencia y loop para decisión posterior, sin reset. |

La continuación por repetición requiere decisión explícita stakeholder vía A1,
conforme a límites/continuidad congelados; si se registra como excepción de
continuación (`user-risk-override`), su alcance es **el loop**, no aceptación
de F001/F005 ni relajación de sus criterios. El go-ahead general W5 no basta.
A2 determina scope; A4 propone solución técnica; A1 recoge y registra la
decisión. No se pide información nueva ni se formula aquí pregunta al
stakeholder. No hay necesidad técnica de reaprobar la historia bug-only.

**Actual:** diagnóstico solamente, sin tests nuevos de producto, fix, agentes,
polls, tercer review ni cambios de plan/progreso/PRD/PID/core/config.
Global ignore/inventory sigue pendiente por su disposición separada.
Telemetría propia A4: span `w52-a4-s1-escalation-20261214-01`, parent
`w52-a8-obx-s1-02`, inicio `838bc3b5a7984b668c862bfe34ddc9ca`;
fin `f3b1e3a469174c54b9baa702c3d85b49`, outcome `escalated`,
ambos aceptados por el helper congelado sin errores, uso `unavailable` sin
conteos. No se reconstruyen tokens ni decisiones ajenas. A8 conserva su gate:
sin aprobación real y posterior freeze no se inicia S2.
