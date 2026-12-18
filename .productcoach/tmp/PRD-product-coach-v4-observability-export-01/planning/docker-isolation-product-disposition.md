# Docker isolation — disposición de producto para escalación W4.2

## Identidad y alcance temporal

- work_id: `PRD-product-coach-v4-observability-export-01`.
- Actor: Product Owner (`A2`); destinatarios: Tech Lead (`A4`) y Product Coach (`A1`).
- Fecha: `2026-12-10`; contexto `ses_da4e22dfcffe8V3I65O4fJHhRh`.
- `execution_mode=subagent`; `independence=not_required`; modo `plan`.
- Proyecto / fuentes W4 live: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- `phase_lock=definition`; único destino autorizado: este artefacto operativo temporal bajo `.productcoach/tmp/<work-id>/planning/`.
- PRD canónico `docs/product/v4/PRDs/PRD-product-coach-v4-observability-export-01.md` permanece `READY`. Solicitud de implementar vigente, sin aprobación del plan W4.6.
- Snapshot futuro W5/W6 conservado: `.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909` bajo el proyecto. No se cargó, comprobó, actualizó ni modificó para esta disposición W4.
- No joint stories, adopción, W4.6, PRD/PID/config, implementación, Docker, instalación home/global, llamadas nativas/browser, commits ni otros agentes. Sin nueva telemetría ni conteos reconstruidos; coordinación puede enlazar este resultado.

## 1. Recomendación PO

**Clasificación: corrección técnica dentro del alcance existente / decisión de compatibilidad y aislamiento de implementación. No nuevo requisito de producto.**

**Recomiendo a A1 ofrecer como opción preferida autorizar una corrección documental y revisión acotadas del guard Docker, preservando el mismo loop y la familia SEC-HTTP-04.** No iniciar automáticamente una revisión 3. No aceptar exposición ni riesgo implícitamente. A1 obtiene la decisión del stakeholder por la escalación ya indicada; A4 consolida desacuerdo/votos y concreta la solución técnica.

El guard debe exigir evidencia suficiente de aislamiento del motor/backend **y** del perfil efectivo de red propiedad de la stack antes de permitir start/exposición/drain/envío. Engine >=28.0.0 es un ejemplo de baseline documental para el defecto <28, no prueba suficiente de toda configuración; un backport/backend equivalente necesita evidencia primaria aplicable, no una comparación de versión inventada. Antiguo sin equivalencia acreditada, desconocido o aislamiento no verificable → no habilitar la stack ni su envío; conservar captura/local outbox permitidos y estado degradado seguro.

**En esa frontera no hace falta enmendar el PRD ni repetir W2/W3.** Sí hace falta corregir el contrato de arquitectura/compatibilidad propuesto y someter su contenido exacto a la revisión atribuible autorizada. Este archivo no subsana ni aprueba técnicamente ese contrato.

## 2. Evidencia y por qué no cambia la intención de SD-OBX-019

Fuentes leídas del directorio `planning/`:

- `dependency-security-review-v2.md`, especialmente §§2, 4 y 5: los hallazgos originales de Grafana/APK, npm, issuer Codex y worker/parser/DB están cerrados **en diseño**; falta el gate de aislamiento del backend/publicación.
- `dependency-security-vote-v2.json`, `vote.rejection_feedback`: reject/FAIL de revisión 2, categoría `evidence_missing`, familia SEC-HTTP-04 y criterios solapados; conserva `prior_attempts`.
- `dependency-resolution-v2.md`, target Docker en §2 y perfil §6; `architecture.md` §§13 PO-5/6 y 14: publicación/ownership/generation, challenge y lease, sin guard explícito de motor/red equivalente.
- Votos individuales `dependency-tl-vote-v2.json` y `dependency-proposer-vote-v2.json`: approve del target v2, no aprobación del guard aún inexistente ni adopción unánime.
- `core/delivery.md` §§Scope and durable pending work y Verification: A2 valora alcance, A4 límites técnicos, A1 obtiene decisiones; más coste, un test nuevo o un defecto que cruza límites no crean por sí mismos requisitos.

