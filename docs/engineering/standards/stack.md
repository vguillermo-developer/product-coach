---
id: STD-STK
kind: standard
title: Product Coach tooling stack
version: 1
applies_to: [A4, A5, A7, A8]
stack: python-markdown-yaml
---

# Product Coach tooling stack

### STD-STK-001 Python standard-library tooling
- level: `must`
- rule: Maintain project tooling under `tools/` in Python 3 using the Python standard library, without adding third-party runtime dependencies as part of the current stack.
- rationale: `tools/build_adapters.py` and `tools/project_config.py` explicitly use the standard library only; the stakeholder confirmed this stack in Project Kick-off (W0).
- check: Inspect changed tooling imports and dependency files for new third-party runtime dependencies.

### STD-STK-002 Canonical Markdown and YAML frontmatter
- level: `must`
- rule: Preserve Markdown and YAML frontmatter for the canonical skill, agent, core, and workflow files; harness-native projections remain separate from those sources.
- rationale: `SKILL.md`, `agents/tech-lead.md`, and `MANIFEST.md` define the canonical formats and separation from adapters.
- check: Inspect changed canonical files and run `python3 tools/check_layout.py`.

### STD-STK-003 unittest tool tests
- level: `must`
- rule: Keep Python tool tests compatible with the existing unittest discovery command, without introducing an additional test-runner dependency.
- rationale: `tests/kickoff/test_kickoff.py` uses unittest; `MANIFEST.md` specifies the project-wide discovery command.
- check: Run `python3 -m unittest discover -s tests -t .` for tooling changes.
