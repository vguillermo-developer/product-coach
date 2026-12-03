# PRD - Alineación global de IDs de roles Product Coach (01)

## Metadata
- id: `PRD-product-coach-role-id-alignment-01`
- slug: `product-coach-role-id-alignment`
- sequence: `01`
- state: `DONE`
- owner: `product-coach` — contenido Product Owner (`A2`)
- date: `2026-12-02`
- pid_ref: `docs/product/v4/PID.md@d8d1f476859bf8a7b9b95230493be5d23856f048`
- pid_ref_history: []
- coverage_delta: `partial` — cambio de identidad sobre actores, nombres, implementación, validación, overlays, modelos y portabilidad aceptados; sin reclamar nueva cobertura nativa
- depends_on: []
- related_work: `PRD-product-coach-static-guide-01` (coordinación de etiquetas, no dependencia de implementación ni autorización cruzada)
- source_brief: `.productcoach/tmp/PRD-product-coach-role-id-alignment-01/brief.json`
- implementation_preauthorization: `granted (2026-12-02, conversation:guide-refinements-and-confirm-global-role-id-swap)` — no sustituye readiness, planificación, review, QA ni aceptación final
- visual_slice: `true` — etiquetas públicas de identidad en catálogo, metadata y copy de reportes; sin rediseño web, con guía HTML en PRD separado
- ui_review_pack_ref: `.productcoach/exchanges/PRD-product-coach-role-id-alignment-01/ui-review-pack.md`
- post_implementation_review_required: `true`
- qa_validation_mode: `static-structural-unit-and-contract`
- e2e_validation_status: `not_requested`
- manual_validation_owner: `stakeholder`
- operating_toolset: snapshot `248e84d6f87c065ddb2794fc9966bf659ea6520a3d924ccde0b93fd92060a6c2`, pin verificado; conserva QA Engineer (`A6`) / Frontend Engineer (`A7`)

## Resumen y objetivo

El stakeholder confirmó el intercambio **en todo el producto**, no sólo en la
web: **Frontend Engineer (`A6`) y QA Engineer (`A7`)**. Quien use el producto
resultante debe encontrar las mismas identidades en roles, permisos de trabajo
declarados, workflows, herramientas, tests y adaptadores generados. Cambian los
códigos de estos dos roles, no sus responsabilidades, slugs ni independencia.

Esta definición distingue el producto vivo que se modificará del runtime
congelado que ejecuta este trabajo. Aquí QA operativa sigue siendo `A6`, frontend
operativo sigue siendo `A7`; no se altera ese pin ni se renombra su evidencia.
El PID `READY` conserva su contenido aceptado hasta el cierre de este PRD.

## Alcance incluido
- Permutar una vez los bindings de Frontend y QA en fuentes normativas vigentes:
  `SKILL.md`, `agents/`, `core/`, `skills/`, `workflows/`, estándares distribuidos
  `standards/`, herramientas y documentación operativa vigente.
- Mantener SWE (`A5`), Code Reviewer (`A8`), PO (`A2`), UX (`A3`), TL (`A4`) y
  Product Coach (`A1`) sin cambio de función ni derechos.
- Actualizar contratos y casos sintéticos actuales, listas de actores,
  asignación de overlays/modelos y comprobaciones de gates; preservar fixtures
  explícitamente históricos como evidencia de su contrato anterior.
- Regenerar `agents/INDEX.md`, proyecciones y registros declarados de `dist/`
  únicamente con el builder oficial, conservando el contexto existente
  `shipped_defaults`, `harnesses=all`.
- Documentar el corte de compatibilidad versionado, el significado histórico y
  la transición explícita de consumidores, sin conversión silenciosa.
- Coordinar con Product Coach (`A1`) la etiqueta objetivo para la guía en su
  propio PRD; la coherencia pública combinada se comprueba por referencias.

## Alcance excluido y límites de escritura
- No editar PRDs `DONE`, documentos v2/v3, mapas históricos de migración, evidencia
  histórica, telemetría existente, snapshots, pins o registros operativos en vuelo.
  Los anchors `migrated_from` que apuntan a actores históricos conservan su código
  original: no se permutan como si fueran bindings de ejecución nuevos.
