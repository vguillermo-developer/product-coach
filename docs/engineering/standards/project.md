---
id: STD-PRJ
kind: standard
title: Product Coach repository conventions
version: 1
applies_to: [A4, A5, A7, A8]
stack: any
---

# Product Coach repository conventions

### STD-PRJ-001 Generated artifacts stay derived
- level: `must`
- rule: Change the canonical inputs and regenerate declared generated artifacts through `tools/build_adapters.py`; do not maintain generated outputs by hand. The current generated target is `agents/INDEX.md`; harness projections remain pending their PRD implementation.
- rationale: `MANIFEST.md` separates canonical sources and projections; `tools/build_adapters.py` declares the current generation target.
- check: Inspect the changed source and generated-output pairs and run `python3 tools/build_adapters.py --check`.

### STD-PRJ-002 Repository validation commands
- level: `must`
- rule: Validate canonical framework changes with `python3 tools/check_layout.py` and generated-output freshness with `python3 tools/build_adapters.py --check`; validate Python tooling changes with `python3 -m unittest discover -s tests -t .` as well.
- rationale: `MANIFEST.md` specifies these commands as the repository validation baseline.
- check: Verify successful outputs for the commands applicable to the change.