Referencias de revisión, no hashes nuevos calculados por A2: set v2 `19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266`; resolución `c0f9e60ac4b6c438b0b38b983228bf94f0670fb611dfb66d565aaf702ab22e16`; arquitectura `89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740`. Las conclusiones/votos existentes se refieren a ese contenido; cualquier corrección requiere identificar el contenido nuevo sin sobrescribirlos.

La evidencia Docker nueva es la documentación primaria citada y contrastada por QA: `https://docs.docker.com/engine/network/port-publishing/`, advertencia sobre releases anteriores a 28.0.0 y vecinos L2, más direct routing/gateway modes. A2 no repitió la investigación de seguridad, inspeccionó el host, ejecutó un exploit ni comprobó la versión Docker del usuario.

Lectura de producto:

1. `SD-OBX-019` exige usar Docker/Compose instalado y verificar stack/contratos, sin matriz SO. **No promete soporte universal de todos los motores, releases o modos de red**; tampoco ordena instalar, actualizar o reparar el host.
2. `SD-OBX-006`, Scope Local central service y `OBX-006` definen servicio local, con puertos solo loopback; `AC-OBX-006` no se satisface para el resultado local si la publicación declarada permite la exposición L2 documentada. Una etiqueta `HostIp=127.0.0.1` no basta para resolver ese riesgo conocido.
3. Las mismas decisiones ordenan degradación sin bloquear el trabajo cuando el servicio no puede usarse de forma válida. «Attempt startup» está sujeto a aprobación/permisos y compatibilidad: no exige lanzar a sabiendas una exposición incompatible.
4. El guard concreta cómo cumplir simultáneamente aislamiento y continuidad; no añade acceso remoto, OS matrix, actualizador, firewall manager ni daemon.
5. HMAC/proof autentica posesión de clave/contexto, no aislamiento de red, cifrado ni channel binding. Conservar proof+ownership+generation/lease, pero no usarlos para descartar el caso L2 ni extender exclusiones same-UID/Docker-admin a vecinos de red.

La elegibilidad de un backend es una condición técnica para la **stack opcional**, no una condición nueva para poder trabajar con Product Coach. No se exige que el consumidor actualice Docker para continuar offline.

## 3. Frontera exacta recomendada para la corrección

A4 debe resolver y documentar, sin implementarlo ahora:

- Guard de capacidad/versionado/equivalencia del motor/backend efectivo y comprobación del perfil de red **realmente aplicado** a la stack propia; no solo major version, Compose YAML declarado o ausencia de publicación de PostgreSQL.
- Excluir rutas incompatibles, incluidos `routed`, `nat-unprotected` y direct-routing/forwarding que anulen aislamiento; versión >=28 no autoriza ignorar estas condiciones. A4/QA determinan qué evidencia efectiva es suficiente dentro de permisos/presupuestos, sin prometer verificar arbitrariamente todo el host.
- Gate anterior a start/exposición y a drain/envío de capacidades/observaciones; incertidumbre, permisos denegados, datos obsoletos/cambio de generación o equivalente no acreditado fallan a estado offline. Reevaluación acotada en fronteras/lifecycle pertinentes, no watcher ni polling.
- No upgrade/install de Docker, cambio de daemon/firewall/contexto/trust/proveedores/credenciales/permisos. La definición de red propiedad de PC debe estar dentro de su paquete/setup aprobado y no reconfigurar redes ajenas o globales.
- Preservar el control de endpoint fake/unknown, proof/ownership y rechazo de redirects; no enviar para «probar si funciona». No transmitir metadata a un puerto arbitrario antes del gate.
- Estado local con razón segura de servicio no elegible/aislamiento no verificable, alcance y fecha; acknowledgment de condición sigue siendo global y no repetido según su contrato, pero nunca habilita una exposición ni suprime permisos nativos.
- Si se descubre una **stack ya corriendo** con aislamiento no acreditado, bloquear nuevo uso/envío no demuestra que sus puertos hayan quedado cerrados. A4 debe precisar manejo de lifecycle de la stack propia bajo autorización existente y estado/escala si no puede retirar esa exposición; no tocar servicio ajeno, host ni borrar historia. No alegar «sin exposición» solo por retornar offline en el cliente.

