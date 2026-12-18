# Propuesta anotada de dashboard — Observabilidad de Product Coach

## Identidad y alcance de la evidencia

- work_id: `PRD-product-coach-v4-observability-export-01`
- owner: UX (`A3`); fecha: `2026-12-09`
- workflow: Definition & Refinement (`W2`), diagnóstico/propuesta y auditoría UX.
- execution_mode: `subagent`; independence: `not_required`.
- phase_lock: `definition`; artefacto operativo de propuesta, no especificación canónica.
- visual_evidence_status: `provided`.
- evidence_kind: `annotated_static_markdown_wireframe`.
- evidence_scope: estructura, jerarquía, recorridos, semántica y estados propuestos.
- evidence_limits: no dashboard ejecutado, captura de pantalla, inspección de Grafana,
  prueba de accesibilidad ni validación de integración. Los ejemplos son ficticios
  y están identificados como tales; no son telemetría de esta sesión.
- post_implementation_review_required: `true`.

Propuesta para que Product Owner (`A2`) consolide el PRD. No decide backend,
topología, esquema ni plugins. No autoriza instalaciones, Docker ni navegador/E2E.

## 1. Objetivo y decisiones de presentación

El stakeholder abre el dashboard suministrado y puede pasar de una visión global
a la evidencia de un paso, entender sus límites y comparar datos históricos
manualmente. No obtiene una puntuación de eficiencia, recomendaciones ni causas.

**Opción recomendada:** dashboard de resumen con filas/secciones nativas de
Grafana, enlaces de dashboard/datos al detalle y una tabla de traza equivalente
al diagrama. Las seis perspectivas están preconfiguradas; ninguna exige editar
queries, crear paneles ni entrar en Explore.

- Inicio: `Resumen global`, todos los proyectos asociados, sin filtro implícito
  al proyecto de la invocación.
- Rango inicial propuesto: **últimos 30 días**, hasta ahora; selector nativo
  relativo/absoluto con zona horaria visible. Es presentación, **no retención**,
  no importa datos, no los purga y no constituye una nueva decisión obligatoria
  del stakeholder.
- Enlace suministrado `Ver todo el historial disponible`: cubre el registro más
  antiguo conocido hasta ahora, o permite rango absoluto si el inicio no se conoce;
  no exige reimportar registros ingeridos. Mostrar el rango efectivo.
- Refresco automático desactivado por defecto; `Actualizar` nativo vuelve a
  consultar lo ya ingerido. No dispara sincronización de colas, invocaciones,
  mediciones, heartbeat ni servicio de transporte.
- Las series usan tiempo de ocurrencia observado; llegada/ingestión se muestra
  por separado. Tardíos pueden modificar intervalos anteriores. Si falta tiempo
  de ocurrencia, la base temporal alternativa queda etiquetada, no se mezcla
  silenciosamente con la serie por ocurrencia.
- Navegar conserva filtros y rango; volver al resumen no los borra.
  `Restablecer vista` vuelve a todos los proyectos y al rango inicial.
- Si un enlace agrega proyecto/work/paso, muestra el nuevo alcance y permite
  retirarlo sin perder el resto del recorrido.

Alternativas descartadas: un único muro de todos los paneles dificulta jerarquía
y lectura; dashboards separados por proyecto contradicen la apertura global y
fragmentan la comparación. Los enlaces pueden llevar a otras vistas provisionadas
si Grafana no permite el mismo recorrido mediante filas, sin cambiar el contrato UX.

