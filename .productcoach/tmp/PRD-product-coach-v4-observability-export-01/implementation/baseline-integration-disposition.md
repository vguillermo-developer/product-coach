# A4 — disposición técnica de dos diagnósticos de S1

**Resultado:** desajuste literal de ignore preexistente + integración de inventario
pendiente en S2. Ninguno se declara corregido, aceptado por riesgo ni PASS.
No se emite review de S1 ni autorización de inicio de S2.
Responsable de esta clasificación: A4; confianza alta (>0.8), basada en
identidad HEAD/índice, condiciones literales y ownership explícito de S2.
No hay incertidumbre de producto que requiera aclaración al stakeholder.

Work: `PRD-product-coach-v4-observability-export-01`.
Proyecto: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
Raíz operativa única:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
Rol, loads, W5, decompose-stories y contratos de delivery se leyeron allí.
Live SKILL/record-telemetry y herramientas de build son producto/evidencia,
no instrucciones operativas nuevas. No se resolvió ACTIVE ni se alteró el pin.

## Evidencia y límites de esta disposición

- Productor S1: `ses_d9b010c37ffe2sGI2OQ0ihKIyN`.
- Review vigente, exclusivamente de A8:
  `ses_d9b00838cffeafL90q7Q2OhKP1`. Ya recibió la entrega según A1.
  No se consultó/polló/lanzó/resumió ese contexto ni se duplicó su auditoría.
- Entrega: `S1-completion.md`, `S1-checks.json`, `S1-contract-map.md`
  en este directorio. Checks registrados por A5: 41 focused PASS; legacy
  39/40 con un fallo literal; layout con el mismo diagnóstico; build --check
  exit1 por recurso no declarado. Son evidencia del productor, no nuevas
  ejecuciones ni aprobación A4/A8.
- Esta actuación solo hizo lecturas/comparaciones de fuentes, Git y hashes.
  No repitió suites ni ejecutó helpers live de producto.
  Solo escribe esta disposición y la propuesta JSON contigua; no actualiza
  historias, progreso, review-memory, configuración ni telemetría.

### Identidad comprobada

HEAD observado: `2ee3e11a6174e57f81240abddd4dc2fbd685822e`.
Comparación byte a byte contra `git show HEAD:<path>` y `git show :<path>`:

| Archivo | HEAD = índice = working tree |
|---|---|
| `.gitignore` | sí |
| `tests/telemetry/test_telemetry.py` | sí |
| `tools/check_layout.py` | sí |
| `tools/adapter_build.py` | sí |
| `tools/build_adapters.py` | sí |

`git diff HEAD --` sobre esos cinco archivos no produjo cambios.
`.gitignore` tiene exactamente estas tres líneas:

```gitignore
.idea/
.productcoach/
__pycache__/
```

SHA256 actual de `.gitignore`:
`9fba04d15e3db898b4f56ac6e05e8d5f1f8fa770b1c5049ff8844093947be17a`.
`git check-ignore --no-index -v -- .productcoach/telemetry/PRD-product-coach-v4-observability-export-01/events.jsonl`
devolvió exit0 y `.gitignore:2:.productcoach/`. Hay cobertura efectiva por
ignore amplio; esto no prueba otros aspectos de privacidad del producto.

Los cambios sucios previos de estándares/PRD y la entrega S1 quedan intactos:
SKILL.md, skills/record-telemetry/SKILL.md, tools/telemetry.py, schema/helpers
nuevos y tests/observability. No se restaura HEAD ni se atribuye trabajo ajeno
al productor. Ninguna comparación autoriza sobrescribirlos.

## 1. Ignore literal: baseline, no regresión de S1

**Evidencia:** `tests/telemetry/test_telemetry.py:543-544` exige pertenencia
literal de `.productcoach/telemetry/` a `splitlines()`;
`tools/check_layout.py:194,900-903` usa la misma condición. Tanto los
consumidores como `.gitignore` ya están así en HEAD/índice, sin cambios S1.
Por ello este fallo concreto es un desajuste preexistente de contrato de
comprobación/configuración, no una regresión funcional introducida por S1.
No se afirma haber ejecutado la suite completa en HEAD ni que HEAD fuera verde.
La salida layout «does not ignore» no describe la semántica real de Git.

