# PRD - Product Coach Worktree-Aware Handoff (01)

## Metadata
- id: `PRD-product-coach-worktree-aware-handoff-01`
- slug: `product-coach-worktree-aware-handoff`
- sequence: `01`
- estado: `DRAFT`
- owner: `product-coach`
- fecha: `2026-04-13`
- pid_baseline_from: `docs/product/v2/PID.md@2026-03-29`
- pid_baseline_to: `docs/product/v2/PID.md@pending-worktree-aware-handoff`
- coverage_delta: `parcial` (mejora futura sobre handoff multiagente e integracion con hosts/IDEs que soporten worktrees)

## Resumen
Definir una evolucion futura para que `product-coach` pueda entender y usar la capacidad de host/IDE denominada `handoff to worktree` sin perder trazabilidad, ownership ni reglas de consolidacion.

En la iteracion actual, el sistema soporta handoff logico entre subagentes, contexto temporal en `.productcoach/tmp/<work-id>/` y paralelismo conceptual con ownership disjunto, pero no define aislamiento por `git worktree` ni por worktrees gestionados por el host.

## Objetivo de cambio
Que un handoff a un agente o subagente pueda ejecutarse en un worktree aislado cuando el host lo soporte, manteniendo:
- contrato de contexto equivalente al handoff logico actual,
- ownership claro por slice,
- politica de integracion y resolucion de conflictos,
- limpieza de worktrees y contexto temporal,
- consolidacion final por el owner de fase (`A1`, `A4` o `A6`).

## Alcance incluido
- Definir que significa `worktree-aware handoff` dentro de `product-coach`.
- Definir campos minimos para transportar worktree en el handoff:
  - `worktree_mode`,
  - `worktree_id`,
  - `base_ref`,
  - `agent_branch`,
  - `owning_agent`,
  - `merge_owner`,
  - `conflict_policy`,
  - `cleanup_policy`.
- Definir cuando se permite usar worktrees por agente:
  - implementacion con slices paralelas,
  - investigacion tecnica aislada,
  - fixes QA con bajo riesgo de conflicto,
  - experimentos descartables que no deben tocar el working tree principal.
- Definir fallback cuando el host no soporte worktrees.
- Definir reglas para no confundir `handoff-context` temporal con estado Git/worktree.

## Alcance excluido
- Implementar soporte real de `git worktree` en esta iteracion.
- Asumir APIs concretas de Codex, Cursor, Windsurf u otros IDEs.
- Permitir merge automatico de cambios de subagentes sin revision del owner.
- Sustituir el contrato actual de `agent-context-pack` o `temporary_context_refs`.
- Convertir el catalogo estatico de agentes en pool dinamico de seleccion automatica.

## Relacion con PRDs existentes
- Extiende de forma futura el modelo cerrado en `PRD-product-coach-agent-orchestration-01` (`DONE`).
- No modifica el release actual de subagentes contextualizados.
- Puede combinarse con una futura iteracion de `specialist pool`, pero debe poder definirse como capacidad independiente porque el aislamiento por worktree tambien aplica a handoffs tecnicos explicitos.

## Preguntas abiertas
- `Q-001` El host expone worktrees como `git worktree` real, como sandbox propio, o como abstraccion no mapeable a Git?
- `Q-002` El worktree debe crearse por subagente, por task slice o por grupo paralelo?
- `Q-003` Quien puede integrar cambios desde un worktree: siempre `Tech Lead`, siempre `A1`, o el owner de fase?
- `Q-004` Que debe ocurrir cuando dos worktrees modifican los mismos archivos o contratos?
- `Q-005` Como debe auditarse el origen de cambios cuando un subagente entrega un diff desde worktree aislado?

## Requisitos del PRD (draft)
- `WTH-001` El handoff debe declarar explicitamente si usa `worktree_mode=none`, `host-managed` o `git-worktree`.
- `WTH-002` Cada worktree asignado debe tener un `owning_agent` y un `merge_owner`.
- `WTH-003` Ningun subagente debe integrar automaticamente cambios de otro worktree sin consolidacion del owner de fase.
- `WTH-004` El contrato de handoff debe separar `temporary_context_refs` de referencias Git/worktree.
- `WTH-005` Si el host no soporta worktrees, el flujo debe degradar a `logical-sequential-fallback` sin cambiar gates ni ownership.
- `WTH-006` El plan tecnico debe declarar `conflict_policy` antes de abrir worktrees paralelos.
- `WTH-007` El cierre del handoff debe incluir `cleanup_policy` y estado final del worktree (`merged`, `abandoned`, `kept-for-review`).

## Criterios de aceptacion (draft)
- `AC-WTH-001` El runtime puede distinguir handoff logico de handoff a worktree.
- `AC-WTH-002` La salida de handoff incluye campos suficientes para auditar rama/base/owner/integracion.
- `AC-WTH-003` El uso de worktrees no permite saltarse planner, QA, build-vs-buy ni gates de cierre.
- `AC-WTH-004` Existe fallback documentado para hosts sin soporte worktree.
- `AC-WTH-005` La politica de limpieza evita worktrees o contextos intermedios abandonados.

## Riesgos
- Confundir aislamiento de contexto con aislamiento Git real.
- Multiplicar ramas/worktrees sin ownership claro.
- Integrar cambios incompatibles por asumir que el paralelismo tecnico equivale a independencia funcional.
- Dejar worktrees abandonados tras cierre de PRD o handoff.

## Mitigaciones propuestas
- Mantener consolidacion secuencial por owner de fase.
- Exigir ownership por slice y `conflict_policy` antes de abrir worktrees paralelos.
- Tratar `handoff to worktree` como optimizacion de aislamiento, no como autorizacion para auto-merge.
- Mantener fallback secuencial como semantica base.

## Readiness gate (plantilla operativa)
- gate_target: `PRD:TO REFINE -> PRD:READY`
- gate_status: `pending`
- vote_record:
  - `PO`: `pending` | rationale: `TBD`
  - `UX`: `pending` | rationale: `TBD`
  - `Tech Lead`: `pending` | rationale: `TBD`
- weighted_result: `pending` (`PO=1`, `UX=1`, `TL=2`)
- unanimity_result: `pending`
- readiness_decision: `pending`

## Nota de coexistencia
Este PRD no cambia el release actual. Su objetivo es capturar la mejora futura para evaluarla despues de observar el comportamiento real de la iteracion de subagentes contextualizados.