- No tocar `docs/guide/index.html`, `tests/test_static_guide.py`, `README.md`,
  `.github/workflows/pages.yml` ni el PRD de guía: pertenecen a otro contexto.
- No editar `.productcoach/config.yaml` ni
  `docs/engineering/standards/{project,stack}.md`: son preferencias/estándares del
  proyecto consumidor/selfhost, válidos para su ejecución congelada actual.
- No instalar, publicar, hacer commit/push, probar clientes/modelos nativos,
  cambiar credenciales/proveedores/permisos, ni refrescar el toolset durante el PRD.
- No nueva infraestructura de migración, metadatos de versión en cada artefacto,
  aliases duales, motor multi-versión, nuevos roles, gates o workflows.
- No corregir estados antiguos `pending` ajenos ni el baseline de `.gitignore`.
  La excepción selfhost no se distribuye ni se convierte en feature de consumidores.

## Casos de uso
| Caso | Actor y resultado verificable |
|---|---|
| UC-RID-001 | Usuario de la versión nueva: asigna una historia visual a Frontend (`A6`), llega a review `A8` y validación QA (`A7`) sin inversión de derechos. |
| UC-RID-002 | Mantenedor: genera los tres adaptadores y verifica el mismo contrato canónico y el mismo contexto de modelos, sin editar salidas a mano. |
| UC-RID-003 | Responsable de proceso: interpreta una validación histórica `A6` como QA del contrato anterior, no como producción frontend de la versión nueva. |
| UC-RID-004 | Consumidor con override/estándar por código: conoce el cambio incompatible, conserva su instalación anterior para trabajo en vuelo y adopta la nueva sólo tras revisar explícitamente sus referencias. |

## Requisitos
- `RID-001` Identidad global: el producto resultante usa Frontend Engineer (`A6`)
  y QA Engineer (`A7`) en todos los bindings actuales, ejemplos normativos y
  salidas generadas. Los slugs `frontend-engineer` y `qa-engineer` no cambian.
- `RID-002` Funciones y gates: frontend sigue siendo productor visual/interactivo;
  QA valida técnicamente en `W6` y todas las AC en `W8`. `A8` conserva review de
  historias/integración; `A2` conserva validación funcional estándar. QA mantiene
  contexto fresco separado de productores; no se transfiere ese requisito a
  frontend. Se mantienen los fallbacks explícitos y límites existentes.
- `RID-003` Overlays y modelos: `proposer_engineer` admite SWE (`A5`) y Frontend
  (`A6`); `qa_security` se vincula a QA (`A7`); comité `A2/A3/A4` intacto. Tiers,
  modelos concretos, precedencia, fuentes y fallback conservan su significado
  por función; no se modifican elecciones personales.
- `RID-004` Compatibilidad: se publica una nota normativa de transición
  `role-id-alignment-v2` con la matriz de abajo y referencia a este PRD. No se
  reinterpretan registros ni se declara compatible una lectura cruzada de
  herramientas/artefactos entre ambos contratos.
- `RID-005` Fuentes y proyecciones: inputs canónicos y checks concuerdan;
  `agents/INDEX.md` y salidas generadas de `dist/` proceden del builder oficial.
  Build y check usan la misma raíz live, `--harness all`, sin `--project`.
- `RID-006` Conservación y coordinación: se respetan todas las exclusiones;
  Product Coach (`A1`) entrega al contexto de guía el mapa objetivo. Este PRD no
  reclama que la guía, el PID o una instalación existente ya hayan sido migrados.

## Contrato de transición y decisión explícita

| Contexto/contrato | Frontend | QA | Lectura, validación y adopción |
|---|---|---|---|
| `role-id-alignment-v1` (anterior al cambio) | `A7` | `A6` | Artefactos antiguos y trabajo en vuelo mantienen el significado original y herramientas de su instalación compatible. |
| `role-id-alignment-v2` (resultado nuevo de este PRD) | `A6` | `A7` | Fuentes live y nuevas proyecciones tras el cambio. Sólo artefactos de ese contrato se interpretan con esas herramientas. |