**Disposición abierta y finita:** conservar ambas comprobaciones y añadir
solo `.productcoach/telemetry/` como línea final de `.gitignore`, sin quitar
`.productcoach/`. Es redundante semánticamente y satisface el contrato actual;
no es una nueva función, requisito, permiso ni overhead de rendimiento.
Una aserción semántica podría ser alternativa, pero aquí NO se propone cambiar
test/checker: ampliaría innecesariamente la superficie y sus boundaries.

**Ownership:** A6, dueño único de S2; A4 coordina y A2 confirma el delta técnico.
`.gitignore` no pertenece a S1 **ni al S2 actual**. No basta llamarlo
«integración» para editarlo: requiere añadir ese único boundary a S2.
`minimal-plan-delta-proposal.json` contiene el cambio exacto, base, hash
propuesto y remediación. Está propuesto, NO aplicado ni aprobado por A2.

Base S2 content_ref:
`sha256:32d5e36e7ab3a3c02f93fd8894c794cc41ae9bc583c7d541e23355a685f1f74e`.
Propuesto, añadiendo exclusivamente `/boundaries/- = ".gitignore"`:
`sha256:bbdfeb4d2a82f14f30363a5f892600ea258a77a4ac9f46355a7f462187f24249`.
Calculado con `story_content_ref` del helper congelado. El agreement antiguo
NO aprueba ese contenido nuevo. A2 debe confirmar este hash/propuesta; A4
persistirá después solo S2 y las referencias/acuerdos afectados del plan y
validará joint planning estricto con el snapshot fijo. Conservar aprobación
original e historial del delta, sin inventar un nuevo go-ahead.
SHA256 del archivo `minimal-plan-delta-proposal.json`:
`1f1288f6ff21a068787eb34af926f704dd7734689a43d8b69c0b5bd2a053dfb0`.
La propuesta se comprobó como JSON válido y su transformación de S2/hash
coincide; eso no sustituye la confirmación A2 ni la validación del futuro plan.

Es replan técnico acotado de una obligación existente, no extensión de producto:
no exige pregunta nueva al stakeholder, PRD/PID amendment, readiness completa,
investigación, historia adicional ni reiniciar contadores de review.
Si A2 no confirma, no se hace el edit y el diagnóstico sigue abierto hasta
resolver el ownership; no se convierte en «known fail accepted».

## 2. Inventario: fallo nuevo de integración ya asignada a S2

**Evidencia:** A5 registró `python3 -B tools/build_adapters.py --check`,
exit1: `core/schemas/pc_observation.v1.yaml: undeclared canonical resource;
unexpected private source preserved (not packaged)`.
El comando real es `build_adapters.py --check`, con diagnóstico originado
en `adapter_build.py`; no se confunden ambos nombres.
El schema no existe en HEAD. La allowlist del builder sí coincide con HEAD:
`tools/adapter_build.py:46-72` omite ese schema; `:638-649` rechaza cualquier
recurso canónico desconocido. `RUNTIME_TOOLS` (`:35-38`, consumido `:673-674`)
todavía omite observation_contract.py, observation_state.py y observability.py.

No es el mismo defecto baseline del ignore: hay una nueva incompatibilidad
observable del árbol intermedio con el build, causada por añadir recursos que
todavía no se integraron en el paquete. Es una integración pendiente esperable
por la secuencia S1→S2, NO un resultado verde, ni prueba de regresión del
recorder legacy, ni permiso para omitir el check al cerrar el trabajo.
No se afirma que el build completo de HEAD pasara: no se ejecutó aquí.

**Ownership y solución:** A6/S2 ya posee tools/adapter_build.py,
tools/build_adapters.py, tools/adapter_install.py, MANIFEST.md y los contratos
de package/setup/inventory. S2 included_behavior, technical_contracts,
implementation_steps y `S2-C2/CHK-S2-PACKAGE-AUTH` cubren esa integración.
No necesita nueva historia, criterio ni boundary adicional por este diagnóstico.

