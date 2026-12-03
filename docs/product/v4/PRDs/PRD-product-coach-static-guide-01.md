# PRD — Guía pública estática de Product Coach

## Metadata
- id: `PRD-product-coach-static-guide-01`
- slug: `product-coach-static-guide`
- sequence: `01`
- state: `DONE`
- owner: Product Owner (`A2`)
- date: `2026-12-02`
- kind: `standard`
- pid_ref: `docs/product/v4/PID.md@d8d1f476859bf8a7b9b95230493be5d23856f048`
- pid_ref_history: []
- coverage_delta: `FR-NEW-1` (guía pública), nueva cobertura pendiente;
  no cambia la cobertura ni las garantías del runtime.
- depends_on: [`PRD-product-coach-role-id-alignment-01`] para mostrar nuevos
  códigos de Frontend/QA sólo tras comprobar el mapping del producto actualizado;
  leer la guía sigue sin exigir ejecutar ni instalar Product Coach.
- brief_ref: `.productcoach/tmp/PRD-product-coach-static-guide-01/brief.json`
- change_brief_ref: `.productcoach/tmp/PRD-product-coach-static-guide-01/change-brief.json`
- implementation_preauthorization: granted (`2026-12-02`,
  `conversation:explicit-build-and-continue-to-completion`); sólo guía estática
  y preparación Pages, sin commits, push, publicación ni cambios remotos.
- change_implementation_preauthorization: granted (`2026-12-02`,
  `conversation:guide-refinements-and-confirm-global-role-id-swap`), petición
  directa para el delta S2; sin pregunta redundante, ni permiso para omitir gates.
- visual_slice: true
- ui_review_pack_ref: `.productcoach/exchanges/PRD-product-coach-static-guide-01/ui-review-delta-2.md`
  (delta actual; `ui-review-pack.md` conserva la revisión histórica S1)
- post_implementation_review_required: true
- qa_validation_mode: `static-structural-and-manual-visual`
- e2e_validation_status: `not_requested`
- manual_validation_owner: `stakeholder`

## Resumen y objetivo
El visitante del repositorio debe comprender qué hace Product Coach, cómo avanza
una petición y quién decide cada cosa sin leer múltiples Markdown. Una página
en español ofrece una visión escrita y visual, un ejemplo y acceso a las fuentes.
Es documentación del producto, **no una aplicación que lo ejecuta ni su instalación**.
Éxito verificable: la guía permite localizar recorrido, roles, PID/PRD, ejemplo,
fuentes y forma de acceso; los criterios siguientes verifican esa cobertura,
sin atribuir una medición de comprensión de usuarios que no se ha realizado.

## Alcance
Incluido: página HTML autónoma en `docs/guide/index.html`, CSS inline, details
nativos, enlace de entrada en `README.md`, workflow de Pages que empaquete sólo
`docs/guide` y tests estructurales mínimos stdlib.

Delta 2 autorizado, aún sin implementar: desplazamiento suave respetando
movimiento reducido, volver arriba flotante en la parte inferior de la ventana,
más detalle entre etapas, eliminación íntegra del bloque final Estado de
referencia y códigos visibles Frontend A6/QA A7 sólo tras el mapping producto
actualizado por el PRD relacionado. No requiere JS ni una interfaz nueva.

Excluido: runtime, adapters, instaladores, dependencias/build, backend, dashboard,
analítica, instalación local de self-hosting como requisito del consumidor,
corregir documentación ajena/histórica, commits/push, activar Pages remotamente,
ejecutar despliegues o browser/E2E automatizado. La preautorización no es
aceptación final ni permiso para omitir readiness, revisión o validación.

## Casos de uso
- `UC-GUIDE-001`: visitante abre la guía desde el repositorio y entiende el ciclo.
- `UC-GUIDE-002`: lector consulta roles y diferencia PID de PRD; profundiza por anclas/details.
- `UC-GUIDE-003`: lector sigue un ejemplo y consulta las fuentes y sus limitaciones.
- `UC-GUIDE-004`: mantenedor conoce los pasos futuros para habilitar Pages sin
  suponer que la web ya está publicada.