La identidad de instalación/fuentes y la procedencia existentes determinan el
contrato; **no** la fecha, el estado del PRD ni adivinar por un `A6` aislado.
La nota nueva vive en `docs/product/v4/migration/role-id-alignment-v2.md`;
`core/naming.md` y `MANIFEST.md` la referencian. No se cambia el número de una
release oficial ni se afirma publicación por nombrar esta revisión del contrato.

- Lectura/continuación de trabajo v1: usar su instalación compatible conservada.
  No ejecutar validadores, reportes o conformance v2 sobre evidencia v1 y
  presentarlos como válidos o atribuidos correctamente. Sin procedencia suficiente,
  declarar contrato no determinado y pedir contexto; no inferir reasignación.
- Reportes cruzados no se soportan en este cambio. Mantener reportes separados
  con contrato/procedencia declarados. No mezclar agregados `A6/A7`, aplicar un
  alias o reetiquetar eventos existentes. La nueva herramienta no promete
  lectura retrocompatible; no se añade una capa de compatibilidad implícita.
- Antes de adoptar v2, revisar referencias propias `A6/A7` (overrides de modelo,
  `applies_to`, automatizaciones y nuevos planes). Cambiarlas sólo mediante la
  configuración/aprobación del proyecto consumidor y para su nuevo contexto;
  conservar el anterior mientras haya trabajo dependiente. No migrar en vuelo.
- Este repositorio tiene sólo remaps de tiers, sin overrides `models.agents`
  `A6/A7`. Su config no necesita permuta y no se escribe. Sus estándares de
  proyecto tienen `applies_to: [A4, A5, A7, A8]`: permanecen así para el helper
  congelado. Su revisión explícita se difiere a una futura adopción de pin;
  no se exige reproducir snapshots/selfhost en consumidores.
- La guía se ajusta desde `PRD-product-coach-static-guide-01` a v2, sin relabelar
  sus ejecutores operativos v1. A1 coordina ambos resultados antes de afirmar
  coherencia pública completa; no se crea una dependencia circular de aceptación.

`decision-supersedes`:
- `decision_id`: `RID-D01`
- `supersedes_decision_id`: selector de regla existente
  `core/naming.md@d8d1f476859bf8a7b9b95230493be5d23856f048#presentation-rules`
  (“Codes are never renamed”; no se inventa un ID de decisión histórico).
- `new_evidence_refs`: brief oficial, confirmación stakeholder
  `conversation:guide-refinements-and-confirm-global-role-id-swap`.
- `impact_assessment`: excepción explícita **sólo** para intercambiar Frontend/QA
  entre contratos v1/v2. La estabilidad de los demás códigos se mantiene; el
  significado v1 se conserva. No modifica la regla del snapshot que opera aquí.
- `owner`: Product Owner (`A2`), factibilidad Tech Lead (`A4`); confianza alta por
  confirmación explícita. Vigencia del producto pendiente de gates y aceptación.

## Criterios de aceptación y casos negativos
| ID | Caso y resultado esperado | Verificación prevista |
|---|---|---|
| AC-RID-001 | Roster actual, `used_by`, modos, stories, workflows y slugs muestran Frontend A6/QA A7 sin duplicados; la búsqueda residual sólo deja referencias explícitas v1/históricas o exclusiones declaradas. | Tests roster/layout, inventario de referencias y revisión semántica. |
| AC-RID-002 | Standard e Increment conservan el orden productor → A8 → QA A7 y PO A2 donde aplica. Un QA gate asignado a frontend A6, review asumido por TL o productor validándose se rechaza; QA separado pasa, fallback sin aislamiento sigue registrándose sin PASS independiente ficticio. | Handoffs, modes, redirection, delivery, telemetry y conformance gate bindings/order con casos positivos y negativos. |
| AC-RID-003 | Proposer A5/A6 y qa_security A7 válidos; qa_security A6 y proposer A7 inválidos; comité readiness igual. Defaults/overlays resuelven el mismo tier/modelo por función, incluidos overrides sintéticos diferenciados. | Vote/overlay tests, roster/model resolution, kickoff y adapters; no config real escrita. |
| AC-RID-004 | La nota v2 identifica corte incompatible, matriz, procedencia requerida, reportes separados y adopción explícita. Historial/pins/evidencia siguen byte a byte; no alias, conversión, validación cruzada prometida ni nueva metadata. | Diff dirigido, fixtures legacy preservadas/identificadas, pruebas del producto nuevo separadas de evidencia antigua y revisión de transición. |
| AC-RID-005 | INDEX y los tres packs/manifiestos/registros generados reflejan v2 y pasan fresh-render same-context. Un payload editado a mano o una mezcla de contexto sigue fallando los tests de drift existentes. | Builder build/check defaults/all, tests adapters/provenance; nunca edición manual de generado ni instalación nativa. |
| AC-RID-006 | La config y estándares propios, reparación del manager y archivos de guía se preservan. A1 dispone del mapa para el otro PRD; la verificación conjunta identifica divergencias reales antes de declarar coherencia pública. PID sólo cambia al cierre aceptado. | Diff contra baseline de entrada, evidencia por referencia de guía, freshness de cierre y comprobación de límites. |
| AC-RID-007 | Catálogo, metadata y report copy nuevos presentan Frontend Engineer (`A6`) / QA Engineer (`A7`) con Name (code), enlaces/slugs correctos y sin alias engañosos; la nota de transición identifica el mapa v1 por separado. Sin procedencia se declara significado no determinado, no se presume nuevo/antiguo. No se afirma rendering o QA visual final de una salida aún no generada. | A3 review semántico con evidencia textual actual/propuesta antes de readiness, W4.3 pre-review y W6.2 sobre salidas finales; tests de etiquetas/enlaces y separación de mapas. |

