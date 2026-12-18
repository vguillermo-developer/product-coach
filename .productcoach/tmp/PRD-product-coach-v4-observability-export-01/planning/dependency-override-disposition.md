# W4.2 — disposición A4 del override explícito Docker

## Decisión y autoridad

- Work: `PRD-product-coach-v4-observability-export-01`; fecha `2026-12-10`.
- A4 / TL, contexto `ses_da4531ed9ffesQXmSRjU7NBLNr`, `subagent`,
  `independence=not_required`; disposición operativa, no voto adicional.
- Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
  W4 usa fuentes live; raíz futura W5/W6 conservada bajo el proyecto:
  `.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
- Autoridad durable A1:
  `.productcoach/decision-logs/PRD-product-coach-v4-observability-export-01/docker-isolation-risk-override.json`,
  decisión `SD-OBX-DOCKER-ISOLATION-RISK-20261210`, registrada
  `2026-12-10T14:07:19Z`, canal `native_ui`, opción **«Aceptar el riesgo»**.
  Es elección explícita del stakeholder, no inferida por A4.

**Disposición:** evaluación W4.2 concluida con excepción de riesgo acotada para
continuar planificación conjunta W4.4. No adopción unánime, PASS de seguridad,
fix del guard ni permiso de ejecución. La decisión formal del comité se conserva
como `continue-search`; la disposición del riesgo resuelve la suspensión de
planificación, no transforma ese resultado histórico.

| Dimensión operativa | Estado actual |
|---|---|
| `dependency_evaluation_status` | `closed_with_scoped_risk_exception` para continuidad de planificación, no cierre normal por adopción |
| `committee_adoption_status` | `not_unanimous` |
| `committee_decision` | `continue-search`, preservada |
| `weighted_result` / `unanimity_result` | `2/3` / `fail`, preservados |
| QA | `reject` / `FAIL`, sin modificación ni aprobación condicionada |
| `gate_closure_exception` | Disposición explícita de la escalación Docker; no equivale a satisfacer la regla de `adopt-third-party` |
| `execution_authorization` | Referencia al override durable anterior; **solo continuidad de planificación**, no ejecución de stack, W5 o cambios de host |
| `plan_status` propuesto a A1 | `W4.4_joint_planning_permitted_under_scoped_risk_override` |
| Aceptación/aislamiento | Riesgo aceptado; aislamiento efectivo y AC-OBX-006 **no verificados**, no PASS |

Estos estados complementarios describen esta disposición operacional; no son
nuevos enums ni campos insertados en `vote.v1`. El registro del comité añade
únicamente su campo permitido `user_risk_override` con la referencia durable.
El resumen de disenso anterior sigue siendo la historia previa a la elección;
esta disposición es su continuación, no una reescritura.

## Encaje con las reglas, sin waiver de unanimidad

- `core/limits.md:32–38` permite continuar tras escalación con
  `user-risk-override` explícito y riesgo registrado: aquí existe ese registro.
- `skills/evaluate-dependency/SKILL.md:35–39` contempla el override de riesgo y
  enumera `continue-search` como decisión de evaluación; a la vez exige
  unanimidad para la etiqueta `adopt-third-party`.
- `core/schemas/vote.v1.yaml:29–45` mantiene `unanimity_result=fail` y permite
  `user_risk_override` como string. No permite llamar `adopt-third-party` al
  resultado actual. No se modifica la regla, el cómputo ni ningún voto.
- `core/invariants.md:50–51` requiere evaluación cerrada antes de implementar;
  esta evaluación tiene evidencia, votos, disenso y disposición excepcional
  explícita. **No se presenta como autorización de implementación** ni como
  satisfacción del camino normal de adopción. W4.6 y permisos de ejecución
  siguen separados (`core/invariants.md:45–48`; W4, salida y W4.6).

No hay contradicción que impida **W4.4 documental** con esta separación.
Tampoco se deduce permiso para instalar/adoptar/ejecutar ahora ni una excepción
general a la unanimidad. A1 debe conservar ambos registros al presentar el plan;
no pedir de nuevo la misma aceptación ni abrir otra ronda para forzar a QA
a aprobar. Esta disposición no cierra W4 completo ni W4.6.

## Alcance exacto y reversión de la acción propuesta

Se acepta exclusivamente continuar con el perfil Docker existente **sin el
guard adicional de motor/backend/red efectiva** solicitado por QA para el caso
Engine antiguo/L2/direct routing. Se conserva `127.0.0.1` en toda publicación;
no se habilita acceso remoto intencional. No se afirma que el Docker actual sea
antiguo, seguro, vulnerable o auditado. La posibilidad de exposición externa
documentada sigue siendo un riesgo, no un defecto corregido.

`decision-supersedes` — disposición A4 `A4-OBX-DOCKER-OVERRIDE-DISPOSITION-20261210`:
- `supersedes_decision_id`:
  `W4.2-PRD-product-coach-v4-observability-export-01-dependency-v2`.
- **Ámbito de sustitución:** solo la suspensión de continuidad y la recomendación
  de siguiente acción en su `dissent_summary`/`dependency-dissent-v2.md`.
  No sustituye `decision=continue-search`, votos, feedback, identidad del
  candidato ni hallazgos; el stakeholder eligió la alternativa de riesgo,
  **no** la recomendación A4 de corrección del guard y delta review.
- `new_evidence_refs`: decisión durable
  `SD-OBX-DOCKER-ISOLATION-RISK-20261210`; es evidencia de autorización de
  riesgo, **no** evidencia técnica nueva sobre la red o el host.
- `impact_assessment`: desbloquea continuidad de planificación por excepción
  expresa; mantiene el riesgo y el rechazo visibles en el mismo loop/iteración 2,
  `prior_attempts` y `repeated_failure=true`. No crea iteración 3, candidato
  corregido, presupuesto de evidencia adicional ni obligación de implantar guard.

La excepción aplica únicamente a este work y estos documentos revisados:

| Target | SHA256 |
|---|---|
| Conjunto canónico v2 | `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266` |
| Resolución completa | `c0f9e60ac4b6c438b0b38b983228bf94f0670fb611dfb66d565aaf702ab22e16` |
| Arquitectura completa | `89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740` |

## Lo que debe transportar el plan

- Binding loopback, autenticación de endpoint, propiedad/generación genuinas,
  prohibición de enviar a listener fake/unknown, privacidad metadata-only,
  fallback local, entrega acotada e historia no purgada siguen obligatorios.
  El riesgo aceptado no dispensa esos controles ni los pins, mitigaciones
  Grafana, licencias/fuentes o gates de captura nativa/UI/validación.
- Separar configuración `127.0.0.1` comprobable en artefactos de aislamiento
  efectivo del host **no comprobado y aceptado como riesgo**. No completar
  OBX-006/AC-OBX-006/OBX-012 con PASS por esta decisión ni por HMAC/HostIp.
  No inventar auditoría, scan, test nativo ni evidencia negativa.
- A2 es dueño de `docker-risk-override-product-disposition.md` y del eventual
  registro de producto sin cambio de alcance. A4 no lo escribe ni modifica
  criterios/PRD/PID. La aceptación futura debe mostrar la excepción tal cual;
  el plan y sus contenidos definitivos siguen requiriendo acuerdo A2/A4.
- No autorización de instalación/upgrade/reconfiguración, daemon/firewall/context,
  providers/credenciales/trust/permisos, global/native/Docker/browser, commits
  ni W5. A1 conserva freshness/presentación/go-ahead W4.6 como gate independiente.

Esta entrega solo crea esta disposición y enlaza el override en el registro
estricto del comité. No modifica arquitectura/resolución, contribuciones,
disenso/feedback históricos, reglas, snapshot o fuentes de producto.