- `UC-GUIDE-005`: lector navega sin movimiento no deseado, vuelve al inicio desde
  cualquier tramo y comprende la salida, el control y la vuelta de cada etapa.

## Requisitos
| ID | Resultado observable | Referencias |
|---|---|---|
| FR-GUIDE-001 | Entender interlocutor único, flujo visual/textual W1–W7, configuración W0, incrementos W8, roles A1–A8 y PID/PRD | PID UC-001–007/011/014; FR-001/007/014/016/017/023/032/059/060 |
| FR-GUIDE-002 | Seguir un ejemplo breve de petición, aclaración, definición, plan, implementación, revisión, validación y aceptación | PID UC-001–007; FR-030 |
| FR-GUIDE-003 | Acceder a fuentes canónicas sin bloque final Estado de referencia ni afirmaciones de compatibilidad no demostrada; no exigir copy de fecha/baseline/21-native | PID P-03/P-04; cambio oficial delta 2 |
| FR-GUIDE-004 | Encontrar la guía desde README y disponer de preparación e instrucciones Pages acotadas | nuevo PID FR-NEW-1 |
| FR-GUIDE-005 | Navegar por anclas con suavidad sólo sin preferencia de movimiento reducido y volver arriba mediante un enlace flotante inferior | change-brief delta 2 |
| FR-GUIDE-006 | Comprender salidas, controles y destinos de rechazo de workflows sin convertir la guía en un manual exhaustivo | change-brief delta 2; workflows canónicos |
| FR-GUIDE-007 | Leer Frontend Engineer A6 y QA Engineer A7 de forma coherente únicamente después de verificar el mapping actualizado del producto por el PRD relacionado | PRD-product-coach-role-id-alignment-01, dependencia explícita |
| NFR-GUIDE-001 | Leer el HTML localmente y en hosting estático sin instalación, build, JavaScript ni servicios de terceros | brief: simplicidad; PID NFR-007/010 |
| NFR-GUIDE-002 | Navegar contenido semántico legible en móvil/escritorio y con teclado | brief visual; UI pack |

El PID define la especificación aceptada; el PRD lleva cambios pendientes y su
historia, aplicados al PID al cerrar. Las stories son temporales. Roles no equivalen
necesariamente a ocho procesos simultáneos: revisión de Code Reviewer (`A8`) y
validación de QA Engineer requieren separación de productores o declarar
el fallback; Product Owner (`A2`) valida funcionalmente en Validation (`W6`).
Los nuevos códigos visibles no renumeran la instalación congelada que opera
este trabajo: sus instrucciones siguen usando Frontend A7 y QA A6. Esta guía
no migra ese runtime ni reescribe los registros históricos.

