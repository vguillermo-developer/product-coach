# W4.2 — disenso consolidado v2 / escalación inmediata

## Identidad y resultado

- Work: `PRD-product-coach-v4-observability-export-01`, fecha `2026-12-10`.
- A4 / TL, contexto `ses_da4531ed9ffesQXmSRjU7NBLNr`, `subagent`,
  `independence=not_required`; consolidación operativa, no nueva revisión
  independiente ni sustitución del juicio de QA.
- Proyecto/fuentes W4:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Raíz futura W5/W6 sin cambios:
  `.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`
  bajo el proyecto. Sin check/bootstrap/refresh en W4.
- Registro completo: `dependency-committee-vote-v2.json`, contrato
  `core/schemas/vote.v1.yaml`. Los tres items y el feedback QA se copian
  íntegros de sus contribuciones; no se incorporan envelopes individuales al
  schema estricto ni claves `schema` dentro del feedback.

| Rol / contexto | Voto atribuible v2 | Peso |
|---|---|---|
| A5 / proposer_engineer / `ses_da4425682ffepUHHLtAlsePIyr` | approve / PASS | 1 |
| A4 / TL / `ses_da4531ed9ffesQXmSRjU7NBLNr` | approve / PASS | 1 |
| A7 / qa_security / `ses_da0f3a4afffecQMaQX9qXWUqsM` | reject / FAIL | 1 |

**weighted_result=2/3; unanimity_result=fail; decision=continue-search.**
La mayoría no adopta dependencias. Se preserva el approve previo A4 como
contribución histórica exacta; A4 reconoce el bloqueo QA en la consolidación,
no lo convierte en approve condicionado ni modifica votos ajenos.

### Integridad recalculada antes de consolidar

| Objeto | SHA256 |
|---|---|
| JSON canónico del conjunto v2 | `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266` |
| `dependency-resolution-v2.md` completo | `c0f9e60ac4b6c438b0b38b983228bf94f0670fb611dfb66d565aaf702ab22e16` |
| `architecture.md` completo | `89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740` |
| `dependency-proposer-vote-v2.json` | `d9578b04b75949ea03b9d74032df2c9a1783359a7858152052619ab8ffdd6cec` |
| `dependency-tl-vote-v2.json` | `0fef8247faf903ca58764b7dce013506e3767196ef3ab59611b902b49b0fbc43` |
| `dependency-security-vote-v2.json` | `e6a05ca77ebd54b0cb0f6518f47e2673c2e50288ce011476b68ece7ef794f01b` |

Los tres envelopes apuntan al mismo work, revisión/iteración 2 y los mismos
hashes set/resolución/arquitectura. Hash canónico según resolución §2.
Evidencia QA reutilizada: `dependency-security-review-v2.md` §§4–7
(SHA256 `b08de010ec5eba017a366fac93f17632f06341fdb637197d7969fd04757a1958`).
No nueva investigación, inspección de host ni scan.

## Qué cerró v2 y qué sigue fallando

**Cerrados documentalmente por QA:** Grafana/Jaeger/preinstall/catalog/CVEs y
cuatro APK SSL/crypto; eliminación npm OpenCode; issuer/receipt/join Codex;
Gunicorn sync/ocupación finita/parser/body/DB y errores seguros. Licencias
AGPL/LGPL tienen ruta cumplible. El challenge no se presenta como TLS/channel
binding y mantiene propiedad/generación reales como condición. Realización y
captura nativa/UI siguen futuras, no son la razón del reject actual.

**Nuevo caso documentado dentro de SEC-HTTP-04 (OBX-006/012):**
según la fuente primaria citada y leída por QA,
https://docs.docker.com/engine/network/port-publishing/ ,
Engine anterior a 28.0.0 puede permitir a vecinos L2 alcanzar publicaciones a
localhost; modos routed/nat-unprotected/direct-routing y forwarding pueden
invalidar inferencias de aislamiento. No es un ataque que requiera mismo UID
o control administrativo de Docker. `HostIp=127.0.0.1`, una generación correcta
y un HMAC genuino no excluyen ese caso.

La corrección anterior cerró todos los subhallazgos originales concretos, pero
trató Docker existente como capacidad de host aprobada sin fijar elegibilidad
de aislamiento del backend/red efectiva antes de exponer/enviar. A4 reconoce
esa omisión transversal de su perfil de publicación; no es falta de información
de producto, cambio de definición ni razón para repetir W2/W3. No se afirma
que Docker instalado actualmente sea antiguo, vulnerable o seguro: no se
consultó versión/configuración ni se ejecutó Docker/exploit/scan.

## Continuidad, repetición y bloqueo de otra ronda

- Intento 1: original
  `3684435a49e0b65558a793d449961f2b123f58dfdae397f86b12401e6a29a118`;
  rechazos/feedback originales conservados. Referencia QA:
  `dependency-security-vote.json#vote.rejection_feedback`,
  SHA256 `b6db974d196d95c20b38ec7eb71c73b594a68591fc89b979978cb4c4a40be2df`.
