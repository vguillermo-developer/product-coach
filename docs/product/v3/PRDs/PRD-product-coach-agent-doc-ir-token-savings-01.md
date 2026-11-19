# PRD - Product Coach Agent DocIR Token Savings (01)

## Metadata
- id: `PRD-product-coach-agent-doc-ir-token-savings-01`
- slug: `product-coach-agent-doc-ir-token-savings`
- sequence: `01`
- estado: `DRAFT`
- owner: `product-coach`
- fecha: `2026-04-22`
- pid_baseline_from: `docs/product/v3/PID.md@2026-04-22-current-v3`
- pid_baseline_to: `docs/product/v3/PID.md@pending-agent-doc-ir-token-savings`
- coverage_delta: `parcial` (documentacion machine-first, ahorro de tokens de lectura/escritura y traduccion a lenguaje comun)

## Resumen
Definir una representacion documental intermedia para agentes (`Agent DocIR`)
que reduzca el coste de tokens al leer y escribir documentacion de producto sin
perder trazabilidad, estado, rationale ni capacidad de traducirse a lenguaje
comun cuando una persona necesite revisarla.

El objetivo no es hacer Markdown mas corto. El objetivo es separar la
representacion canonica machine-first de las vistas humanas generables bajo
demanda.

## Objetivo de cambio
- Reducir tokens consumidos por agentes al consultar documentacion.
- Reducir tokens consumidos por agentes al crear o actualizar documentacion.
- Mantener o mejorar trazabilidad de requisitos, decisiones, evidencia y QA.
- Permitir traduccion a lenguaje natural comun sin que esa vista sea canonica.
- Evitar que la compresion o abreviacion opaque degrade la calidad de decisiones.

## Gap actual
- v3 mide consumo de tokens, pero la documentacion canonica sigue siendo Markdown
  humano.
- Leer PID/PRD completos para tareas parciales consume contexto innecesario.
- Escribir prosa repetitiva para cada cambio encarece definicion y cierre.
- Las tablas de trazabilidad existen, pero no estan optimizadas como indice
  consultable por agentes.
- No existe formato intermedio canonico versionado para documentos machine-first.

## Alcance incluido
- Definir `agent-doc-ir.v1` como formato documental machine-first.
- Cubrir lectura y escritura, no solo almacenamiento.
- Modelar documentos como entidades, facts, deltas, decisiones, evidencia y
  relaciones trazables.
- Exigir diccionario/schema versionado para que las abreviaturas sean estables.
- Definir vistas traducibles a lenguaje comun bajo demanda.
- Definir estrategia de indexacion e hidratacion parcial por tarea/fase.
- Definir metricas de ahorro de tokens antes/despues.
- Mantener compatibilidad conceptual con `PID`, `PRD` y `Change Contract`.

## Alcance excluido
- Implementar parser, conversor o migrador en este PRD DRAFT.
- Migrar historicos v2/v3 automaticamente.
- Eliminar Markdown como vista generable.
- Depender de que humanos lean el formato canonico directamente.
- Adoptar una libreria de terceros sin build-vs-buy posterior.
- Cambiar estados de PRD o reglas de cierre.

## Hipotesis de producto
- `H-001` Un formato estructurado con IDs, enums y relaciones explicitas ahorrara
  mas tokens que prosa Markdown repetida.
- `H-002` Un formato demasiado criptico puede aumentar errores aunque ahorre
  tokens superficiales.
- `H-003` Los agentes necesitan menos gramatica humana, pero siguen necesitando
  semantica explicita, versionada y verificable.
- `H-004` La mayor ganancia vendra de cargar indices y fragmentos relevantes,
  no de comprimir cada palabra.

## Principios de formato
- Machine-first sobre human-first.
- Traducible a lenguaje comun, no necesariamente legible directamente.
- Versionado obligatorio (`agent-doc-ir.v1`, `agent-doc-ir.v2`, ...).
- IDs estables para requisitos, decisiones, evidencias, riesgos y estados.
- Relacion explicita antes que inferencia textual.
- Deltas antes que reescrituras completas.
- Indices antes que documentos completos.
- Validacion estructural antes que confianza en convenciones narrativas.

## Modelo conceptual propuesto
Bloques canonicos:

- `doc`: identidad, tipo, version, estado, baseline.
- `ent`: entidad de producto, actor, modulo, flujo o artefacto.
- `req`: requisito funcional/no funcional con estado y cobertura.
- `dec`: decision con rationale, evidencia, owner y supersedes.
- `ev`: evidencia, fuente, confianza y fecha.
- `rel`: relacion tipada entre nodos.
- `delta`: cambio desde baseline anterior.
- `qa`: validacion, finding, cobertura y cierre.
- `view`: proyeccion generable a Markdown/lenguaje comun.

Ejemplo orientativo no normativo:

```yaml
v: agent-doc-ir.v1
doc: {id: PID-product-coach-v3, kind: PID, state: READY}
req:
  - {id: RF-002, s: active, t: "normalize-before-routing"}
dec:
  - {id: DD-009, s: active, t: "machine-doc-ir-as-future-prd"}
rel:
  - {from: DD-009, type: supports, to: RF-022}
view:
  human: translatable
```

## Requisitos del PRD
- `ADIR-001` El formato debe optimizar tokens de lectura y de escritura.
- `ADIR-002` El formato debe preservar trazabilidad PID -> PRD/Contract ->
  decision -> QA/cierre.
- `ADIR-003` El formato debe tener schema versionado y validable.
- `ADIR-004` Las abreviaturas o codigos deben estar definidos por diccionario,
  no depender de memoria implicita del agente.
- `ADIR-005` Todo requisito debe tener ID estable, estado, tipo, fuente y
  relaciones relevantes.
- `ADIR-006` Toda decision debe registrar rationale, evidencia, owner,
  confianza y supersedes cuando aplique.
- `ADIR-007` El sistema debe poder generar una vista en lenguaje comun desde el
  formato canonico.
- `ADIR-008` El agente debe poder cargar primero un indice compacto y luego
  hidratar solo fragmentos necesarios.
- `ADIR-009` El formato debe soportar deltas sin reescribir documentos completos.
- `ADIR-010` Debe existir equivalencia semantica comprobable entre vista humana y
  formato canonico.
- `ADIR-011` Debe existir estrategia de migracion incremental desde Markdown.
- `ADIR-012` El cambio debe medir baseline y resultado: tokens de lectura,
  tokens de escritura, errores de trazabilidad y rework.
- `ADIR-013` Si se propone libreria, parser externo o storage especializado,
  debe abrirse build-vs-buy antes de READY.
- `ADIR-014` El formato debe fallar de forma segura: si no puede validarse, no
  sustituye al documento canonico anterior.

## Criterios de aceptacion
- `AC-ADIR-001` Existe especificacion `agent-doc-ir.v1` con schema, campos
  obligatorios y diccionario.
- `AC-ADIR-002` Existe ejemplo completo de PID o PRD representado en DocIR.
- `AC-ADIR-003` Existe traduccion generada o especificada a lenguaje comun.
- `AC-ADIR-004` Existe comparativa de tokens lectura/escritura frente al Markdown
  equivalente.
- `AC-ADIR-005` La trazabilidad entre requisitos, decisiones, evidencia y QA se
  conserva sin depender de prosa.
- `AC-ADIR-006` La estrategia de hidratacion parcial evita leer documentos
  completos cuando la tarea solo necesita un subconjunto.
- `AC-ADIR-007` El PRD declara limites claros para no convertir compresion en
  perdida semantica.
- `AC-ADIR-008` Cualquier dependencia nueva tiene build-vs-buy cerrado antes de
  READY.

## Readiness preliminar
- `PO`: `draft` | rationale: `el objetivo de reducir coste de tokens esta claro, pero falta elegir forma canonica y baseline de medicion`
- `UX`: `draft` | rationale: `la legibilidad humana no es requisito canonico, pero la traduccion a lenguaje comun debe ser fiable`
- `Tech Lead`: `draft` | rationale: `se necesita decidir schema, validacion, migracion e hidratacion antes de READY`
- readiness_decision: `DRAFT`

## Riesgos
- `R-ADIR-001` Ahorrar tokens con codigos opacos puede empeorar precision.
  - Mitigacion: schema + diccionario + tests de traduccion.
- `R-ADIR-002` Mantener dos vistas puede crear drift.
  - Mitigacion: una sola fuente canonica y vistas generadas.
- `R-ADIR-003` La migracion puede costar mas tokens que el ahorro inicial.
  - Mitigacion: migracion incremental y baseline antes/despues.
- `R-ADIR-004` El formato puede ser eficiente para un modelo y peor para otro.
  - Mitigacion: medir por modelo/runtime cuando sea posible.

## Referencias y trazabilidad
- PID vigente: `docs/product/v3/PID.md`
- Requisitos PID relacionados: `RF-019`, `RF-020`, `RF-021`, `RF-022`, `RN-004`, `RN-005`, `DD-009`
- Historico relevante: `docs/product/v2/PRDs/PRD-product-coach-input-normalization-governance-01.md`

## Preguntas abiertas para refinamiento
- `Q-ADIR-001` Elegir representacion base: YAML compacto, JSONL, TOML, facts tipo Datalog, o combinacion.
- `Q-ADIR-002` Definir si Markdown queda como vista generada obligatoria o solo bajo demanda.
- `Q-ADIR-003` Definir baseline de medicion: que documentos y fases se comparan.
- `Q-ADIR-004` Definir primer piloto: PID, PRD, Change Contract o decision log.

## Tabla de Coste de Tokens
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-agent-doc-ir-token-savings-01`
- Esta seccion se completara cuando el PRD avance de `DRAFT` a estados de
  cierre o cuando exista medicion local disponible. No se registra `0` como
  consumo porque el runtime de esta sesion no expuso usage nativo.