Después de aprobación S1 y congelación de su interfaz:

1. Declarar explícitamente el schema aprobado en CANONICAL_RESOURCES y los
   tres helpers aprobados en RUNTIME_TOOLS; completar el wiring de
   setup/inventario/documentación ya asignado a S2. No usar discovery glob
   permisivo ni omitir recursos para hacer pasar el build.
2. Cubrir en `tests/observability/test_setup_inventory.py` (boundary S2)
   presencia/hash de los recursos y dependencias de runtime aprobados,
   importabilidad del payload en scratch, rechazo de recursos desconocidos y
   exclusión de AGENTS/bootstrap/local-toolset/artefactos de consumidor.
3. Regenerar las proyecciones/inventarios derivados mediante el flujo de build
   aprobado en scratch de proyecto; no editar dist/manifests generados a mano,
   copiar secretos ni instalar en home/global. Mantener el rechazo fail-closed.
   Aplicar las reglas de outputs generados e integración serial ya del plan;
   cualquier fuente adicional fuera de boundaries vuelve a A4 antes de editar.
4. Registrar resultados reales de setup/inventory y
   `python3 -B tools/build_adapters.py --check`; éxito requiere también
   inventarios derivados coherentes, no solo eliminar el primer error.

## Acciones requeridas, dependencias y cierre

| Acción finita | Responsable | Depende de / criterio de cierre |
|---|---|---|
| Decidir el gate S1 | A8 persistente ya asignado | Review actual, sin intervención A4; si rechaza, corrección A5 y mismo reviewer/loop |
| Confirmar el delta técnico `.gitignore` por hash exacto | A2 vía coordinación A1 | Propuesta contigua; no confirma A4 en nombre de A2 ni pregunta al stakeholder por defecto |
| Persistir solo el replan/acuerdo afectado y congelar interfaz S1 aprobada | A4 | Confirmación genuina A2 para el delta; aprobación A8 para interfaz; strict helper congelado |
| Implementar la línea y el inventario dentro de S2 | A6 asignado por A1 | **No iniciar S2 antes de aprobación A8 S1 + freeze**; edit ignore además requiere delta persistido |
| Revalidar ignore/legacy/layout e inventario | A6/S2 | Resultados observados referenciados; fallos siguen abiertos hasta cierre probado |
| Revisar cambios S2 y finalmente integración | A8 persistente | Diff/evidencia efectiva; ninguna aprobación se deriva de esta disposición |

Verificación finita para el ignore: test_gitignore focal, check_layout.py,
suite legacy telemetry completa y check-ignore del path indicado.
Para inventario: test_setup_inventory y build --check tras generación.
No repetir las 41 pruebas S1 solo por esta clasificación; si S2 cambia un
shared helper, ejecutar las regresiones S1/consumidores realmente afectadas.
Los comandos live son **futuros tests de producto**, no helpers operativos.

Hasta completar S2, estos diagnósticos globales permanecen **fallidos/pendientes
de integración**, con dueño y salida definidos; los 41 PASS focales no los
compensan. La disposición no exime ningún criterio S1 ni condiciona el
veredicto de A8: solo distingue origen y ruta técnica. No hay waiver.
El plan ya exige antes de QA, sobre el fingerprint integrado aplicable:

```text
python3 -B tools/check_layout.py
python3 -B tools/build_adapters.py --check
python3 -B -m unittest discover -s tests -t .
```

S2 debe cerrar estos dos diagnósticos con evidencia propia; después, la campaña
global aplicable sigue pendiente hasta integración final. No declarar verde
global, READY→QA, captura nativa, durabilidad PostgreSQL o aceptación UI por
estos checks. No se incorporan otros gaps ni se reabre el asunto Docker.
No se ejecutaron código de producto, Docker, native/provider, navegador,
instalaciones, agentes ni mutaciones Git en esta actuación.