No prescribe A2 una implementación del guard, una red concreta ni nuevos componentes. Si A4 solo puede obtener seguridad cambiando el host o reduciendo la obligación local, debe devolver ese límite antes de aprobar el contrato.

## 4. Impacto sobre requisitos y criterios existentes

| Obligación canónica | Impacto de aceptación, sin nuevo ID de producto |
|---|---|
| SD-OBX-006/019; OBX-006; AC-006 | Demostrar aislamiento local efectivo en backend elegible; gate negativo para antiguo/unknown/red incompatible. Ni HostIp declarado ni MAC genuino bastan. No prometer compatibilidad universal. |
| OBX-012/028; Dependency evaluation | Perfil de backend/red pasa a ser condición explícita de la selección revisada y release checks. Mantener evaluación W4 abierta hasta resolución válida; no considerar parche instalado o gate ejecutado ahora. |
| OBX-005/017/018; AC-005/011/020 | Host no elegible continúa trabajo con registro/fallback, sin bypass, arranque inseguro, auto-upgrade o daemon. Status explica por qué no hay stack disponible; respeta presupuestos de overhead. |
| OBX-002/011; AC-020/031 | Verificación acotada en lifecycle/fronteras, no campaña SO, modelo adicional, SLA realtime ni proceso host transportador. Un refresco de dashboard no arranca/remedia la stack. |
| OBX-007/018/025; AC-003/017 | Outbox segura se conserva; gate fallido no avanza ack/cursor ni borra cola/historia/volúmenes. En host elegible posterior, drain idempotente y ack solo tras commit durable real. Captura pre-persistencia sigue con sus límites, no losslessness universal. |
| OBX-019/020/021/027; AC-012/019/033 | Captura aprobada puede persistir metadata local permitida sin stack; no debilitar allowlist, source coverage, native observed ni prohibición de contenido. Aceptar riesgo de red no equivale a waiver de privacidad o atribución. |
| OBX-014; AC-009/010/021/031/032 | En backend no elegible, primera apertura/dashboard nuevo puede no estar disponible: explicarlo fuera de Grafana. No marcar dashboard completo o «sin datos» por error de aislamiento. Probar primera apertura real en entorno elegible y estados/fallback correspondientes por separado. |

No reabro hallazgos ya cerrados ni recalifico sus pruebas futuras como defectos de selección. La aceptación A3 pre-UX comunicada se conserva; status que materialice esta condición debe seguir el lenguaje/estados existentes, sin añadir nuevos workflows o botones de reparación host.

## 5. Consecuencias release, fixtures, native y fallback

- **Compatibilidad de release:** declarar transparentemente que el servicio necesita un backend instalado con aislamiento documentado y perfil efectivo compatible; en el resto, Product Coach continúa offline. No anunciar «funciona en cualquier Docker existente». No distribuir un Docker nuevo ni inspeccionar/modificar el del usuario para obtener esta disposición.
- **Corrección W4 vs realización:** cerrar ahora contrato y evidencia primaria del guard; la realización/version detection/network checks/listeners/negativos pertenece a pruebas futuras autorizadas W5/W6. No exigir ejecutar Docker ahora para poder describirlo, ni confundir una propuesta cerrada con prueba runtime.
- **Fixtures finitas:** matriz de capacidades, no SO: motor baseline seguro+red segura; antiguo con/sin equivalente acreditado; versión/backend unknown; red desconocida/incompatible aunque Engine moderno; permiso denegado; generación/evidencia cambiada; stack preexistente no acreditada. Expected: únicamente el caso acreditado puede habilitar lifecycle/send tras los otros checks; restantes offline, sin nuevo start/exposure/drain, sin avance de ack ni settings host modificados. Los casos existentes de fake endpoint, MAC válido sin ownership y lost ack se reutilizan por referencia y se amplían solo por impacto.
- **Stack real:** en un backend elegible autorizado, comprobar networking efectivo y accesibilidad local según estrategia A4/QA, durabilidad después de reinicio y no publicaciones/rutas incompatibles. Fixtures de inspect o un test de bind no prueban por sí solos exclusión L2. No requerir instalar versiones inseguras, cambiar firewall ni generar una campaña contra la red real para crear evidencia; si la evidencia necesaria no es accesible, estado pendiente/no elegible, no fake PASS.
- **Native:** `AC-012` conserva run observado autorizado por harness/API/provider; eventos inyectados no son captura observada. Un ensayo nativo puede aportar evidencia de captura/persistencia local si eso fue lo observado, pero no acredita end-to-end stack, red segura, consulta o dashboard que no se ejecutaron. Sin entorno/autorización para una comprobación requerida, mantener su evidencia pendiente; no cerrar entrega por «todos unavailable».
- **Durabilidad offline:** crecerá backlog y puede no actualizarse Grafana hasta que exista entorno elegible y una nueva frontera/sync. Esto es degradación prevista, no pérdida aceptada, ahorro ni garantía de entrega eventual sin invocación. Errores de almacenamiento y límites de observación siguen visibles; sin purga automática ni promesa de durabilidad donde no pudo persistirse.
- Las restricciones actuales de instalación/configuración/native pagado/browser/commits y el snapshot pin no cambian. Las pruebas futuras necesitan su autorización y el runtime W5/W6 comunicado, sin refrescarlo con el diseño live.

