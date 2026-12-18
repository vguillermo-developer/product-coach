# Docker risk override — disposición documental Product Owner (A2)

## 1. Identidad y decisión recibida

- Work: `PRD-product-coach-v4-observability-export-01`; fecha `2026-12-10`.
- Actor `A2`, contexto `ses_da4e22dfcffe8V3I65O4fJHhRh`; `execution_mode=subagent`, `independence=not_required`.
- Proyecto / fuentes W4 live: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Raíz futura W5/W6 conservada, no cargada/comprobada/actualizada aquí:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
- Alcance: análisis `plan` y escritura operativa de este archivo; anotación mínima A2 `agent(docs)` de riesgo en el PRD abierto, permitida bajo `phase_lock=definition`. Sin cambio de definición, estado, PID, configuración, código, snapshot, votos, historias, instalaciones/global, Docker, native/browser, commits u otros agentes.
- Decisión efectiva **ya obtenida**, no pendiente:
  `SD-OBX-DOCKER-ISOLATION-RISK-20261210`,
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/docker-isolation-risk-override.json`.
  A1 la registró `2026-12-10T14:07:19Z`, `interaction_channel=native_ui`, opción explícita **Aceptar el riesgo**.
- La decisión autoriza continuar **planificación** con Docker existente sin el guard adicional safe-engine/backend/effective-routing solicitado por QA; acepta que motores antiguos o routing incompatible pueden exponer servicios publicados a localhost a vecinos de red. No autoriza acceso remoto intencional ni prueba aislamiento.
- Scope exacto: set `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266`, resolución `c0f9e60ac4b6c438b0b38b983228bf94f0670fb611dfb66d565aaf702ab22e16`, arquitectura `89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740`. Estos hashes son los identificados por la decisión, no una aprobación PO de historias.

Leídos: decisión durable; memo PO previo; `core/limits.md`, `core/invariants.md`, `core/document-model.md`, `core/delivery.md` (scope), `core/schemas/vote.v1.yaml`, `skills/evaluate-dependency/SKILL.md`, registro de comité v2 y secciones pertinentes del PRD. La evidencia QA/arquitectura/resolución v2 fue leída en el contexto anterior y no se repite su investigación. Ninguna comprobación de host o ejecución de producto realizada.

## 2. Resolución PO: recordkeeping suficiente, sin enmienda de requisitos

**Para la frontera explícitamente aceptada basta la decisión durable + una anotación canónica de riesgo/disposición en el PRD, enlazada al bloque de dependencias/plan que A4 gestione. No se exige enmienda de OBX-006/AC-006, cambio de PID ni repetición global W2/W3.**

Motivo:

1. Se mantiene la configuración y el resultado pretendido local-only: todos los puertos publicados a `127.0.0.1`; no se piden listeners no locales, acceso remoto, Docker upgrade o gestión de firewall/daemon. SD-OBX-019 no promete soporte universal de cualquier versión/configuración.
2. Lo aceptado es una **excepción explícita de confianza/aseguramiento de la plataforma existente** para este perfil/work: no añadir el gate que acreditaría aislamiento efectivo, manteniendo visible su riesgo residual. No se redefine «loopback» como «cualquier interfaz» ni se promete aislamiento demostrado.
3. La excepción afecta la evidencia/aceptación de la faceta de aislamiento efectivo de OBX-006/AC-006 y la disposición de riesgo OBX-012. Sigue siendo riesgo no mitigado técnicamente, no defecto corregido, QA aprobado ni AC plenamente demostrado.
4. `core/limits.md` permite continuar con `user-risk-override` registrado; `core/delivery.md` separa cumplimiento de una excepción específica aceptada, compatible con invariantes. No es necesario inventar un nuevo requisito o aplicar la excepción de enmienda W5/W6: seguimos en W4.
5. La autorización actual no modifica invariantes de dependencia/confirmación de implementación ni el requisito de unanimidad para declarar `adopt-third-party`. El cierre operativo de la excepción corresponde a A4 y debe distinguirse del veredicto de comité.

La nota PRD conserva la decisión más allá de la limpieza de `tmp/`; la fuente de consentimiento sigue siendo el decision record durable. No esconder la excepción solo en este memo temporal ni reescribir criterios para volverlos aprobables.

### Rectificación atribuible del memo anterior

- `decision-supersedes`:
  - `supersedes_decision_id`: recomendaciones operativas y estado «riesgo/decisión pendientes» de `planning/docker-isolation-product-disposition.md` §§1, 3 y 6.
  - `new_evidence_refs`: decisión `SD-OBX-DOCKER-ISOLATION-RISK-20261210` y aclaración normalizada actual de A1.
  - `impact_assessment`: ya no se exige para continuar este W4 obtener el guard, repetir la elección ni mantener la escalación esperando respuesta. Se registra riesgo aceptado con controles originales; no se borra el memo previo ni se cambia el rechazo QA.

El memo anterior contemplaba una enmienda **si** se cambiaba el outcome para permitir servicio no local. La decisión actual no solicita esa feature: conserva publicación loopback y exclusión remota, aceptando precisamente la posible exposición residual del backend instalado. No convierto esa distinción en una garantía de que la exposición no pueda ocurrir. El rechazo técnico y la limitación permanecen.

## 3. Tratamiento mínimo de PRD, hash y aprobaciones

Se añade únicamente `W4 execution decision record — accepted Docker isolation risk` **después** del registro W3 y antes de Token cost table:

- decisión/fecha/ref durable y target exacto por referencia;
- alcance, riesgo/criterios afectados, controles preservados y prohibiciones;
- QA reject, comité `2/3`, `unanimity_result=fail`, `decision=continue-search`;
- aceptación del riesgo no equivale a aislamiento probado, PASS, implementación ni W4.6;
- owner del cierre operativo A4; ninguna transición realizada por A2.

No se cambia el bloque `Dependency evaluation` anterior a W3, ni Implementation record/requirements/AC dentro del prefijo revisado: esta es una anotación posterior de ejecución, no dependencia adoptada ni implementación completada. A4 enlazará su disposición operativa posterior desde el plan; la nota no declara que ya exista.

La definición revisada sigue siendo el prefijo UTF-8 anterior a `## Readiness committee (W3)\n`, normalizando Metadata state. Hash leído/recalculado antes de editar:
`fec7acfa443bb545ba0481f7881008dbee991c71c871784ce79b17d2cab4dc68`.
La anotación posterior conserva ese prefijo; **sí cambia el archivo completo**. No usar el hash de definición para afirmar que no cambió ningún registro ni que el override estuvo aprobado por W3.