## Criterios de aceptación y coverage
| ID | Caso y resultado esperado | Requisitos | Verificación |
|---|---|---|---|
| AC-GUIDE-001 | Primera lectura muestra resumen, flujo ordenado con nombres/códigos W1–W7 y sus controles, W0 y W8 diferenciados, A1–A8 con responsabilidades y diferencia PID/PRD; contenido esencial no oculto | FR-GUIDE-001 | test de secciones/códigos y revisión funcional PO contra PID |
| AC-GUIDE-002 | Ejemplo ficticio de lista de tareas recorre petición→aclaración→PRD/AC→plan/autorización→implementación/revisión→validación→aceptación; no presenta preautorización, READY ni tests como aceptación | FR-GUIDE-002 | inspección de copy y test de presencia del ejemplo |
| AC-GUIDE-003 | A 320/1280px y zoom 200% el texto y flujo se leen sin scroll lateral; anclas, enlace saltar al contenido y details funcionan por teclado, con foco visible y contraste 4.5:1 normal/3:1 grande; HTML lang es, viewport y jerarquía semántica | NFR-GUIDE-002 | tests estructurales; comprobación manual stakeholder y post-review UX con evidencia, pendientes hasta observarlas |
| AC-GUIDE-004 | Abierto con file://, todo contenido principal y estilo funciona sin red: un HTML, CSS inline, fuentes de sistema, sin scripts, CDN, fuentes externas, analytics ni instalación; sólo los enlaces de profundización necesitan red | NFR-GUIDE-001 | HTMLParser stdlib, inspección de recursos y comprobación manual |
| AC-GUIDE-005 | Se conservan fuentes GitHub a PID/roles/workflows/PRD adapters; se elimina entero el bloque final Estado de referencia (fecha, baseline y caveat 21-native), sin recrearlo bajo otro título. Se puede conservar Limitaciones como enlace útil en fuentes; no se exige ese copy ni se afirma compatibilidad probada sin evidencia | FR-GUIDE-003 | resolver rutas/fragmentos offline; retirar asserts que exigen not_run/21/fecha/baseline, comprobar retirada del bloque y revisar copy semánticamente; sin prometer HTTP |
| AC-GUIDE-006 | README enlaza el HTML y explica descarga/apertura local y activación futura Settings→Pages→GitHub Actions; workflow sólo sube docs/guide y despliega ese artefacto con acciones oficiales, permisos mínimos y sin PR deployment; no hay cambios remotos ni URL presentada como activa | FR-GUIDE-004 | inspección README/workflow y tests de ruta de artefacto, triggers y permisos; no ejecutar workflow |
| AC-GUIDE-007 | unittest stdlib conserva estructura/links/recursos/acceso/Pages y negativos previos; ajusta expectativas de AC005 y añade checks focalizados de CSS motion-aware, enlace flotante y coherencia de códigos/copy del delta sin pretender demostrar interacción | todos | `python3 -B -m unittest tests.test_static_guide`; revisión de tests, sin browser ni nuevas dependencias |
| AC-GUIDE-008 | Navegación por anclas implementa scroll suave con CSS cuando no hay preferencia de reducir movimiento; con reduce conserva desplazamiento inmediato/auto. Sin JS, animación forzada o dependencia | FR-GUIDE-005; NFR-GUIDE-001/002 | inspección CSS/medias y test focalizado; observar manualmente ambas preferencias sobre HTML final, pendiente |
| AC-GUIDE-009 | Un enlace nativo visible Volver arriba, fijo abajo del viewport y dirigido a #inicio, funciona por teclado con foco/contraste y área mínima 44px. A320/1280 y zoom200 cabe sin scroll lateral y permite leer/alcanzar fuentes/footer/foco sin ocultación permanente; espacio inferior/safe-area y sin flotación en impresión | FR-GUIDE-005; NFR-GUIDE-002 | verificar ancla/CSS/tamaño/print estructuralmente y manualmente posición, teclado y destino final; pendiente, sin runner/E2E |
| AC-GUIDE-010 | Cada W1–W7 distingue salida, control y destino si no pasa según tabla siguiente; W0/W8 mantienen explicación breve de entrada/controles y vuelta. Feedback accionable, autorización y aceptación siguen separados; falta de evidencia no se presenta como bug | FR-GUIDE-006; FR-GUIDE-001/002 | inspección semántica PO/TL contra workflows y tests de cobertura de etiquetas/etapas, no snapshot de párrafos exactos |
| AC-GUIDE-011 | Después de evidenciar el mapping canónico del producto actualizado por PRD-product-coach-role-id-alignment-01, todo código público de Frontend es A6 y QA A7 (incluidos roles y W8); no se adelanta esa etiqueta ni se cambian pins/historia para conseguirla | FR-GUIDE-007; FR-GUIDE-001 | A1 verifica dependencia y evidencia del producto antes de S2; tests del texto público/mapping y revisión PO, sin ejecutar ni editar runtime desde esta guía |

S1 cubrió la definición original; revisión y validación permanecen históricas
con sus hashes. S2 propuesta cubre AC005 revisado y AC008–011, ajustes AC007 y
regresiones afectadas AC001/003/004; AC002/006 conservan evidencia válida donde
contenido/entorno sigan intactos. Los nuevos criterios no están implementados
ni aprobados por QA. AC003 conserva íntegro su requisito y su estado manual
pendiente anterior, no PASS. AC visuales: UI pack delta citado;
HTML semántico, contenido ordenado y responsive simple; no hacer el flujo una
imagen imprescindible ni depender de color/hover.

