# PID - Product Coach Skillset v3

## Metadata
- Area: `product-coach` skillset completo (entrypoint + modulos internos)
- Version objetivo: `v3`
- Estado: `READY`
- Tipo: `PID` (canonico vigente del area)
- Fecha: `2026-04-22`
- Idioma: `es`
- Supersede: `docs/product/v2/PID.md`
- Manifest version: `3.0.0`

## Resumen ejecutivo
La version v3 del skillset `product-coach` conserva el modelo de producto v2
(`PID` canonico + `PRD` unico con estados + `Change Contract` lite), pero
formaliza el runtime actual publicado como `3.0.0`:

- entrada publica unica mediante `$product-coach`;
- normalizacion obligatoria del prompt bruto en `intake_packet`;
- uso del `intake_packet` como input oficial posterior;
- kernel superior mas ligero, con gobernanza detallada en `references/policies/`;
- runtime `interactive` solamente; `automatic` sigue fuera de scope;
- telemetria de tokens y presupuestos por item/fase.

Los PRDs historicos que llevaron a este estado siguen bajo `docs/product/v2/PRDs/`.
Este PID es la referencia vigente para nuevas evoluciones posteriores a `3.0.0`.

## Problema
El repositorio ya declara `product-coach` como version `3.0.0`, pero el canon
documental seguia nombrando `v2`. Esa desalineacion hace que un agente pueda
tomar decisiones con una version documental obsoleta aunque el runtime y el
manifiesto ya esten en v3.

Ademas, el sistema ya mide consumo de tokens, pero el formato documental sigue
basado principalmente en Markdown humano. La optimizacion estructural de lectura
y escritura documental queda abierta como cambio posterior, no como capacidad
actual de v3.

## Objetivo de producto
Mantener una referencia canonica v3 que:

- refleje el runtime estable `3.0.0`;
- preserve trazabilidad de decisiones, requisitos, evidencia y estados;
- evite operar sobre prompts crudos despues de normalizar;
- reduzca carga cognitiva y duplicacion mediante policies bajo demanda;
- deje preparada la evolucion hacia documentacion machine-first sin declararla
  como ya implementada.

## Alcance incluido
- Modelo documental vigente: `PID`, `PRD` unico con estados y `Change Contract`.
- Orquestacion logica con actores `A1..A7`.
- Normalizacion de entrada obligatoria mediante `normalizar-entrada`.
- `intake_packet.v1` como contrato oficial posterior a la normalizacion.
- Separacion entre kernel runtime, policies, playbook y presets.
- Via `full` con PRD y via `lite` con Change Contract.
- Telemetria de tokens por item/fase y presupuestos orientativos.
- Reglas de trazabilidad PID -> PRD/Contract -> decision -> QA/cierre.

## Alcance excluido
- Activar modo `automatic`.
- Cambiar historicos PRD `DONE` salvo erratas editoriales.
- Migrar automaticamente PRDs v2 a carpeta v3.
- Sustituir Markdown por un formato machine-first en v3 actual.
- Implementar parser, conversor o migrador de documentacion compacta.
- Instalar, publicar o hacer release desde este ajuste documental.

## Modelo de fases y estados
- PID: `DRAFT -> TO REFINE -> READY`.
- PRD full: `DRAFT -> TO REFINE -> READY -> QA -> DONE`.
- Change Contract lite: `DRAFT -> APPROVED -> IMPLEMENTED -> QA-VALIDATED -> CLOSED`.
- No existe estado documental persistente `IN_PROGRESS`; el progreso activo es
  estado runtime.

## Invariantes canonicos
- `PID` representa la especificacion vigente del area (`what`, no `how`).
- `PRD` representa un delta historico de cambio.
- `DONE` PRDs son inmutables salvo erratas editoriales.
- El prompt crudo no es input operativo despues de `normalizar-entrada`.
- Si `input_normalization_debug=true`, el prompt crudo solo puede aparecer en
  bloque auditado no operativo.
- Product Coach no debe rutear, seleccionar preset ni hacer discovery antes de
  producir `intake_packet`.
- La decision final de fase se consolida en un unico artefacto aunque haya
  analisis paralelo.
- Toda decision relevante debe tener evidencia, owner y confianza.
- `automatic` requiere un PRD futuro dedicado antes de cualquier activacion.

## Actores canonicos
- `A1` Product Coach: orquestador y consolidador.
- `A2` Product Owner: alcance, valor, criterios de exito.
- `A3` UX: experiencia, flujo, estados visibles.
- `A4` Tech Lead: factibilidad, contratos tecnicos, plan global.
- `A5` SWE: ejecucion no visual.
- `A6` QA: validacion, cobertura, cierre.
- `A7` Frontend: ejecucion visual/interactiva.

Overlays vigentes:

- `committee_member` sobre `A2`, `A3` o `A4`.
- `proposer_engineer` sobre `A5` o `A7`.
- `qa_security` sobre `A6`.

## Casos de uso
- `UC-001` Normalizar una peticion de usuario antes de discovery o routing.
- `UC-002` Clasificar un item y seleccionar `lite`, `full` o pregunta bloqueante.
- `UC-003` Crear o mantener PID como fuente canonica.
- `UC-004` Crear, refinar y cerrar PRDs con trazabilidad.
- `UC-005` Ejecutar via lite con Change Contract cuando el riesgo lo permite.
- `UC-006` Evaluar visual slices antes de solucion o implementacion.
- `UC-007` Evaluar dependencias con build-vs-buy antes de adoptar terceros.
- `UC-008` Medir coste de tokens por fase e item.
- `UC-009` Operar con subagentes reales o emulacion secuencial equivalente.
- `UC-010` Preparar evoluciones documentales machine-first mediante PRD futuro.

