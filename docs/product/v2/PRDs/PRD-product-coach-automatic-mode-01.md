# PRD - Product Coach Automatic Mode Evolution (01)

## Metadata
- id: `PRD-product-coach-automatic-mode-01`
- slug: `product-coach-automatic-mode`
- sequence: `01`
- estado: `DRAFT`
- owner: `product-coach`
- fecha: `2026-03-01`
- pid_baseline_from: `docs/product/v2/PID.md@2026-02-27`
- pid_baseline_to: `docs/product/v2/PID.md@pending-automatic-mode`
- coverage_delta: `parcial` (reglas de activacion/ejecucion de `modo automatico` sobre flujo PRD)

## Resumen
Definir y validar una evolucion controlada del `modo automatico` en `product-coach`, sin romper:
- gate de readiness por comite,
- trazabilidad documental,
- control de riesgos en implementacion.

## Objetivo de cambio
Diseñar una regla operativa clara para `modo automatico` que indique:
- cuando puede activarse,
- desde que estado puede ejecutar,
- que limites mantiene (`QA`/`DONE`),
- como convive con la ruta manual.

## Contexto
En el baseline actual, `modo automatico` queda deshabilitado.
Este PRD propone su evolucion posterior sin mezclarla con `PRD-product-coach-v2-implementation-01`.

## Alcance incluido
- Definicion de activacion de `modo automatico` (opt-in por sesion).
- Definicion de comportamiento en `PRD:READY`:
  - autoarranque permitido o no,
  - prerequisitos exactos.
- Definicion de limites de ejecucion autonoma (`DRAFT -> QA` y nunca `DONE`, si aplica).
- Definicion de reportes obligatorios de resolucion de dudas/riesgos.
- Ajustes documentales de `SKILL.md`, playbook y presets solo cuando este PRD llegue a `READY` y se implemente.

## Alcance excluido
- Cambios en ponderacion de votos del comite (`PO=1`, `UX=1`, `TL=2`).
- Cambios en gate de unanimidad para pasar a `PRD:READY`.
- Cambios en semantica de `PID` como baseline canonico.

## Hipotesis a validar
- `H-001` El autoarranque desde `PRD:READY` reduce friccion sin aumentar regresiones.
- `H-002` Los limites de autonomia (`never DONE`) son suficientes para mantener control de usuario.
- `H-003` El costo en tokens por control adicional es razonable frente al retrabajo evitado.

## Requisitos del PRD (draft)
- `AM-001` Debe existir activacion explicita de `modo automatico` por sesion.
- `AM-002` Debe quedar documentado si `PRD:READY` autoarranca implementacion o espera orden explicita.
- `AM-003` Debe mantenerse gate de comite y `unanimity_result=pass` antes de cualquier implementacion.
- `AM-004` Deben definirse stop-conditions obligatorias en automatico.
- `AM-005` Debe mantenerse bloqueo de cierre autonomo a `PRD:DONE`.
- `AM-006` Debe existir reporte final de dudas/resoluciones/riesgos.

## Criterios de aceptación (draft)
- `AC-AM-001` Existe regla no ambigua para arranque desde `PRD:READY`.
- `AC-AM-002` Existe compatibilidad explicita entre ruta manual y ruta automatica.
- `AC-AM-003` Se mantienen invariantes de seguridad del proceso (`READY` con unanimidad, `DONE` manual).
- `AC-AM-004` La regla puede implementarse sin contradicciones contra PID/PRD vigentes.

## Riesgos
- Ambiguedad entre autoarranque y orden manual.
- Sobre-ejecucion por confianza inflada en automatico.
- Divergencia entre hosts al transportar preguntas/planes.

## Mitigaciones
- Mantener contrato de activacion explicito y session-scoped.
- Fijar gates y stop-conditions medibles.
- Exigir salida de auditoria en cada run automatico.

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
Este PRD no modifica el estado del PRD principal `PRD-product-coach-v2-implementation-01`.