### Contrato de detalle entre etapas — AC010

| Etapa | Salida / control para continuar | Si no pasa |
|---|---|---|
| W0 Project Kick-off | Configuración válida antes de intake; puede ser mínima si se declina kickoff | Resolver configuración en W0, no arrancar W1 inválido |
| W1 Intake & Discovery | Brief confirmado suficiente, alcance congelado y sin incógnitas bloqueantes → W2 | Aclarar en W1, no inventar requisitos |
| W2 Definition & Refinement | PRD TO REFINE con criterios y delta PID, UX cuando hay interfaz → W3 | Refinar; si el brief no basta, feedback a W1 |
| W3 Readiness | Votos atribuibles PO/UX/TL, unanimidad → READY y W4 | TO REFINE y feedback concreto a W2 |
| W4 Technical Design & Planning | Arquitectura/stories/estándares, dependencias y UX aplicables, freshness y go-ahead o preauth → W5 | Viabilidad/freshness conflict a W2; sin autorización esperar, no programar |
| W5 Implementation | Historias y composición aprobadas por A8 → QA y W6 | Revisión rechaza al implementador; replanteo técnico a W4 cuando corresponda |
| W6 Validation | QA técnica, PO funcional y UX aplicable → informe validado para W7 | Defecto a W5; evidencia manual ausente conserva QA pendiente, no inventa fix/PASS |
| W7 Review & Acceptance | Stakeholder acepta, freshness pasa y se aplican cambios PID → cierre DONE | Feedback se clasifica: definición W2, defecto W5, nuevo alcance W1; conflicto de freshness a W2 conservando código |
| W8 Increment | PRD acotado y OK que delega cierre, freshness, revisión A8 y QA antes de cerrar | Feedback al paso responsable; cambio de alcance vuelve a definición, sin saltarse controles |

Es contrato editorial conciso: las etiquetas esenciales quedan visibles, detalle
extra puede usar los details nativos ya presentes; no sumar paneles ni JS.

## Fuentes, coherencia y dependencias
- PID v4 leído en el commit fijado, limpio de cambios locales; READY, baseline accepted.
- `PRD-product-coach-v4-harness-adapters-01`: DONE, aceptación
  `documentary-static-synthetic-v2`; 21 escenarios nativos `not_run`.
- PID actual y cierre aceptado prevalecen para copy frente a MANIFEST y README
  de dist con frases históricas. Se declara la discrepancia, no se corrigen esos archivos.
- No cambio de contratos del runtime ni dependencia de la instalación operativa
  local; ésta no se publica ni se documenta como requisito del consumidor.
- Dependencias de página: ninguna; Pages usa plataforma y acciones oficiales
  GitHub, no paquetes de terceros ni generador. Tech Lead (`A4`) confirma en W4.2
  gate/decision `not-applicable`: first-party de plataforma, sin third-party code.
  Versiones y evidencia oficial en arquitectura; no comité de adopción aplicable.
- Riesgos: publicación pendiente de autorización remota; enlaces de fuentes
  pueden evolucionar; mock no prueba rendering real. Mitigación: fuente explícita,
  artefacto mínimo y revisión manual visual, nunca PASS inventado.
- Preguntas bloqueantes: ninguna en definición; post-review y aceptación final pendientes.
- El bloque de estado se retira de la **página**, no de la historia de evidencia.
  Los hechos de validación documental de adapters siguen siendo hechos y no
  autorizan claims falsos; tampoco obligan a reintroducir el bloque eliminado.
- Dependencia pendiente de evidencia: mapping producto actualizado por
  `PRD-product-coach-role-id-alignment-01`. Este PRD sólo refleja sus etiquetas
  tras confirmación de A1; no implementa, acepta ni edita ese otro trabajo.

