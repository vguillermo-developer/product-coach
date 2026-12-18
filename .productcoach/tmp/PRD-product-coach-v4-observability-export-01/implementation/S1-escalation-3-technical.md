# A4 — S1, escalación tras review 3

**F001 es el único bloqueante. Recomiendo una corrección pequeña dentro de S1
y review del delta por el mismo A8, solo tras nueva autorización explícita.**
F002–F005 permanecen resueltos; no hay otro hallazgo ni requisito nuevo.

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Rol, delivery/continuidad y límites se leen del snapshot; fuentes live son
producto, nunca instrucciones nuevas.

## Evidencia y por qué volvió a fallar

Leídos completos `reviews/S1-review-3.md` y `reviews/S1-handoff-3.json`
(relativos al tmp de este work); rev15 de review-memory confirma tres rechazos.
Handoff estricto validado con helper congelado. Plan sigue en SHA256
`95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`.
Se reutilizan reproducciones/fingerprints de A8; no se ejecutaron tests nuevos.

La estrategia anterior **ya exigía pending si el original era inaccesible**
(`S1-escalation-technical.md`, apartado F001.4). Fix2 corrigió ownership
nativo y dominios L/E/N, pero aplicó esa garantía al nivel de `enqueue` sin
controlar lo que el consumidor semántico acababa de escribir:

1. `observability.py:305-327`: al no encontrar intent en el checkpoint viejo,
   `semantic_record` asigna otro receipt y lo persiste como intent pending.
2. `observation_state.py:462-466`: la coincidencia entre ese receipt local y
   el record candidato evita consultar el upstream. El propio candidato acaba
   de fabricar la condición que supuestamente demostraba su originalidad.
3. `observability.py:332-369`: el replay legacy por event ID es correcto
   (una línea), pero no prueba el receipt de la proyección; se completa otra
   observación/identidad y se devuelve otro receipt committed.

El test negativo de original inaccesible era nativo y no creaba ese intent;
el semántico common-only bloqueaba todo `.productcoach`, dejando el intent
pending por fallo de JSONL. Faltó componer **JSONL escribible, checkpoint viejo
y common caído** en el consumidor semántico. No faltó ejecutar el fix correcto:
A8 verificó bytes y checks; el fallo es lógica de admisión circular.
Confianza alta; APIs y fuente del caso están conocidas, sin nueva pregunta técnica.

## Corrección propuesta, no ejecutada

**Sí, dentro de los mismos boundaries S1:** `tools/observability.py`,
`tools/observation_state.py`, `tests/observability/test_state.py`.
No schema, dependencia, servicio, rediseño de almacenamiento, historia,
criterio ni nueva aprobación de contenido PO/TL. A2 evalúa scope por separado.

1. **Resolver originalidad antes de asignar el intent.** Tras validación y
   normalización existentes, pero antes de `_semantic_receipt`, consultar la
   clave semántica completa (namespace project/work + event ID) en los ledgers
   propietarios accesibles y upstreams ya registrados. Buscar también intent
   parcial, no solo observations completadas. Usar los límites/locks/
   transacciones existentes para lookup y reserva inicial; sin scans nuevos.
2. **Tres resultados, sin mezclar prueba y candidato:**
   - Original/intent legítimo probado: reutilizar su receipt, body, tiempo,
     invocación/provenance y binding originales; completar solo mediante
     reconciliación existente y evidencia concordante.
   - Ausencia probada en el ámbito conocido, o fallback nuevo sin upstream
     conocido: se permite la primera reserva/intent local durable.
   - Upstream conocido inaccesible y sin original local probado: **pending/
     incertidumbre antes de mint/persistir otro intent**, sin observation,
     binding activatable ni receipt nuevo committed. Reutilizar la salida
     segura existente `storage_unavailable` → CLI `pending_events` seleccionados
     (`observability.py:644-665`); el caller conserva la fuente para replay.
     No hace falta inventar un receipt «original» para poder devolver pending.
3. **Eliminar la prueba circular en enqueue.** «Hay una fila semantics cuyo
   receipt_id coincide» no basta. La excepción semántica solo puede derivar de
   la resolución previa admisible y del intent original correspondiente a esa
   misma clave, propietario y cuerpo, no de un booleano público, del event ID
   sin namespace, ni de una fila recién escrita por el mismo intento. Mantener
   el guard para candidatos sin esa prueba, incluidos native. Una fila pending
   no se vuelve histórica por reabrir el proceso; si su origen es incierto,
   sigue pendiente hasta reconciliar evidencia, sin sobreescribirla.