## Slice visual textual y revisión UX

La aclaración de A1 sobre el brief clasifica las etiquetas públicas como surface
visual (`visual_slice=true`), sin añadir comportamiento ni trasladar el diseño
de la guía. UX (`A3`) evalúa el catálogo Markdown actual y la propuesta de
mapping equivalente, metadata y Name (code); son evidencia textual equivalente
para este cambio, no una aplicación nueva que requiera screenshots inventadas.
`visual_evidence_status=provided`, limitado a esa superficie y fase.

La propuesta mantiene tablas, enlaces por slug, orden por ID, modos y jerarquía.
Frontend/QA no intercambian sus nombres ni funciones, sólo códigos. La revisión
W2 tiene `review_verdict=ui-ready-for-solutioning`; no declara rendering nuevo,
pre-review W4.3 completado ni post-review W6.2/QA final. A3 volverá a comparar
las salidas realmente generadas. Sus criterios son AC-RID-001/004/007, con
estados de catálogo vigente, transición explícita e historial v1 separado. El
UI pack contiene toda la rúbrica y límites de evidencia.

## Impacto, referencias y riesgos

La propuesta de definición y el inventario están en
`.productcoach/tmp/PRD-product-coach-role-id-alignment-01/definition-proposal.md`.
Referencias PID: `UC-005/006/008/009/013`, `FR-005/006/007/013/014/016/024/027/033/041/043/045/056/059/062`,
`NFR-001/002/003/006/007/009/010`, `DD-010/011/013/015`, `R-017`.

- Riesgo principal: una sustitución textual parcial puede invertir autoridad,
  independencia o atribución sin fallar un test nominal. Mitigación: casos
  negativos de actor/gate y revisión funcional por rol, no sólo grep.
- Consumidores por código: cambio deliberadamente incompatible; no se promete
  migración de preferencias/artefactos ni soporte cruzado. La nota de transición
  es parte de la entrega.
- Documentación normativa vigente y hechos históricos pueden coexistir: separar
  claramente esos contextos, no “corregir” registros de lo que realmente ocurrió.
- Sin nuevas dependencias third-party; evaluación de dependencia `not-applicable`.
- Baseline reutilizado, no repetido durante definición:
  `.productcoach/decision-logs/PRD-product-coach-static-guide-01/baseline-validation.md`
  (454 tests, 8 fallos preexistentes por exigencia literal de gitignore; no green
  global afirmado). Después del cambio de código, ejecutar checks afectados y
  globales antes de QA, distinguiendo ese baseline de regresiones nuevas.

## Propuesta de entrega y test plan

Una historia vertical secuencial propuesta (`S1`, aún no plan W4 adoptado):
“Usuario y mantenedor utilizan identidades v2 coherentes sin perder los gates ni
confundir evidencia anterior”. Implementador Software Engineer (`A5`, rol del
snapshot), revisión `A8` separada y persistente, QA operativa `A6` fresca e
independiente; los tests del producto bajo desarrollo esperan QA **A7**.