## Code changes propuestos
S1 histórica, cuatro archivos: `docs/guide/index.html`, `README.md`,
`.github/workflows/pages.yml`, `tests/test_static_guide.py`.
Arquitectura adoptada: `.productcoach/tmp/PRD-product-coach-static-guide-01/architecture.md`.
Plan validado: `.productcoach/tmp/PRD-product-coach-static-guide-01/stories/plan.json`;
story S1 con `planning_version=2`, acuerdo PO/TL sobre hash exacto.
Pre-review UX (`A3`) W4.3 de S1 se conserva en ui-review-pack.md.
Delta 2: S2 secuencial adoptada en W4; arquitectura
`.productcoach/tmp/PRD-product-coach-static-guide-01/architecture-S2.md`,
story `stories/S2.json` y plan `stories/plan-S2.json` bajo ese tmp. Proposal
anterior queda como antecedente. Boundaries **sólo** `docs/guide/index.html` y
`tests/test_static_guide.py`, acuerdo PO/TL sobre
`sha256:8e978548c2701af5ace627e643aa07b2a0e6bfc87f7e7acd5821b6ca7c950958`.
Helper delivery plan strict valid true; story y 61 reglas efectivas verificadas.
UX W4.3: `ui-ready-for-visual-implementation` en UI pack delta, no PASS manual.
README y workflow siguen intactos salvo replan necesario y autorizado; no
editar runtime, PID ni el PRD relacionado. S2 queda **blocked** por mapping externo
y gate final W4.6 pendiente; no código ni etiquetas futuras aquí.

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| ADD | FR-NEW-1 | — | Public repository visitors can understand Product Coach through a standalone Spanish guide with a written and visual workflow, role and PID/PRD explanations, an example and canonical source links. The guide is discoverable from the repository and prepared for static hosting without requiring Product Coach installation or claiming unverified native harness compatibility. |

Delta mínimo de documentación pública; ID provisional a asignar al cierre. El
PID READY no se edita durante definición.

## Freshness check record
Las entradas siguientes son de S1 y no certifican el delta S2 ni un mapping futuro.
- `2026-12-02`, preflight de definición (no sustituye W4.6):
  helper snapshot `pid_freshness.py check <PRD absoluto>`; pid_ref/current
  `d8d1f476859bf8a7b9b95230493be5d23856f048`, PID limpio, result `fresh`,
  ADD FR-NEW-1 pass, failing_operations [].
- `2026-12-02`, Freshness and go-ahead (`W4.6`), Product Owner (`A2`):
  helper snapshot `pid_freshness.py check <PRD absoluto>`; pid_ref/current
  `d8d1f476859bf8a7b9b95230493be5d23856f048`; PID limpio, result `fresh`,
  semantic_check `not_required`, ADD FR-NEW-1 pass, failing_operations [].
  Delta sólo añade documentación pública, sin contradecir baseline accepted ni
  convertir validación documental de adapters en garantía nativa.
- Preautorización existente concedida y vigente para este plan sin delta de scope;
  Product Coach (`A1`) registra su uso, sin nueva pregunta. No aceptación final.
- Repetir freshness en Freshness and PID changes (`W7.2`).
- Delta 2: nuevo checkpoint W4.6 pendiente tras readiness y evidencia del mapping
  relacionado; conservar pid_ref hasta comprobar posible cambio del PID con helper
  y revisión semántica. No aplicar ni rebasar cambios del otro PRD desde aquí.
- Precheck delta 2, `2026-12-02T23:53:59Z`, A2: snapshot pid_freshness check
  devuelve `fresh`; pid_ref/current `d8d1f476859bf8a7b9b95230493be5d23856f048`,
  PID limpio, semantic_check not_required, ADD FR-NEW-1 pass, failing_operations [].
  Es **precheck**, no gate final: tras evidencia roles de A1, repetir W4.6 final
  considerando cualquier actualización intervenida del PID.
- Preautorización directa del delta permanece concedida; A1 registra su uso al
  liberar implementación, sin nueva pregunta. No handoff W5 antes de ese gate.