## 6. Qué decisión corresponde a A1 y cuándo sí cambiaría el PRD

**Recomendación de opciones para A1, no pregunta formulada por A2:**

1. **Corrección + revisión acotada — recomendada.** Autorizar continuar sobre SEC-HTTP-04 con el guard y límites de §3, preservar hallazgos cerrados/evidencia/contadores y revisar el contenido exacto nuevo. No es autorización de implementación, nueva ronda automática, adopción ni W4.6. No requiere enmienda PRD mientras no se cambie el outcome local/offline.
2. **Aceptar riesgo — no recomendada y no obtenida.** Debe describir exactamente backend/red/exposición/datos afectados, alcance temporal, consecuencias y decisión del stakeholder. No transforma reject v2 en approve ni AC-006 en PASS. Si significa permitir servicio accesible por L2/no local en condiciones conocidas, **sí cambia la obligación de producto**: afecta Scope Local central service, SD-OBX-006/019 y sus supersedes aplicables, OBX-006/AC-006 y la representación de seguridad/compatibilidad. A2/A4 deben delimitar y tramitar esa modificación de definición con A1 y los gates aplicables antes de ejecutar; no aplicar aquí la excepción de enmienda W5/W6, que no está en curso. No basta añadir una nota de waiver al plan para contradecir el PRD READY. Las invariantes y privacidad metadata-only no son dispensadas.
3. **Parar/posponer.** Conservar READY, evidencias y rechazo, sin adopción, nuevo intento ni plan aprobado; registrar por A1 el punto de reanudación. No equivale a declarar el producto inviable ni a abandonar el histórico.

Tampoco estaría dentro de esta corrección exigir al usuario instalar/actualizar Docker, administrar su daemon/firewall, garantizar todos los backends/SO, añadir un transport daemon o eliminar la validación nativa: cualquiera de esas propuestas necesitaría decisión/alcance separado y, cuando cambie el producto, enmienda explícita. No se solicita ninguna.

`core/delivery.md` permite distinguir la obligación existente de una extensión; no resetea límites. Aunque una corrección ordinaria in-scope no precise nueva pregunta de producto, **esta escalación de loop sigue requiriendo decisión por A1**. La nueva evidencia Docker no reinicia la familia `SEC-HTTP-04`, categoría `evidence_missing`, ni borra `prior_attempts`; no autorizo otra iteración por cuenta propia.

## Conclusión para coordinación

**Guard fail-closed recomendado como corrección in-scope, sin enmienda PRD en la frontera propuesta.** Coste de producto explícito: algunos entornos Docker instalados no habilitarán servicio/dashboard hasta acreditar aislamiento; el trabajo/captura local permitida continúan con backlog y estado honesto. No hay promesa all-engines ni risk/privacy waiver.

No hace falta más información de producto para emitir esta recomendación, pero la **decisión de continuación/riesgo/pausa sigue pendiente del stakeholder vía A1**. A4 conserva arquitectura y consolidación del desacuerdo; A2 no las duplica, no emite voto de adopción ni confirma historias/W4.6. Esta disposición no afirma corregido el contrato, verificado el host o obtenido el consentimiento.