## 2. Wireframe principal (propuesta, no pantalla real)

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ [A] Product Coach · Observabilidad                                         │
│ Resumen global · metadatos únicamente · evaluación manual                  │
│ Rango: Últimos 30 días [selector] · Zona: <zona> · [Actualizar]              │
│ [Ver todo el historial disponible] [Restablecer vista]                      │
├────────────────────────────────────────────────────────────────────────────┤
│ [B] Proyecto: Todos    Trabajo: Todos    Workflow: Todos    Paso: Todos     │
│     Actor: Todos       Harness: Todos   Modelo/perfil: Todos                │
│     Versión PC: Todas  Commit PC: Todos                                    │
│ Alcance efectivo: <rango + filtros seleccionados>                           │
├────────────────────────────────────────────────────────────────────────────┤
│ [C] Consulta: <fecha> · Último evento observado: <fecha / sin datos>         │
│ Última ingestión conocida: <fecha / desconocida>                            │
│ Cobertura: <resumen n/N> [Ver cobertura y estado]                            │
│ Pendientes conocidos: <n / desconocido> · observado en <fecha>               │
│ Almacenamiento: <tamaño / no disponible> · último estado <fecha>             │
│ Sin SLA de actualización; registros locales pueden llegar más tarde.       │
├────────────────────────────────────────────────────────────────────────────┤
│ [D] [Resumen] [Proceso/resultados] [Tokens] [Contextos/handoffs]              │
│     [Tiempo/llamadas] [Historia/versiones] [Cobertura/estado]                 │
│     (enlaces o filas nativas; no controles de una aplicación nueva)         │
├───────────────────────────────────┬────────────────────────────────────────┤
│ [E] Actividad y resultados        │ [F] Consumo observado                   │
│ Ejecuciones paso <n>              │ Tokens nativos conocidos <n tokens>    │
│ Handoffs observados <n>            │ Cobertura <n/N peticiones observadas>  │
│ Aceptación primer intento <n/N %>  │ Estimados: aparte, método visible      │
│ Escapes <n> · Correcciones <n>     │ Sin atribución a paso: <n tokens>      │
│ [Ver proceso y resultados]        │ [Ver tokens y fuentes]                 │
├───────────────────────────────────┼────────────────────────────────────────┤
│ [G] Tendencia de resultados       │ [H] Tendencia de consumo               │
│ día → ejecuciones / rechazos      │ día → tokens nativos por versión PC    │
│ paneles con unidades separadas    │ huecos visibles, cobertura adjunta     │
│ no puntuación ni semáforo óptimo  │ estimados en serie separada            │
├───────────────────────────────────┴────────────────────────────────────────┤
│ [I] Proyectos y trabajos · tabla ordenable, enlaces explícitos de detalle   │
│ Proyecto [id corto] | Work | Versión/commit PC | Pasos | Tokens | Cobertura  │
│ <nombre + id>        | <id> | <ejecutada>       | <n>   | <...>  | <n/N>     │
│ Mismos nombres/works en proyectos distintos: filas distintas.             │
│ [Abrir trabajo y traza] · paginación/orden nativos                           │
└────────────────────────────────────────────────────────────────────────────┘
```

### Anotaciones de jerarquía y filtros

- **A:** título y alcance antes de métricas. Nunca rotular una suma de tamaños
  como «coste real». Consumo medido = tokens nativos reportados; no facturación.
- **B:** variables Grafana etiquetadas, con búsqueda/selección y opción explícita
  `Desconocido / sin atribución` donde corresponda. Workflow y paso son filtros
  distintos; modelo y perfil conservan dimensiones distintas aunque se agrupen
  visualmente. Versión y commit corresponden al PC ejecutado, no al HEAD del proyecto.
- **B:** `Trabajo` se resuelve dentro de `project_id`; con varios proyectos se
  muestran pares proyecto/work. Etiquetas de actor incluyen nombre/código y
  contrato de identidad si es histórico. No fusionar QA (`A6`) legacy con
  Frontend (`A6`) actual.
- **C:** estado operativo independiente del rango de análisis; rotularlo
  `Último estado conocido (fuera del filtro temporal)` cuando proceda.
  No afirmar cero pendientes en proyectos sin un estado reciente observable.
- **D:** enlaces con destino descriptivo, no una colección de iconos sin texto.
  La ubicación exacta depende de capacidades nativas verificadas por Tech Lead (`A4`).
- **E/F:** los denominadores y cobertura están al lado del valor, no ocultos
  solamente en hover. Un subtotal incompleto dice `conocido · parcial`.
- **G/H:** leyendas explícitas, unidad por eje, intervalo de agrupación visible;
  no sumar porcentajes ni promediar tasas sin sus denominadores.
- **I:** tabla accesible equivalente a gráficos; IDs completos y procedencia en
  detalle, nunca contenido ni rutas privadas extraídas de conversaciones.

## 3. Paneles de cada perspectiva

Todas incluyen título, unidad, población, fuente, cobertura, enlace a registros
de metadatos y definición de cálculo. La tabla es obligatoria aunque un tipo de
gráfico nativo concreto no esté disponible. No se propone plugin nuevo.

| Vista/panel | Presentación propuesta | Unidad, población y denominador visible |
|---|---|---|
| Proceso: ejecuciones e iteraciones | Barras de distribución por `iteration`, tabla por paso/actor; media, p50 y máximo | Nº ejecuciones de paso; estadísticos del campo iteración por ejecución, no duración ni media de medias |
| Proceso: aceptación primer intento | Tabla/tendencia por emisor | Handoffs aceptados con `attempt=1` / handoffs enviados con `attempt=1`; `n/N`, %; no confundir con aceptación de entrega |
| Proceso: rechazo y repetición | Barras de categorías; tabla por gate receptor y emisor | Rechazados recibidos / recibidos para tasa del gate; repetidos con `repeated_failure=true` / handoffs de intento >1 para repetición |
| Proceso: escapes | Conteo y tabla origen → detección, con referencia al evento/reclasificación | Eventos escape / ejecuciones del paso origen para tasa; puede superar 1, no llamarla probabilidad ni limitarla a 100% |
| Resultados: aceptación de entrega | Tabla por `acceptance_basis`, tendencia y nº cerrados | Cerrados sin corrección conocida ni rechazo W7 / cerrados; separar explicit/delegated/unknown, hasta la fecha de observación |
| Resultados: correcciones y defectos posteriores | Barras/tablas con clases separadas | Correcciones por correcting work único; avoidable/new_information/unknown; defectos = escapes a trabajo cerrado + correcciones avoidable, conservar componentes sin afirmar defectos únicos |
| Resultados: rework y tokens por cambio aceptado | Tabla por work y base de aceptación, desglose de fuentes | Tokens conocidos de reintentos elegibles + correcciones, sin duplicar; tokens por cambio cerrado incluyen su trabajo corrector; nº cerrados, cobertura y límites explícitos |
| Salud de proceso existente | Tabla expandible W8, modos, ejecución/modelo | Decisiones de ruta/recomendaciones ya registradas y overrides (no nuevas recomendaciones); freshness fresh/rebased/conflict; cambios/bloqueos/mismatches de modo; execution_mode; independencia; modelo solicitado/real |
| Tokens | Serie temporal y tabla por proyecto/versión; desglose por work/paso/actor/harness/modelo/perfil | Tokens nativos conocidos; input/output/cache read/cache write/reasoning según semántica fuente; n/N de peticiones observadas con uso y nivel de atribución |
| Contexto recibido | Distribución/tabla por recepción y paso; p50/máximo solo entre mediciones comparables | B o KiB; tokens de tamaño en panel aparte cuando disponibles; n/N recepciones observadas con tamaño; frontera de medición visible |
| Handoffs | Tabla emisor/receptor y nº handoffs, tamaños por transferencia; traza §4 | Nº eventos únicos; B/KiB o tokens de tamaño separados; n/N handoffs observados con payload medible; no asumir que es todo el contexto |
| Ciclo de vida | Línea temporal de eventos y tabla por contexto nativo | Creación/reanudación/reutilización/recreación/compactación solo observadas; nº eventos y fuentes; desconocidos separados de los observados |
| Tiempo | Timeline de pasos/peticiones y distribución de duraciones completadas; tabla de límites | ms o s/min con valor exacto accesible; n/N pares de inicio/fin válidos; espera humana solo medida, activo no deducido sin evidencia |
| Llamadas | Barras/tendencia y tabla de llamadas por tipo | Nº peticiones modelo y llamadas herramienta únicas observadas; reintentos/auxiliares identificados por fuente; no convertir handoffs o spans en llamadas |
| Historia/versiones | Small multiples/series por versión y tabla comparativa | Misma métrica/unidad/población por intervalo, versión+commit de runtime y muestras/cobertura; no flecha de «mejora» causal |
| Cobertura/estado | Matriz por harness/API/provider/versión y tipo de medición, tabla de backlog/storage | Nº observaciones con valor / elegibles observadas; universo no observado desconocido; fuente, razón, atribución, último estado y tamaño B/KiB/GiB |

### Contrato numérico transversal propuesto

1. **Universos observables:** `n/N` significa cobertura de registros/recepciones/
   peticiones elegibles **observados**, no de toda actividad real. Mostrar `N
   desconocido` cuando no pueda contarse; no inventar porcentaje. Conteo, estado
   y volumen son tres coberturas distintas. No extrapolar uso desconocido.
2. **Cuentas token incompatibles:** no apilar cache/reasoning si ya están incluidos
   en input/output; no sumar padre agregado + peticiones hijas. Dejar visibles
   los componentes no disponibles por fuente. Comparación entre fuentes solo
   bajo semántica compatible; de lo contrario, desglosar.
3. **Atribución:** el total global puede contener uso conocido a nivel sesión/work
   sin paso/actor conocido. Mostrarlo como subtotal separado. Al filtrar actor,
   mostrar solo registros atribuibles y un aviso de uso de alcance superior
   excluido; no repetir el total de sesión en cada actor ni repartir diferencias.
4. **Tamaños:** B y KiB (`1 KiB = 1024 B`) explícitos, sin conversión implícita
   tokens↔bytes. Estimación de tamaño lleva método, tokenizer/modelo/versión si
   existen. Contexto recibido, payload transferido y tokens consumidos tienen
   paneles/unidades distintas, nunca un eje o total combinado.
5. **Contexto por paso:** identificar recepción/inicio real medido y nativa(s)
   petición(es) asociadas; si solo se conocen tamaños por petición, mostrarlos
   con ese alcance. No sumarlos y rotular el resultado como contexto único de
   paso, ni igualar usage input con tamaño completo recibido.
6. **Tiempo concurrente:** duración de pared de cada intervalo ≠ suma de tiempos
   de agentes concurrentes. Si se muestra suma de duraciones, nombrarla así.
   Sin fin observado, intervalo `abierto`, fuera de percentiles de completados;
   no se vuelve error por el mero paso del tiempo. Espera sin evidencia = desconocida.
7. **Porcentajes:** mostrar n/N y fórmula. Denominador cero = no aplicable/sin
   población, no 0%. Evitar decimales que aparenten precisión superior a la fuente.
8. **Historia:** series muestran huecos, no líneas interpoladas o ceros ante
   datos ausentes. Un intervalo antiguo con datos se puede consultar sin purga.
   Un evento antiguo no prueba que una integración haya fallado.
9. **Compatibilidad:** definiciones equivalentes de proceso/resultados conservan
   las de `report`; distinguir su subtotal legacy conocido (native+estimated)
   del total nativo normalizado. No declarar equivalencia entre universos distintos.
10. **Cohortes de resultado:** anunciar si el rango selecciona fecha de cierre o
    fecha del evento. Propuesta: cohortes por cierre para aceptación/tokens por
    cambio aceptado y eventos por ocurrencia para actividad. Correcciones conocidas
    de esa cohorte, incluso posteriores al rango, se rotulan `observadas hasta
    <fecha de consulta>`; enlazar su lista y separar `fuera del intervalo`.
    No aparentar estabilidad definitiva de aceptación histórica.

Las fórmulas finales, dominios elegibles y reglas de intervalos/filtros deben
consolidarse con el diccionario A2/A4 (`Q-OBX-014`). Esto es propuesta UX, no
una afirmación de que el backend o el report actual ya soporten esas cohortes.

### Microejemplo ficticio de unidades, no dato observado

Una petición con `input=1000`, `output=200`, `cache_read=600` incluido en input
y `reasoning=80` incluido en output muestra **1200 tokens nativos**, no 1880.
Si el tamaño de un contexto se estimó en 800 tokens y el handoff midió 256 B,
ambos van a sus paneles de **tamaño**, sin sumarse a consumo. El badge puede ser
simultáneamente `native · partial · sin atribución a paso`: son dimensiones
distintas, no categorías excluyentes de un gráfico circular.

## 4. Detalle de trabajo: traza lógica y física observada

Entrar desde `Abrir trabajo y traza`, identificando proyecto+work. Cabecera
con breadcrumb, filtros heredados, fuente, rango y disponibilidad. Tabs/filas
de detalle: `Pasos y llamadas`, `Handoffs`, `Contextos nativos`, `Procedencia`.
No es una vista del contenido de la conversación.

```text
EJEMPLO ESTRUCTURAL FICTICIO — no sesión o captura real