4. **No bloquear la recuperación auténtica.** Una reserva original legítima
   seguida de crash/fallo de JSONL debe conservar su receipt pending y poder
   terminar; no exigir que ya tenga observation completa. Al volver el upstream,
   cargar intent/receipt y observación canónica originales y reconciliar antes
   de asignar o completar nada. No basta copiar la observation original dejando
   un receipt candidato en `semantic_record`. Conflictos reales siguen siendo
   conflictos, no last-writer-wins, borrado o alias nuevo.

Common-only **fresco** sigue permitido: common viable admite el intent y,
si JSONL es escribible, completa; si JSONL falla conserva el intent pending.
No convertir la falta de checkpoint en prohibición de grabar en common.
No tocar las soluciones de owner/recovery/mixed delivery, L/E/N, framing,
listas tipadas ni trust. Conservar metadata-only, fuente/tiempos, aliases
privados, leases/backoff, ack antes de cursor, ubicaciones conocidas y budgets;
ningún pending/replica constituye ack ni cobertura global completa.

## Pruebas finitas para la eventual corrección

| Caso | Salida exigida |
|---|---|
| **Repro exacta A8:** open/invoke common+project; guardar checkpoint; denegar solo `observability/` manteniendo JSONL; registrar semántico common-only y guardar receipt R/body O; restaurar checkpoint viejo, caer common y repetir idéntico evento | Primera llamada committed. Replay incierto pending por ruta segura, **sin nuevo intent que certifique originalidad, sin segundo receipt/record committed**, sin binding activatable; legacy conserva una línea. Repetir/reabrir mientras dura la caída no cambia ese resultado. |
| Restaurar common original y reabrir/repetir | Reconciliar a **R y O exactos**, incluidos tiempos/provenance; replay/reopen posteriores devuelven lo mismo. Sin duplicación, drop, reescritura legacy ni ack/cursor inventados. R/O se toman de la primera persistencia como oráculo independiente. |
| Fallback fresco sin upstream conocido; luego reopen/restauración | Primera reserva permitida, receipt local estable y recuperación sin reemplazo. Distinguirlo del checkpoint antiguo con upstream conocido pero inaccesible, no bloquear ambos indiscriminadamente. |
| Intent parcial genuino: reserva admisible, fallo de append/commit posterior, reopen y retry | Reusar la reserva original y completar por evidencia; si vuelve un original upstream, reconciliarlo sin promover un candidato incierto. No exigir observation completa para reconocer un intent legítimo. |
| Negativos de prueba circular y conflicto | Un receipt candidato recién generado —o pending de origen incierto tras reopen— no evita el guard. Lookup del mismo event ID en otro work/project no certifica este. Cambios del mismo hecho rechazan sin sobreescribir los originales. |

Conservar los checks ya válidos de common-only/fallback, native ownership,
mixed ack/cursor, intent recovery y F002–F005. Refrescar solo evidencia afectada
por los nuevos inputs y la repro roja→verde; no repetir una campaña global ni
reabrir findings resueltos sin nueva evidencia. Entrega futura: diff pequeño,
rationale del bypass y resultados reales de esos casos para el mismo A8.

## Disposición para A2/A1

Mismo loop `PRD-product-coach-v4-observability-export-01/S1/W5.2`,
familia `obx-shared`, **OBX-S1-F001**. Rev15:
`repeated_failure=true`, tres rechazos, `action=escalate`.
`SD-OBX-S1-BOUNDED-CONTINUATION-20261214` autorizó solo la corrección/review
ya consumidos en attempt3; no se extiende ni se reinicia.

- **Recomendado:** A2 confirma clasificación bug-only; A1 recoge una **nueva
  decisión explícita** de continuación acotada para este bypass y review del
  delta por A8 `ses_d9b00838cffeafL90q7Q2OhKP1`, con el mismo A5
  `ses_d9b010c37ffe2sGI2OQ0ihKIyN`. La autorización nueva queda vinculada al
  mismo loop, conservando rechazos y override anterior. No acepta el bug.
- **Pausa:** S1 continúa rechazada; conservar código/evidencia e historial.
- **Aceptar el defecto como riesgo:** no recomendado; deja continuidad
  semántica incumplida, no convierte criterios en PASS ni habilita gates.
  Es distinto de una excepción para continuar el loop y del riesgo Docker.

**No fix4/review4 antes de decisión explícita vía A1. No freeze ni S2.**
Esta actuación solo escribe este diagnóstico; no altera estados, código,
tests, plan, PRD/PID/config, memoria de review ni autorización histórica.
