# A4 — F001: admisión unificada de identidad, escalación 4

**Diagnóstico reanudado, no nuevo intento. F001 sigue bloqueante; F002–F005
siguen resueltos.** Recomiendo una única corrección cohesionada del protocolo
de admisión y review del delta por el mismo A8, solo tras nueva decisión
explícita vía A1. No fix5/review5, freeze ni inicio de S2 ahora.

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa exclusiva:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Rol, continuidad y límites son congelados; live prompts son producto.
Se reutiliza la verificación válida del pin comunicada por A1.

## Causa sistémica y evidencia

Leídos completos `reviews/S1-review-4.md` y `reviews/S1-handoff-4.json`
(relativos al tmp del work). Índice17 verificado: cuatro rechazos, mismo
loop `PRD-product-coach-v4-observability-export-01/S1/W5.2`,
familia `obx-shared`, F001 único bloqueante. Handoff congelado estricto OK.
No se ejecutaron reproducciones/tests nuevos ni se emitió otro review.

Fix3 puso el guard antes del **intent**, pero no antes de **normalizar identidad**:
`semantic_record:269-283` llama `register_work:1141-1160`, que asigna/commitea
un UUID aleatorio. Solo después, `semantic_original:307-308` devuelve pending
por upstream inaccesible. El alias rival W2 ya existe; al volver W1, recovery
rechaza correctamente la contradicción. El test UUID no asigna alias, y el
control canónico pre-registrado ya lo tenía: ambos eluden esta ventana.

La estrategia anterior decía «normalizar y luego probar originalidad»; esa
normalización no era pura. La corrección debe abarcar **toda la dependencia
de identidad**, no mover otra línea ni suavizar `identity_conflict`.
Confianza alta: fuente, reproducción y control A8 aíslan esa causalidad.

## Contrato único: resolver → admitir → persistir

**Invariantes:** inaccesible ≠ ausente; una identidad candidata no prueba su
origen; ningún retry incierto puede persistir una identidad rival que impida
recuperar **W1/R/O exactos**. Namespace, propietario, evento y evidencia se
validan juntos. Conflictos verdaderos no se borran ni se sobreescriben.

### Inventario de mutaciones del camino semántico

| Sitio actual | Tratamiento propuesto |
|---|---|
| `coordinate`, selección de invocation/owner y `shared_get` | No son getters puros: pueden coordinar/copiar filas. Preflight solo lee owner/identidades ya probadas; no crea otro proyecto/invocation ni normaliza por el último peer. Diferir las copias dependientes al commit admitido. |
| `register_work` → `mappings(kind=work)` | Resolver por `(project namespace, kind, nombre canónico)` sin random ni escritura. Archivo canónico existente autoriza ese input, **no prueba ausencia del alias upstream**. |
| Reescritura work/trace y tiempo default en memoria | Derivar solo de W1 resuelto o de una asignación nueva ya admisible; para replay conservar el tiempo original si no viene en input. No usar W2 provisional para buscar un supuesto original ausente. |
| `semantic_original`/`shared_get` → imports, reconciliación y certificados | Separar selección/prueba de efectos: hoy también copian invocations, aliases, bindings, observations y semantics. Preflight devuelve valores/prueba/conflicto; aún no escribe. |
| `_semantic_receipt`, `semantic_reservation`, intent | Receipt/nonce y certificado nuevo solo tras admisión, atómicos con los aliases nuevos que determinan su clave. No autocertificación. |
| `map_otlp` → trace/span aleatorios; `bind` → receipt/nonce; enqueue/completion | Resolver mappings/binding originales antes de generar reemplazos. Persistir asignaciones dependientes admitidas y conservarlos al reintentar. No equiparar receipt de registro y de binding ni rehacer el body original. |

`register_native_id` y el bootstrap independiente de `invoke` no son nuevos
requisitos de esta corrección: no reescribir esas rutas. El replay semántico
consume sus identidades registradas, sin fabricar sustitutos.

### Orden y admisibilidad concretos

1. **Preflight de solo lectura:** seleccionar/validar metadata segura, canonical
   input explícito, invocation y owner existentes. Consultar mappings de work
   en main, checkpoint propietario y upstreams registrados mediante claves
   parametrizadas y snapshots readonly. No llamar como «lectura» a
   `register_work`, `shared_get` o una rutina de import que escriba.
2. **Resolver la cadena completa:** obtener W1 y después la clave semántica
   correcta; resolver original/intent admitido, sus receipts/binding y mappings
   trace/span relacionados. Las consultas comparten el presupuesto existente:
   paths registrados, máximo ocho upstreams, deadline agregado de 100ms,
   sin scans de directorios, contenido ni búsqueda recursiva.
3. **Decisión antes de toda asignación durable dependiente:**
   - Original probado: preparar import/reconciliación de W1/R/O y mappings
     originales; un intent parcial auténtico no necesita estar ya completo.
   - Ausencia admisible: ámbito autoritativo accesible sin original, o fallback
     fresco sin upstream conocido. Permite generar en memoria el conjunto nuevo.
   - Cobertura desconocida: pending seguro sin alias work/trace/span, reserva,
     intent, observation ni binding nuevo. Conservar fuente seleccionada para
     replay. Un W conocido no prueba por sí solo ausencia del evento.
   - Contradicción probada: conflicto seguro, sin last-writer-wins.