- `2026-12-03`, **final W4.6 S2**, A2: prerequisito real aprobado por A1 en
  mapping-gate-S2.md y metadata producto Frontend A6/QA A7 confirmada.
  Helper snapshot freshness `fresh`, PID limpio; pid_ref/current
  `d8d1f476859bf8a7b9b95230493be5d23856f048`; ADD FR-NEW-1 pass,
  semantic_check not_required, failing_operations []. Gate final **pass**.
  A1 aplica expresamente la preautorización existente después de esa comprobación;
  registro `.productcoach/exchanges/PRD-product-coach-static-guide-01/go-ahead-S2.md`.
  Liberada implementación S2; no QA ni aceptación implícitas.

## Readiness committee record — histórico S1
- vote_record: `guide-readiness-1`,
  `.productcoach/exchanges/PRD-product-coach-static-guide-01/vote-record.json`.
- Votos originales preservados: PO (`A2`) approve; UX (`A3`) approve;
  Tech Lead (`A4`) approve, con sus justificaciones atribuibles íntegras.
- weighted_result: `4/4` (analítico, no decide).
- unanimity_result: `pass`; decision: `READY`; vote_iteration_count: 1.
- Product Coach (`A1`) consolida Vote consolidation (`W3.2`), sin dissent;
  Product Owner (`A2`) registra Readiness record (`W3.3`) el `2026-12-02`.
Este resultado no aprueba el delta 2 ni permite mantener READY retrospectivamente.

### Delta 2 — Readiness record (W3.3)
- Votos atribuibles sólo sobre cambio: referencia
  `.productcoach/exchanges/PRD-product-coach-static-guide-01/votes-delta-2.json`.
- Consolidación Product Coach (`A1`):
  `.productcoach/exchanges/PRD-product-coach-static-guide-01/readiness-consolidation-delta-2.md`.
- vote.v1: `.productcoach/exchanges/PRD-product-coach-static-guide-01/vote-record-delta-2.json`;
  los tres votos originales permanecen idénticos.
- vote_iteration_count: 2; weighted_result: `4/4`; unanimity_result: `pass`;
  decision: `READY`, sin dissent. No hubo voto fallido ni reset de historia S1.
- Product Owner (`A2`) registra `TO REFINE -> READY` en W3.3. La dependencia
  externa y el gate final W4.6 siguen pendientes: READY no autoriza código aún.

## Implementation record
`2026-12-03`, cierre: S1 y S2 completadas, revisión A8 independiente aprobada
para ambos bytes y composición; A6 validación `static-structural-and-manual-visual`
con 14/14 PASS, cero defectos; stakeholder confirmó comprobación manual final.
Evidencia: `code-review.md`, `code-review-S2.md`, `validation.md`, `validation-S2.md`,
`visual-evidence-S2.md`, `manual-confirmation-final.json`. Sin deuda ni incrementos
propuestos. Sin refresh, instalación, E2E remoto ni publicación remota.

S1 implementada en los cuatro archivos previstos; historia y composición integrada
aprobadas por Code Reviewer (`A8`), ciclo 1, sin hallazgos y con fingerprints
actuales coincidentes. Completion de Tech Lead (`A4`):
`.productcoach/decision-logs/PRD-product-coach-static-guide-01/completion.md`;
revisión: `code-review.md` en la misma carpeta. Pendientes de código/deuda e
incrementos propuestos: cero. Registro definitivo de cierre pendiente; esto
no declara validación completa ni aceptación.
La aprobación A8 de S1/composición sigue vinculada exclusivamente a los cuatro
SHA-256 de code-review.md, no a futuros bytes S2. Conservar su asignación
persistente `ses_dc881d598ffedayS5f3rb10GoF` para revisión del delta; este contexto
productor de definición no ejecuta A8. S1.json/plan y loops no se migran ni editan.

## QA y Closure record
### Delta S2 — QA transition (W5.4)

`2026-12-03`, Product Owner (`A2`), contexto real
`ses_dc4cd54a0ffe0OAUI0uNErqZoP`, pack documental secuencial, a solicitud de
Product Coach (`A1`): **READY -> QA**. Recibidos explícitamente los gates de
Code Reviewer (`A8`) de S2 y composición aprobados en code-review-S2.md,
handoff-S2-A8-A2.json aceptado y completion-S2.md de Tech Lead (`A4`).
Los cuatro hashes actuales coinciden con la revisión; README/Pages S1 intactos.
Pendientes/deuda de código y propuestas de incrementos: cero; evidencia manual
AC003/008/009 aún pendiente, no defecto ni aceptación. Handoff de este delta:
`.productcoach/exchanges/PRD-product-coach-static-guide-01/handoff-S2-W5-W6.json`.
Los textos anteriores de preparación/bloqueo S2 son históricos: final W4.6
y liberación constan arriba; esta anotación no cambia alcance, AC ni plan.