Tareas internas: contrato/nota y fuentes → herramientas/fixtures/tests → builder
oficial → evidencia. No dividir por capas ni crear comités por tarea. No hay
paralelismo ni recursos externos compartidos. W4 formalizará boundaries exactos,
standards_effective y acuerdo PO/TL, con pre-review textual A3, antes de
implementación; W6.2 revisará la superficie final, no sólo la propuesta.

Tras cambio de código, focused suites de roster/handoffs/modes/standards/kickoff/
telemetry/delivery/adapters/conformance; positivos y negativos de la tabla,
incluidas independencia, orden real y binding al actor correcto. Después:
`python3 -B tools/check_layout.py`,
`python3 -B -m unittest discover -s tests -t .` y
`python3 -B tools/conformance.py contract --harness all --scenario all`.
Builder: `python3 -B tools/build_adapters.py build --root <PROJECT> --harness all`
y `python3 -B tools/build_adapters.py --root <PROJECT> --check`, **sin
`--project` en ambos**, conforme `dist/BUILD.json` `shipped_defaults/all`.
No repetir una campaña intacta sólo por cambio de contexto; no ejecutar suite
global ahora, E2E, clientes o installs. La guía conserva sus checks propios.

## PID changes

Operaciones pendientes hasta aceptación explícita y cierre `W7`; se mantienen los
IDs del PID. Los Before de operaciones por ID citan literalmente el baseline
(espacios/saltos normalizables); las operaciones de sección son semánticas y
acotadas a bindings vigentes, no al relato histórico.

| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Scope included | Re-scope enumera A6 QA. | Enumerar QA A7, sin cambiar funciones ni alcance. |
| MODIFY | Operating model | Desarrollo A5/A7; validación A6; cadena A5/A7. | Desarrollo A5/A6; validación QA A7; cadena A5/A6; mismo orden, owners y responsabilidad. |
| MODIFY | Actors | QA A6, Frontend A7, proposer A5/A7 y qa_security A6. | QA Engineer A7, Frontend Engineer A6, proposer A5/A6 y qa_security A7; misiones y otros actores intactos. |
| MODIFY | Naming | Tabla A6 QA/A7 Frontend y códigos estables. | Tabla A6 Frontend/A7 QA; excepción versionada RID-D01 sólo para este intercambio, v1 histórico preservado; estabilidad de los demás códigos intacta. |
| MODIFY | Workflows | Implementación A5/A7 y validación técnica A6. | Implementación A5/A6 y validación técnica QA A7; gates, independencia, estados y rutas intactos. |
| MODIFY | Increment workflow | Implementador A7, gates/validación/reporte QA A6. | Implementador frontend A6, gates/validación/reporte QA A7; A8 y demás reglas intactos. |
| MODIFY | Technical stories (temporary) | Owner A5/A7; aceptación verificable por A6. | Owner A5/A6; aceptación verificable por QA A7, sin cambiar contenido/planificación. |
| MODIFY | Roles and executions | QA independiente A6; reviewer A8 persistente. | QA independiente A7, misma frescura/aislamiento y fallback; A8 sin cambio. |
| MODIFY | Anti-loop limits | Colisiones de implementadores A5/A7. | Colisiones A5/A6; mismos valores y contadores. |
| MODIFY | Observability | Métricas de independencia QA A6 y códigos sin corte de identidad. | Métricas nuevas de QA A7; contrato v1 conservado en evidencia/reportes anteriores, sin mezcla/relabel ni compatibilidad cruzada prometida; nota v2 por referencia. |
| MODIFY | Harness portability | Fallback menciona independencia A8/A6. | Fallback menciona Code Reviewer A8 y QA A7; sin nueva garantía nativa. |
| MODIFY | Interaction modes | Agent(code) A5/A7 y QA A6 tmp. | Agent(code) A5/A6 y QA A7 tmp; permisos y scopes intactos. |
| MODIFY | Model assignment | Default A6 QA y A7 Frontend. | Default A6 Frontend y A7 QA; tiers, modelos y precedencia intactos; revisión explícita de referencias propias antes de adoptar v2, sin modificar preferencias ni migrar en vuelo. |
| MODIFY | FR-013 | "`W5` supports multiple `A5`/`A7` instances in parallel with disjoint ownership; each parallel story runs in its own git worktree and temporary branch, and `A4` integrates them before the integrated review." | `W5` supports multiple `A5`/`A6` instances in parallel with disjoint ownership; each parallel story runs in its own git worktree and temporary branch, and `A4` integrates them before the integrated review. |
| MODIFY | FR-016 | "`W6` combines technical validation by `A6` and functional validation by `A2`; both are required." | `W6` combines technical validation by QA Engineer (`A7`) and functional validation by `A2`; both are required. |
| MODIFY | FR-033 | "`W8` approval gates are `A8` code review and `A6` validation of every acceptance criterion. For visual slices, `A3` reviews before and after implementation; its post-implementation verdict is part of the `A6` report, and a blocking finding fails validation." | `W8` approval gates are `A8` code review and QA Engineer (`A7`) validation of every acceptance criterion. For visual slices, `A3` reviews before and after implementation; its post-implementation verdict is part of the `A7` report, and a blocking finding fails validation. |
| MODIFY | FR-056 | "The stakeholder OK in `W8.2` authorizes implementation and closure when the `A8` and `A6` gates pass. A later rejection opens a new increment or PRD with `corrects`." | The stakeholder OK in `W8.2` authorizes implementation and closure when the `A8` and QA Engineer (`A7`) gates pass. A later rejection opens a new increment or PRD with `corrects`. |
| MODIFY | FR-062 | "Every step records `execution_mode` and `independence`. `A8` initially runs in a context separate from all producers of the reviewed code and may resume that review context across stories and retries while preserving separation. `A6` validation retains its independent fresh-context requirement. If independence is unavailable, record `not_achieved`, continue under the existing fallback and inform the stakeholder once per session." | Every step records `execution_mode` and `independence`. `A8` initially runs in a context separate from all producers of the reviewed code and may resume that review context across stories and retries while preserving separation. QA Engineer (`A7`) validation retains its independent fresh-context requirement. If independence is unavailable, record `not_achieved`, continue under the existing fallback and inform the stakeholder once per session. |
| MODIFY | DD-011 | "Increments are self-contained PRDs pinned by git commit; the PID is updated at closure. The standard definition path is optional for them; the `A8` and `A6` gates and the invariants are not." | Increments are self-contained PRDs pinned by git commit; the PID is updated at closure. The standard definition path is optional for them; the `A8` and QA Engineer (`A7`) gates and the invariants are not. |
| MODIFY | R-017 | "Shared contexts weaken role separation. Mitigation: independence required for `A8` and `A6`, recorded per step." | Shared contexts weaken role separation. Mitigation: independence required for Code Reviewer (`A8`) and QA Engineer (`A7`), recorded per step. |
| MODIFY | Success criteria | Independencia registrada para A8/A6. | Independencia registrada para Code Reviewer A8/QA A7 en contrato v2; evidencia v1 mantiene procedencia y significado. |
| ADD | FR-NEW-1 | — | The current role identity contract is `role-id-alignment-v2`: Frontend Engineer is `A6` and QA Engineer is `A7`, with unchanged responsibilities and gate semantics. Prior `role-id-alignment-v1` records retain Frontend `A7` and QA `A6`; artifacts and tools from different contracts are not silently mixed or migrated. Consumers explicitly review their code-based references before adoption. |

No cambiar PRD breakdown, preguntas resueltas ni hechos de ejecución histórica
para fingir que los actores originales usaron otros códigos. El PID aceptado se
actualiza sólo mediante estas operaciones en cierre; su estado/baseline no se
“repara” como parte de esta definición.

## Freshness check record
- Pin inicial: PID sin cambios locales, último commit
  `d8d1f476859bf8a7b9b95230493be5d23856f048`, baseline leído con `git show`.
- Comprobación documental W2 con helper del snapshot y `--repo <PROJECT>`:
  `fresh`, ocho operaciones por ID pasan (siete MODIFY y un ADD), sin operaciones
  fallidas. Las catorce operaciones de sección requieren juicio semántico;
  no se presentan como verificación mecánica completada.