- Intento 2: target exacto arriba; QA reject con `prior_attempts=[attempt 1]`.
  `consolidated_feedback` reproduce ese feedback sin quitar historia.
- **repeated_failure=true**, calculado como misma categoría `evidence_missing`
  más intersección de criterios: `SEC-HTTP-04`, `OBX-012`,
  `skills/evaluate-dependency/SKILL.md:31-39` y
  `agents/overlays.md:qa_security.must_not_do.approve_unmitigated_dependency_risk`.
  Evidencia nueva Docker y cierres previos se distinguen, pero no reinician
  familia/attempts ni invalidan la regla de repetición.
- `core/limits.md` Escalation y `core/delivery.md` Review continuity exigen
  escalación inmediata. A1 ya recibió este resultado y llevará las opciones al
  stakeholder; el registro del loop/decisión corresponde a coordinación.
  Este dossier no registra una decisión del stakeholder ni un evento ajeno.
- **No autorizar siguiente iteración, corrección de targets o re-review hasta
  esa decisión.** No hay candidato nuevo corregido ni override obtenido.
  No se cambian reviewers para empezar de cero ni se repiten scans cerrados.

## Recomendación A4 para decisión vía A1

| Opción | Alcance / consecuencia |
|---|---|
| **Recomendada: autorizar corrección documental acotada + delta review** | Definir un guard fail-closed del producto para su propia stack: capacidad localhost segura acreditada del motor/backend **y** red efectiva segura antes de start/exposición/drain/envío. En host no elegible, conservar fallback local/outbox y estado seguro. Puede reducir disponibilidad del servicio en hosts antiguos/desconocidos, sin obligar a actualizarlos. Revisión atribuible del delta manteniendo cierres e historia; no adopción automática. |
| Explicit user-risk-override | Solo si el stakeholder acepta expresamente el riesgo preciso de exposición L2/routing no excluido y sus consecuencias sobre el aislamiento local; A1 registra alcance, referencia y riesgo aceptado conforme a la política. No llamarlo fix, unanimidad o aprobación QA, ni permiso para writes de host o bypass de otros gates. No obtenido ni recomendado aquí. |
| No continuar / mantener bloqueado | W4.2 queda sin adopción, sin avanzar W5 de esta solución exportadora. Conservar artefactos y baseline local existente; no fingir que el fallback futuro ya está implementado. No descartar evidencia ni cambiar el PRD por defecto. |

### Estrategia mínima propuesta, solo si se autoriza continuar

1. **Contrato documental positivo:** server Engine efectivo >=28.0.0 **más**
   backend/red con aislamiento localhost verificable; alternativa únicamente
   con evidencia primaria específica de backport/equivalente aplicable al
   backend efectivo. Versión de CLI/Compose, etiqueta y published HostIp no
   bastan. Una versión suficiente sola no acredita la red.
2. **Red/ownership:** perfil de red de la stack propiedad de PC que descarte
   routed/nat-unprotected, direct-routing/interfaces confiadas o forwarding
   incompatible con aislamiento. No host network ni DB externamente
   alcanzable por rutas alternativas; mantener publicación IPv4 loopback y
   ausencia de DB publicada. Si backend efectivo, rutas o permisos no permiten
   acreditarlo dentro de presupuesto, el resultado es desconocido/no elegible,
   no una inferencia desde metadata parcial. Conservar challenge, propiedad
   genuina actual, generación y lease; un listener fake/unknown nunca autoriza.
3. **Negativos fail-closed:** Engine antiguo sin equivalente acreditado, versión/
   backend/red desconocidos, routing inseguro, permisos denegados, timeout o
   cambio de generación invalidan elegibilidad **antes** de autorizar start/
   exposición/drain o enviar capacidades/observaciones. Conservar registros
   locales y estado enumerado, sin pérdida ni bloqueo del trabajo semántico.
   No confiar indefinidamente en un resultado previo al cambiar el contexto.
4. **Comprobación futura acotada:** fixtures deterministas del guard para caso
   positivo Engine>=28+red segura; negativo Engine<28, desconocido, routing
   incompatible, límite de presupuesto y pérdida de ownership, verificando
   cero start/exposición/send en negativos y preservación de outbox. Después,
   solo con autorización W5/W6, comprobar el backend/red realmente usados y
   los listeners de una stack de prueba propia; no matriz de SO ni ensayo
   explotable en el host del usuario. Estos checks **no se han ejecutado**.
5. Es comportamiento de seguridad de Product Coach sobre su propia stack,
   **no** solicitud de instalar/actualizar Docker ni permiso para cambiar
   daemon, firewall, context, provider, credenciales, permisos o ajustes globales.
   El entorno actual no ha sido verificado. El delta exige nueva identidad
   exacta y votos pertinentes solo tras autorización; no representa v3 creada.

## Alcance de esta entrega

Solo se crean este dossier y `dependency-committee-vote-v2.json`. Targets,
contribuciones individuales, feedback original, PRD/PID/config/código,
snapshot y estado del host permanecen intactos. Sin agentes, Docker,
instalaciones, ejecución nativa/browser, writes globales ni commits.
W4.4/6, acuerdo PO y go-ahead permanecen separados.