TRAZA LÓGICA (relaciones procedentes de eventos; no causalidad de eficiencia)
Product Owner (A2) · paso W2.3
  -- H1 observado · handoff_id · 256 B native · accepted -->
UX (A3) · paso W2.4
  -- H2 observado · handoff_id · tamaño unavailable -->
Product Owner (A2) · paso W2.5

TRAZA FÍSICA (solo cuando existe evidencia nativa)
Contexto S1 · creación observada
  [W2.3 A2] -- cambio lógico de pack --> [W2.4 A3]
  misma sesión S1; reanudación NO inferida por el cambio lógico

Contexto S2 · creación observada -- recreación observada --> Contexto S3
  relación con H2: desconocida; no dibujar arista de correlación

Sin evento A2→A4: no dibujar comunicación solo porque ambos participan en W2.
```

El gráfico es una posible representación nativa. **La traza tabular equivalente
es obligatoria**, por legibilidad, teclado y fallback sin plugins:

| Momento | Tipo/capa | Emisor → receptor o contexto | Identificador/evidencia | Tamaño | Fuente/atribución/estado |
|---|---|---|---|---|---|
| `<ts>` | Handoff lógico observado | Product Owner (A2) → UX (A3), pasos | H1 y spans asociados | 256 B | Native; correlación conocida |
| `<ts>` | Cambio lógico de pack | A2 → A3 | Paso/pack registrado | No aplicable | No prueba de creación/reuso físico |
| `<ts>` | Ciclo de vida físico | S2 → S3 | Evento nativo de recreación | No disponible | Recreación observada; handoff desconocido |
| `<ts>` | Petición nativa | Sesión conocida; actor desconocido | Request id | Tokens en columna de consumo separada | Sin atribución a paso; no inventar enlace |

Las aristas se rotulan `handoff observado`, `relación nativa observada` o
`correlación conocida`; cualquier enlace lógico↔físico necesita evidencia
correlacionada accesible en metadatos. Sin evidencia, fila `desconocido`, no arista.
No usar anchura de enlace para sugerir tamaño cuando este falta; una arista lógica
no representa transmisión física confirmada. Emisor/receptor y recorder/fuente
son columnas separadas. Un recorder no sustituye al actor que produjo una decisión.

## 5. Estados y lenguaje visible

Los estados de **medición**, **atribución**, **frescura** y **consulta** son
ortogonales y pueden coexistir. Texto/etiqueta/forma además de color.

| Estado | Presentación/copy propuesta | No hacer |
|---|---|---|
| Native | `Nativo · <harness/API/provider>` y definición de categorías | Prometer categorías que la fuente no expone |
| Estimated | `Estimado · <método>`; serie y subtotal aparte | Llamarlo consumo real del modelo |
| Partial | `Parcial · n/N <unidad observable> con medición` | Mostrar suma conocida como total completo |
| Unavailable | `No disponible · <razón conocida / razón desconocida>` | Sustituir por 0 o ocultarlo de cobertura |
| Unattributed | `Conocido a nivel sesión/work · sin atribución a paso/actor` | Duplicar, prorratear o inferir identidad |
| No-data | `Sin registros para estos filtros y rango` + revisar filtros/historia | Afirmar cero consumo o fallo de ingesta |
| Zero | `0 <unidad> · observado`, solo con población/fuente que lo sustente | Convertir null/ausencia de eventos en cero; legacy v1 no admite token 0 |
| Stale / datos anteriores | `Último evento: <fecha> · consulta: <fecha> · frescura no garantizada` | Umbral rojo de SLA, fallo inferido por inactividad o hueco |
| Loading | Indicador nativo y `Consultando…`; filtros/alcance visibles | Mostrar ceros transitorios |
| Refresh con valores anteriores | `Valores de la consulta <fecha>; actualizando` si se conservan | Aparentar que ya responden a nuevos filtros |
| Empty instalación | `Aún no hay metadatos ingeridos. El trabajo puede continuar localmente.` Enlace a estado/ayuda existente | Requerir panel authoring, importación o datos inventados |
| Error consulta | `No se pudo consultar <panel/fuente>`; error seguro, reintento de consulta nativo | Rotular datos como «sin actividad» o volcar payloads en errores |
| Degraded | `Captura parcial / entrega pendiente` + razón y fecha conocidas | Hacer fallar el trabajo o asegurar que una cola remota/local está vacía sin evidencia |
| Denied / declined | `Integración no autorizada / configuración declinada; cobertura limitada` en estado conocido | Botón que eluda permisos o vuelva a pedirlos continuamente |
| Disabled/no aplicable | Control/panel con razón textual y alternativa disponible | Deshabilitar sin explicación, por ejemplo work sin proyecto inequívoco |
| Metadata legacy | `Importado · contrato <v1/unknown> · versión PC desconocida` | Inferir versión actual, identidad actual, tokens o contexto faltantes |
| Backlog/storage | `Pendientes conocidos <n> en <fecha>`; `Almacenamiento <tamaño>; fallo <si observado>` | Inventar total global live, purga automática o acción destructiva en Grafana |

Si Grafana/stack no está accesible, **no hay pantalla Grafana que pueda avisar**.
El estado/fallback y aviso pertenecen a los mecanismos existentes de Product
Coach, con acknowledgment global según el PRD; la propuesta no crea una UI host.
Cuando Grafana vuelve, muestra el último estado conocido y metadatos entregados,
sin prometer drenaje de colas sin nueva invocación/sincronización explícita.

## 6. Accesibilidad y adaptación (criterios de diseño, pendientes de verificar)

- Emplear variables, selector temporal, enlaces, filas y tablas nativos de Grafana.
  Nombres accesibles distintos: `Filtrar por proyecto`, `Filtrar por paso`,
  `Rango temporal`, `Abrir traza de <proyecto/work>`, etc.
- Recorrido teclado: tiempo/actualizar → filtros → navegación → enlaces de panel/
  filas → detalle → volver. Orden visual y de foco coherentes, foco visible,
  Escape cierra selectores, sin trampas. No usar hover, arrastre o zoom como única
  forma de acceder a definición, dato o traza.
- Contraste objetivo WCAG AA: texto normal ≥4.5:1; texto grande y componentes/
  foco significativos ≥3:1. Verificar tema final, no afirmar cumplimiento ahora.
  La información no depende solo de rojo/verde, gradiente o posición.
- Leyendas con nombres, líneas con estilos cuando corresponda y tabla alternativa;
  badges escritos para native/estimated/partial/unavailable/error.
- Objetivos interactivos de al menos 24×24 CSS px o separación equivalente;
  preferir controles nativos, no enlaces de iconos minúsculos.
- Referencia desktop 1440×900, compacto 1024×768; a 390 px/zoom 200% paneles
  apilados y filtros envueltos sin ocultar estado/unidades. Tabla ancha permite
  scroll horizontal local y acceso a IDs completos; no scroll horizontal de toda
  la página para usar filtros/navegación. No se requiere aplicación móvil nueva.
- Etiquetas numéricas abreviadas ofrecen valor exacto accesible; encabezados y
  unidades legibles, no truncar la única razón de unavailable/degraded.
- Cambios de filtro/consulta tienen feedback perceptible mediante capacidades
  nativas verificadas. Si una capacidad de Grafana no satisface un criterio,
  A4 debe resolver el encaje o devolver el impedimento antes de aprobar el plan;
  no se presume que «nativo» garantice accesibilidad.

## 7. Recorridos de comprobación futura

1. Primera apertura con datos de dos proyectos y dos versiones: resumen global,
   30 días, cobertura/fecha y enlaces visibles; ninguna edición de query/panel.
2. Abrir todo el historial: consultar datos de más de 30 días sin importación/
   purga y volver al rango inicial de presentación.
3. Filtrar proyecto→work→paso→actor: cifras recalculadas solo para el alcance
   evidenciado; uso coarse/unattributed sigue explicable, no se reparte.
4. Abrir trabajo/handoff: ver traza lógica y metadatos físicos solo correlacionados
   por evidencia; volver conserva filtros.
5. Comparar versiones con un mismo tipo de métrica, cobertura y muestras visibles;
   ningún mensaje de causalidad o recomendación.
6. Leer un hueco, un valor native+partial, un error y una integración declinada:
   cuatro situaciones inequívocas, todas navegables por teclado.
7. Repetir con metadatos legacy: fuente, contrato e incógnitas intactos.

Son criterios de revisión futuros, no pruebas ejecutadas. El pack adjunto fija
trazabilidad, findings y los límites del veredicto de definición.