- `W4.6` preimplementación: helper snapshot, PID actual y pid_ref
  `d8d1f476859bf8a7b9b95230493be5d23856f048`; `fresh`, PID limpio y sin operaciones
  fallidas. Evidencia `.productcoach/tmp/PRD-product-coach-role-id-alignment-01/freshness-W4.6.json`.
  A2 confirma semánticamente las catorce operaciones de sección: sólo cambian
  bindings actuales y documentan el corte v1/v2, sin reescribir hechos históricos;
  no hay commits PID posteriores ni contradicción pendiente.
- W4 adoptado: architecture.md, stories/S1.json y stories/plan.json del work;
  61 estándares efectivos del snapshot con proyecto real, plan joint v2 válido.
  Acuerdo PO/TL `sha256:1881dcd488e0130e285b8a5ab65802359a66584c87b84849fdacbc57e715ff43`.
  A3 W4.3 textual `ui-ready-for-visual-implementation` en architecture.md.
- A1 aplica formalmente la preautorización existente tras los gates W4, según
  handoff de ejecución de esta conversación; sin nueva pregunta, aceptación final
  ni permiso para commit/instalación. W5.1 autorizado dentro de S1.
- Freshness de cierre `W7.2`: `2026-12-03`, `fresh`, PID limpio, todas las
  operaciones aplicadas; ID final `FR-072`.

## Readiness committee record
- Historial de definición: creado `DRAFT` por A2, refinado/consolidado a
  `TO REFINE` en W2; aclaración de A1 `visual_slice=true` integrada con review A3
  textual antes de emitir los votos. No cambio de behavior adicional.
- Votos atribuibles W3.1:
  `.productcoach/tmp/PRD-product-coach-role-id-alignment-01/readiness-votes.json`.
  PO (`A2`) approve; UX (`A3`) approve con visual slice textual explícito; Tech
  Lead (`A4`) approve. Comparten contexto de definición permitido; no son review
  A8 ni QA independiente.
- `vote_record`: `.productcoach/tmp/PRD-product-coach-role-id-alignment-01/vote-record.json`;
  votos originales intactos, consolidación de A1 en
  `.productcoach/exchanges/PRD-product-coach-role-id-alignment-01/readiness-consolidation.md`.
- `weighted_result`: `4/4`, iteration `1`, análisis no decisorio.
- `unanimity_result`: `pass`; A1 decide `READY`, sin dissent ni waiver.
- A2 registra W3.3 `TO REFINE -> READY` desde esa decisión, no como aceptación
  final ni aprobación de código.

## Implementation record
- S1 entregó el intercambio de identidad Frontend (`A6`) / QA (`A7`) en fuentes,
  checks, estándares distribuidos, tests, fixtures actuales, notas de transición
  y proyecciones regeneradas por `build_adapters.py` en `shipped_defaults/all`.
- Decisiones: contrato v2 con v1 preservado por procedencia; sin alias, migración
  silenciosa ni lectura cruzada; responsabilidades, gates, tiers y slugs intactos.
- Verificación: 50 focused PASS (8 nuevos), 21 contratos sintéticos PASS,
  build/fresh-check/diff-check PASS; global 471 tests/463 PASS y ocho fallos
  baseline preexistentes, cero nuevos. Aceptación W6 independiente con
  AC-RID-001..007 PASS en `decision-logs/PRD-product-coach-role-id-alignment-01/validation.md`.
- Propuestas/deuda futura: ninguna;八个 fallos baseline ajenos siguen documentados
  como preexistentes, sin waiver ni arreglo fuera de alcance.

## Closure record
- `2026-12-03`, Freshness and PID changes (`W7.2`): `fresh`, PID limpio en
  `d8d1f476859bf8a7b9b95230493be5d23856f048`, 22 operaciones sin fallos
  (MODIFY de secciones/ID y ADD `FR-NEW-1` con ID final `FR-072`).
- Todas las operaciones PID: `applied`; ID final de FR-NEW-1: `FR-072`.
- Aceptación explícita del stakeholder registrada por A1. Sin refresh de toolset,
  instalación,原生 test ni publicación de release.
- Implemented code y este cierre documental se entregan en commits locales
  autorizados; no se hizo push. Sin limpieza de artifacts aún.