4. **Commit admitido:** revalidar el read-set bajo la exclusión/transacción
   existente; si cambió, reevaluar dentro del presupuesto o devolver pending,
   no usar ausencia obsoleta. Reservar juntos work nuevo, mappings dependientes,
   receipt/certificado e intent en una transacción del ledger viable. Imports
   de originales también se aplican solo tras validar todo el conjunto.
   Ningún helper debe confirmar un subpaso por su cuenta. Fallo/rollback no
   deja W2 ni certificado huérfano. Conservar coordinación FULL/DELETE cuando
   procede; no prometer atomicidad global entre upstreams/ledgers de proyectos.
5. **Completar por el protocolo actual:** JSONL fsynced → outbox/binding →
   receipt completo, usando las identidades reservadas. No se convierte JSONL
   y SQLite en una transacción ficticia. Si falla después de la reserva válida,
   queda intent pending recuperable; si falla antes de admitir, no queda una
   asignación rival. Common-only sigue admitiendo registros nuevos; denegación
   de checkpoint no obliga a denegar common ni a fingir doble persistencia.

Esto exige variantes **internas** de lookup/staging y participación en la
transacción actual, no reescribir globalmente `shared_get` ni relajar recovery.
**Cabe en S1:** `tools/observation_state.py`, `tools/observability.py` y
`tests/observability/test_state.py`, con regresiones ya de S1 por impacto.
No requiere boundary, dependencia, schema público/privado nuevo ni historia.
Si al implementar se descubre otra necesidad, parar y declarar el delta antes
de editar; esta propuesta no autoriza ampliar boundaries.

## Prueba finita de salida

**Repro exacta de A8, cinco pasos** (`S1-review-4.md:125-173`):
1. Crear solo el PRD canónico sintético en scratch; common+project, invoke y
   cerrar **sin pre-registrar work**; preservar ese checkpoint.
2. Denegar solo `.productcoach/observability`, dejando telemetry escribible.
3. Registrar el semántico common-only con nombre canónico en work/trace y ts
   explícito; guardar R, O, W1 y bytes JSONL reales como oráculo independiente.
4. Restaurar checkpoint viejo, caer common y repetir idéntico evento: pending,
   **cero nuevas filas dependientes**, incluido `kind=work` y trace/span;
   no W2, intent, certificado ni receipt committed nuevo. Repetir y reabrir
   durante la caída mantiene ese resultado y los bytes legacy.
5. Restaurar common original y reabrir/repetir dos veces: obtener exactamente
   **W1/R/O**, mismos tiempos/provenance/mappings, sin `identity_conflict`
   inducido por el retry, sin duplicado, pérdida, cursor ni ack fabricados.

Controles necesarios, sin campaña exploratoria nueva:
- UUID-work y canónico pre-registrado: conservar los positivos A8.
- Work canónico genuinamente nuevo en fallback fresco y en common-only:
  admisión permitida, reserva conjunta estable al reopen; no bloquear todo
  alias nuevo para esconder el defecto.
- Intent parcial genuino/admitido, legacy parcial sin prueba y original
  desconocido: completar el primero con su receipt, mantener incertidumbre
  del resto hasta evidencia; no promover candidatos por existencia/reopen.
- Inyectar fallo entre staging/commit y fallo tras reserva/antes de append:
  respectivamente ningún alias huérfano y mismo intent durable recuperable.
  Writers concurrentes del mismo nombre/evento no publican dos asignaciones.
- Conflicto real preexistente de work/trace/intent: error explícito y evidencia
  intacta. **No reparar borrando W2 de la reproducción histórica ni pisando W1.**
- Retener ownership nativo, mixed delivery/ack/cursor, privacidad, source facts,
  budgets y resoluciones F002–F005; refrescar solo evidencia afectada.

## Disposición y conservación

A2 evalúa scope; A1 recoge la decisión. Recomiendo **una corrección unificada
acotada + review del delta**, no intentos indefinidos. Mismos A5
`ses_d9b010c37ffe2sGI2OQ0ihKIyN` y A8
`ses_d9b00838cffeafL90q7Q2OhKP1`, mismo F001/familia/loop, cuatro rechazos.
La autoridad `S1-semantic-replay-continuation.json` está consumida; no habilita
attempt5. La autorización nueva, si existe, debe referenciar este contrato y
quedar en el mismo historial, sin reset ni nueva aprobación de historia bug-only.
Alternativas: pausa mantiene S1 bloqueada; aceptar el defecto como riesgo
**no recomendado** deja continuidad incumplida y no convierte gates en PASS.

Solo se escribe este diagnóstico: sin fix, tests nuevos, agentes, cambios de
estado/plan/PRD/config ni nuevos claims. No freeze aprobado ni S2.
Según `closure-evidence-retention.json`, preservar **todo tmp/exchanges/
decision-logs/telemetry de este work incluso tras aceptación/DONE**, incluidas
bases, patches y reproducciones conflictivas. No purga ni reescritura histórica.