### Histórico S1

`2026-12-02`, Product Owner (`A2`), QA transition (`W5.4`):
`READY -> QA` a solicitud de Product Coach (`A1`), después de verificar completion
y ambos gates A8 sobre los mismos cuatro archivos. Handoff W5→W6:
`.productcoach/exchanges/PRD-product-coach-static-guide-01/handoff-W5-W6.json`.
El informe posterior `validation.md` en decision-logs registra 6 AC PASS
históricos y AC003 evidence_missing/manual-pending; sin defectos reproducidos,
gate W6 no superado. Zoom200, teclado y toda la página a320 siguen sin observar.
Sin aceptación.
Stakeholder confirmó manualmente la página como correcta y aceptó el resultado;
A1 lo registró en `manual-confirmation-final.json` y `stakeholder-acceptance.md`.
Operación FR-NEW-1: `applied`, sin contradicción con `FR-072` del otro PRD.
Commit documental y de implementación autorizados localmente; sin push.

### Reapertura por alcance autorizado, no cierre ni corrección de DONE
`2026-12-02`: nuevo change-brief frozen de A1 (0.98, sin incógnitas) autoriza
refinamiento ordinario del estándar abierto: **QA -> TO REFINE**. Es una nueva
decisión de alcance, no un fallo de implementación deducido de AC003 ni el
camino excepcional de bounded blocking amendment. No hay `corrects` de DONE,
aceptación anterior inventada, deuda de código creada automáticamente ni cambio
de snapshots. La preautorización directa del delta no es un risk override.
Revalidar sólo áreas cambiadas y regresiones plausibles; pruebas/evidencia de S1
se reutilizan únicamente mientras su contenido/contrato/entorno sea aplicable.

## Historial de estado
- `2026-12-02`: Product Owner (`A2`) crea `DRAFT` tras diagnóstico UX.
- `2026-12-02`: Product Owner (`A2`) integra review UX y viabilidad TL
  (`.productcoach/tmp/PRD-product-coach-static-guide-01/refinement.md`), sin
  incógnitas bloqueantes; `DRAFT -> TO REFINE`. No READY aún.
- `2026-12-02`: Product Owner (`A2`) registra consolidación de Product Coach
  (`A1`), unanimidad pass, iteración 1: `TO REFINE -> READY` en W3.3.
- `2026-12-02`: Product Owner (`A2`) registra gates A8 y completion A4:
  `READY -> QA` en W5.4; no cambio de requisitos ni AC, no aceptación.
- `2026-12-02`: Product Owner (`A2`), cambio explícito
  `conversation:guide-refinements-and-confirm-global-role-id-swap`:
  `QA -> TO REFINE`, delta 2 de documentación; votos nuevos sólo del delta,
  sin READY, sin aceptación y sin pérdida de AC003 manual pendiente.
- Delta 2 W3.3: Product Owner (`A2`) registra la consolidación A1 iteración 2,
  `4/4`, unanimidad pass: `TO REFINE -> READY`. AC003 sigue manual-pending;
  falta gate de mapping producto y W4.6 final, sin implementación ni aceptación.
- `2026-12-03`, Product Owner (`A2`), W5.4 S2 solicitado por A1:
  `READY -> QA` tras gates A8 S2/composición, completion-S2 y hashes coincidentes.
  Sin cambios de definición/AC ni aceptación; validación manual sigue pendiente.


## Cierre

- `2026-12-03`, Spin: `fresh`, PID limpio, ADD aplicada con ID final `FR-073`.
- Aceptación explícita del stakeholder en `stakeholder-acceptance.md`.
- PRD `QA -> DONE`; commit documental local sin push.