No se invalida la aprobación W3 del contenido intacto ni el pre-fit A3 de una UI no modificada. Los votos A4/A5 de revisión v2 siguen atribuibles a sus bytes y no se convierten en votos sobre el override; QA sigue reject. No existen historias/`story_content_ref` aprobados por A2 que puedan heredarse. Si al concretar el plan cambian interfaces, UI o contenido revisado, renovar solo la aprobación/evidencia afectada conforme a su delta, no certificarla por esta nota.

## 4. Aceptación futura: separar hecho observado, riesgo y autorización

| Faceta | Tratamiento requerido dentro del riesgo aceptado |
|---|---|
| Publicación configurada/listeners | Sigue exigido `127.0.0.1` para todo puerto publicado; deberá verificarse en las pruebas autorizadas. Una configuración `0.0.0.0`, listener no local o feature de acceso remoto intencional no queda autorizada. |
| Aislamiento efectivo Docker/L2 | Estado de planificación: **riesgo aceptado / no verificado** bajo la decisión. No imponer por esta contribución el guard extra rechazado ni marcar AC-006 globalmente PASS a partir de inspect/HMAC/fixtures. Si posteriormente se observa el caso L2/routing ya descrito, registrar la evidencia y conservar la disposición; no repetir la misma pregunta como si el consentimiento faltara. |
| QA y dependencia | Mantener reject/FAIL, hallazgo SEC-HTTP-04 y feedback original; registrar la aceptación de riesgo por separado, sin alterar los hechos ni forzar nueva aprobación de QA. OBX-012 lleva la excepción identificada, no «seguridad PASS». |
| Estado/compatibilidad | Explicar que publicación loopback no demuestra aislamiento de la plataforma. No «todos los Docker seguros/soportados», «protección verificada» ni falsa aplicación del guard. Estado no solicita upgrades ni cambia el host; respeta avisos confirmados globales y prompts del harness. |
| Endpoint, privacy y límites | Proof/auth, ownership/generation/lease, fake/unknown endpoint rejection, allowlist metadata-only, presupuestos y no daemon permanecen. Unknown ownership/contrato/permisos no se autoriza por aceptar riesgo de red. |
| Fallback/durabilidad | Docker realmente no disponible, errores de servicio/delivery o controles originales fallidos conservan comportamiento local/pending. Ack sigue solo tras commit durable; no purga ni borrado de cola/cursor por el override. No exigir offline **solo** por no tener el nuevo guard aceptado como omitido. |
| Native/stack/visual | Fixtures prueban lógica, no captura nativa, aislamiento o UI real. AC-012, pruebas Docker autorizadas y visual/post-review conservan requisitos/evidencias propios. Nada de native paid/browser/global setup autorizado aquí. |

