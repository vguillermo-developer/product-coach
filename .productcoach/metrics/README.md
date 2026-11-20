# v3 token metrics (archived)

The v3 token CSV metrics were replaced by v4 telemetry
(`PRD-product-coach-v4-observability-01`): events in
`.productcoach/telemetry/<work-id>/events.jsonl`, recorded, validated, and
reported with `tools/telemetry.py` (`skills/record-telemetry/SKILL.md`).

- `_v3-archive/`: the v3 metric files of this workspace, moved here unchanged.
  They are read-only and not used by v4.
- The v3 recording script, its CSV templates, and its document `finalize`
  mutation were removed.
