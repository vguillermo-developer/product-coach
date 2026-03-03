# Agent exchange files

Use this folder only when agents need to pass intermediate files.

Recommended layout:
- `.productcoach/exchanges/<prd-id>/...`

Rules:
- Keep files operational and temporary.
- Move accepted outcomes into canonical docs (`PID`/`PRD`) when needed.
- When a PRD moves to `DONE`, remove its folder under `exchanges/`.