Las evidencias futuras deben poder decir «publicación loopback comprobada» si se comprobó, junto a «aislamiento efectivo no verificado/riesgo aceptado». No equiparar estas frases con AC-006 plenamente probado. El plan/informe debe conservar el resultado real y la ref de excepción sin inventar un nuevo enum permitido por schemas que no lo tengan: puede usar un campo/nota de disposición separado.

No se concede un PASS general al producto, una exención de todos los futuros defectos ni una aceptación de release universal. La duración es **este perfil propuesto del work**. Riesgo nuevo o cambio de target/controles fuera de ese alcance requiere valoración de impacto; no reutilizarlo como blanket override. Una propuesta realmente remota o que elimine privacidad sí requeriría tratamiento de alcance/definición distinto; no se aplica ahora ni se vuelve a preguntar por el mismo caso ya aceptado.

## 5. Continuación W4 sin falsear el gate

1. **A2: disposición de producto resuelta con el consentimiento existente.** No bloqueo por falta de decisión del stakeholder, no guard nuevo y no W2/W3 global.
2. **A4: registrar por separado la disposición operativa de continuación/cierre bajo override**, enlazando decisión durable, este tratamiento y target exacto. Mantener el registro de comité como evidencia de `2/3`, `fail`, `continue-search`; no `adopt-third-party`, unanimidad ni QA approval. A2 no escribe ese cierre ni deduce un PASS implícito.
3. `core/invariants.md` exige evaluación de dependencia cerrada antes de implementación. La decisión de continuación de planificación no es licencia para omitir su tratamiento formal ni W4.6; A4 debe mostrar la excepción/disposición válida y el estado real de los gates al entregar el plan. No cambiar core/schema para fabricar compatibilidad.
4. Con esa disposición operativa, A2/A4 pueden retomar **co-definición normal de slices verticales y aceptación** usando `product-acceptance-input.md` con esta excepción puntual. No conservar como requisito obligatorio la recomendación de guard del memo previo. El resto de cobertura 28 OBX/36 AC sigue, con faceta de aislamiento explícitamente exceptuada/no probada, no desaparecida.
5. A4 propone contenidos/interfaces y plan; A2 revisa sus bytes definitivos y confirma cada `story_content_ref` aplicable. Este memo y la anotación PRD **no son** `planning_agreement`, aprobación anticipada de historias ni delegación para inventarlo.
6. Después corresponden freshness/presentación/decisión W4.6 por sus owners. No marcar aceptación del riesgo como implementación preautorizada, readiness nuevo, pruebas terminadas, QA/DONE ni autorización de install/config/global/commit. W5/W6 usarán la misma raíz pin comunicada.

**Resultado:** decisión explícita reconocida y riesgo documentado sin reabrir la pregunta. Se puede continuar el trabajo de planificación bajo la excepción delimitada y el cierre operativo que A4 debe registrar; no se reescriben outcomes, PID, criterios o votos para presentarla como cumplimiento técnico.