## Requisitos funcionales
- `RF-001` El entrypoint publico debe ser `$product-coach`.
- `RF-002` Product Coach debe ejecutar `normalizar-entrada` antes de discovery,
  routing, preguntas, preset selection o handoff.
- `RF-003` El `intake_packet` debe ser el input oficial posterior.
- `RF-004` El prompt crudo no debe pasarse a subskills ni agentes tras normalizar.
- `RF-005` El `intake_packet` debe separar campos explicitos, inferidos,
  desconocidos, contradicciones y asunciones no hechas.
- `RF-006` La transparencia visible del intake debe mostrarse solo si faltan
  datos, hay contradicciones, debug o normalizacion desactivada.
- `RF-007` El runtime debe operar en modo `interactive` solamente.
- `RF-008` Cualquier reactivacion de `automatic` requiere PRD futuro especifico.
- `RF-009` La seleccion `lite/full` debe usar riesgo `R`, triggers estructurales,
  completeness y coste esperado.
- `RF-010` La via `lite` debe usar Change Contract aprobado antes de implementar.
- `RF-011` La via `full` debe usar PRD completo y gate `READY` con comite.
- `RF-012` Todo PRD debe declarar baseline PID origen, baseline PID objetivo y
  coverage delta.
- `RF-013` La transicion `PRD:READY -> QA` solo ocurre tras implementacion
  completa y code-review-gate aprobado.
- `RF-014` La transicion `PRD:QA -> DONE` requiere validacion QA y decision
  explicita del usuario.
- `RF-015` Los actores canonicos deben mantenerse en `A1..A7`; necesidades
  situacionales deben modelarse como overlays antes que nuevos actores.
- `RF-016` Todo handoff debe usar contrato estructurado con ack del receptor.
- `RF-017` Los visual slices deben pasar por `analizar-ui-ux` antes de PRD,
  Change Contract o implementacion.
- `RF-018` Las decisiones de dependencia deben cerrar build-vs-buy con evidencia
  primaria suficiente antes de readiness o implementacion.
- `RF-019` Debe registrarse consumo de tokens por item y fase con fuente
  `native` o `estimated`.
- `RF-020` Deben existir presupuestos orientativos y trigger de sobrecoste.
- `RF-021` La documentacion vigente debe minimizar duplicacion cargando detalle
  normativo desde `references/policies/` bajo demanda.
- `RF-022` Nuevas capacidades de documentacion compacta deben preservar
  trazabilidad PID -> PRD/Contract -> decision -> QA/cierre.

## Requisitos no funcionales
- `RN-001` Coherencia: las decisiones deben ser consistentes entre producto,
  UX, tecnica y QA.
- `RN-002` Auditabilidad: cada decision relevante debe tener evidencia.
- `RN-003` Determinismo: mismo contexto y evidencia deben producir decisiones
  estables.
- `RN-004` Eficiencia contextual: cargar solo reglas necesarias para la fase.
- `RN-005` Eficiencia documental: reducir tokens sin perder contrato de alcance,
  trazabilidad ni verificabilidad.
- `RN-006` Portabilidad: la semantica debe funcionar en hosts distintos.
- `RN-007` Degradacion elegante: sin subagentes reales, emular roles de forma
  secuencial sin cambiar gates.
- `RN-008` Fidelidad de entrada: no convertir huecos del usuario en requisitos.
- `RN-009` Observabilidad de coste: todo cierre debe poder explicar coste de
  tokens acumulado.

## Decisiones de diseno
- `DD-001` Se mantiene el modelo documental unico `PID` + `PRD` + Change Contract.
- `DD-002` Se adopta `intake_packet.v1` como contrato route-neutral de entrada.
- `DD-003` Se separan kernel, policies, playbook y presets para reducir drift.
- `DD-004` El prompt crudo queda limitado a bootstrap y auditoria debug.
- `DD-005` El runtime actual es `interactive` solamente.
- `DD-006` La via `lite` reduce documentacion, no validacion.
- `DD-007` Los actores canonicos no se amplian sin PRD dedicado.
- `DD-008` La telemetria de tokens usa `usage` nativo cuando exista y estimacion
  marcada cuando no exista.
- `DD-009` La optimizacion machine-first de documentacion se modela como PRD
  posterior, no como comportamiento implicito de v3.

## PRDs historicos y activos
- Historicos v2: `docs/product/v2/PRDs/`.
- Activo v3:
  - `docs/product/v3/PRDs/PRD-product-coach-agent-doc-ir-token-savings-01.md`
    (`DRAFT`).

## Riesgos
- `R-001` Agentes siguen leyendo `docs/product/v2/PID.md` como canon vigente.
  - Mitigacion: nota de supersesion en PID v2 y referencia canonica en manifest.
- `R-002` Reducir tokens mediante abreviaturas opacas puede aumentar errores.
  - Mitigacion: exigir schema versionado, diccionario y traduccion auditable.
- `R-003` El formato machine-first puede ahorrar escritura pero encarecer
  validacion si no hay indices e hidratacion por demanda.
  - Mitigacion: medir lectura/escritura por fase antes de declarar exito.

## Criterios de exito del PID v3
- El manifiesto, runtime y canon documental apuntan a v3.
- Los documentos historicos v2 quedan preservados como historia.
- Las reglas activas no describen el runtime vigente como v2.
- Existe PRD DRAFT para explorar documentacion machine-first orientada a ahorro
  de tokens.

## Tabla de Coste de Tokens
- `status`: `pending-finalize`
- `work_id`: `PID-product-coach-v3`
- Esta seccion debe actualizarse mediante `token_meter.py finalize` cuando haya
  medicion local disponible. No se registra `0` como consumo porque el runtime
  de esta sesion no expuso usage nativo.
