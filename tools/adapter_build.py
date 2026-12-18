"""Deterministic, stdlib adapter rendering; no installation or native execution.

Public APIs: render_build(root, harness='all', project=None) -> {relative: bytes},
check_build(root, expected) -> sorted drift messages, write_build(root, expected)
-> changed paths, build(root, harness='all', project=None, check=False).
Templates: adapters/<harness>/templates/agent.md.tmpl or agent.toml.tmpl.
string.Template exposes only header (escaped validated fields) and body (minimal
role instructions). Templates are required, never replaced by embedded defaults.
Manifests describe paths relative to dist/<harness>, SHA256, install discovery
roots, effective models and source provenance. See operational S2-status.md.
"""

from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import tempfile
import tomllib
from pathlib import Path, PurePosixPath
from string import Template

if __package__:
    from . import project_config, resolve_models
    from .adapter_data import load_adapter
    from .build_adapters import INDEX_REL, load_agents, render_index
else:
    import project_config
    import resolve_models
    from adapter_data import load_adapter
    from build_adapters import INDEX_REL, load_agents, render_index

RUNTIME_TOOLS = (
    'project_config.py', 'resolve_models.py', 'standards.py', 'yaml_subset.py',
    'workflow_rules.py', 'pid_freshness.py', 'telemetry.py', 'delivery.py',
    'observation_contract.py', 'observation_state.py', 'observability.py',
)
SUPPORT_TREES = ('core', 'agents', 'workflows', 'standards', 'skills')
BUILD_REL = 'dist/BUILD.json'
ADAPTER_CONTEXT_REL = 'adapter-context.md'
CODEX_UI_REL = 'adapters/codex/templates/openai.yaml'
# Audited runtime inventory, not extension-based discovery. New canonical assets
# require an explicit reviewable declaration here; unknown files are preserved
# and block builds, even when their extensions look like canonical resources.
CANONICAL_RESOURCES = frozenset(
    [f'core/{name}.md' for name in (
        'delivery', 'document-model', 'invariants', 'limits', 'models', 'modes', 'naming',
        'operational-artifacts', 'principles')]
    + [f'core/schemas/{name}.v1.yaml' for name in (
        'agent', 'handoff', 'intake_packet', 'progress', 'project_config',
        'rejection_feedback', 'review_memory', 'scope_change', 'skill', 'stakeholder_brief', 'story', 'telemetry_event',
        'vote', 'workflow', 'pc_observation')]
    + [f'agents/{name}.md' for name in (
        'code-reviewer', 'frontend-engineer', 'overlays', 'product-coach',
        'product-owner', 'qa-engineer', 'software-engineer', 'tech-lead', 'ux')]
    + [f'workflows/{name}.md' for name in (
        'README', 'W0-project-kickoff', 'W1-intake-discovery',
        'W2-definition-refinement', 'W3-readiness', 'W4-technical-design-planning',
        'W5-implementation', 'W6-validation', 'W7-review-acceptance', 'W8-increment')]
    + [f'standards/{name}.md' for name in (
        'README', 'api-contracts', 'architecture', 'code-style', 'dependencies',
        'documentation', 'error-handling', 'frontend', 'observability', 'security',
        'testing', 'version-control')]
    + [f'skills/{name}/SKILL.md' for name in (
        'check-pid-freshness', 'clarify-and-brief', 'configure-project',
        'decompose-stories', 'design-architecture', 'document-change',
        'evaluate-dependency', 'implement-story', 'maintain-pid', 'normalize-input',
        'record-telemetry', 'refine-prd', 'review-code', 'review-ui-ux',
        'validate-functional', 'validate-technical', 'vote-readiness', 'write-prd')]
    + ['skills/review-ui-ux/references/ui-review-playbook.md']
)


def resource_destinations() -> dict[str, str]:
    """Explicit canonical-source -> private-payload paths, including root/index."""
    return {rel: (rel.removesuffix('SKILL.md') + 'instructions.md'
                  if rel.startswith('skills/') and rel.endswith('/SKILL.md') else rel)
            for rel in CANONICAL_RESOURCES | {'SKILL.md', INDEX_REL}}


class AdapterBuildError(ValueError):
    """Actionable build/preflight error; nothing has been installed."""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')


def safe_path(root: Path, rel: str) -> Path:
    """Reject traversal, ambiguous names and symlinks, including internal links."""
    if root.is_symlink() or not root.is_dir():
        raise AdapterBuildError('root: expected an existing non-symlink directory')
    if (not isinstance(rel, str) or not rel or PurePosixPath(rel).is_absolute()
            or any(p in ('', '.', '..') for p in rel.split('/'))
            or not re.fullmatch(r'[A-Za-z0-9_.\-/]+', rel)):
        raise AdapterBuildError(f'{rel!r}: unsafe relative path')
    path = root
    for part in rel.split('/'):
        path = path / part
        if path.is_symlink():
            raise AdapterBuildError(f'{rel}: symlink paths are not allowed')
    if not path.resolve().is_relative_to(root.resolve()):
        raise AdapterBuildError(f'{rel}: path escapes root')
    return path


def read_source(root: Path, rel: str) -> bytes:
    path = safe_path(root, rel)
    return _read_utf8(path, rel)


def _read_utf8(path: Path, rel: str) -> bytes:
    """Shared bounded read, after the caller fences its path namespace."""
    if not path.is_file():
        raise AdapterBuildError(f'{rel}: required source missing; supply the canonical source/template before build')
    with path.open('rb') as stream:
        raw = stream.read(2_000_001)
    if len(raw) > 2_000_000:
        raise AdapterBuildError(f'{rel}: source exceeds 2000000 byte budget')
    try:
        raw.decode('utf-8')
    except UnicodeError as exc:
        raise AdapterBuildError(f'{rel}: source must be UTF-8') from exc
    return raw


def tree_files(root: Path, rel: str) -> list[str]:
    """Walk without following symlinks; reject even dangling link directories."""
    base = safe_path(root, rel)
    if not base.exists():
        return []
    if not base.is_dir():
        raise AdapterBuildError(f'{rel}: expected directory')
    result = []
    for directory, dirs, files in os.walk(base, followlinks=False):
        for name in sorted(dirs + files):
            item = (Path(directory) / name).relative_to(root).as_posix()
            safe_path(root, item)
        for name in sorted(files):
            result.append((Path(directory) / name).relative_to(root).as_posix())
    return sorted(result)


def rewrite_refs(text: str, source: str = 'SKILL.md', destination: str | None = None,
                 destinations: dict[str, str] | None = None) -> str:
    """Relocate exact internal entry references; preserve URLs/public/history.

    Markdown links/reference definitions include self/relative targets/fragments.
    Other path tokens are canonical root-relative or file-relative paths. Bare
    prose/code SKILL.md is not a self-link (it can describe the public entry).
    Optional context parameters extend the old one-argument API compatibly.
    """
    destinations = resource_destinations() if destinations is None else destinations
    destination = destination or destinations.get(source, source)

    def relocate(target, *, link=False):
        path, marker, fragment = target.partition('#')
        if (':' in path or '?' in path or path.startswith(('/', '~'))
                or (path == 'SKILL.md' and not link)):
            return target
        if path == 'skills/<slug>/SKILL.md':
            return 'skills/<slug>/instructions.md' + (marker + fragment if marker else '')
        if path.startswith('skills/'):
            resolved = posixpath.normpath(path)
        else:
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
        emitted = destinations.get(resolved)
        if emitted is None or emitted == resolved:
            return target
        if path.startswith('skills/'):
            result = emitted
            actual_target = result
        else:
            result = posixpath.relpath(emitted, posixpath.dirname(destination) or '.')
            actual_target = posixpath.normpath(posixpath.join(posixpath.dirname(destination), result))
        if actual_target != emitted or emitted not in destinations.values():
            raise AdapterBuildError(f'{source}: reference {target!r} has no relocated payload target')
        return result + (marker + fragment if marker else '')

    def markdown_destination(line, start, *, inline):
        """Return destination and framing ends, without consuming another link.

        This is a single-line destination scanner, not a Markdown interpreter.
        Balanced parentheses, angle destinations and optional quoted/parenthesized
        titles are enough for the packaged reference contract. Escapes are kept
        byte-for-byte; only exact declared paths will subsequently relocate.
        """
        size = len(line)
        while start < size and line[start] in ' \t':
            start += 1
        if start == size:
            return None
        angle = line[start] == '<'
        start += int(angle)
        end, depth = start, 0
        while end < size:
            char = line[end]
            if char == '\\' and end + 1 < size:
                end += 2
                continue
            if angle:
                if char in '>\r\n':
                    break
            else:
                if char.isspace() or (char == ')' and depth == 0):
                    break
                if char == '(':
                    depth += 1
                elif char == ')':
                    depth -= 1
            end += 1
        if end == start or depth or (angle and (end == size or line[end] != '>')):
            return None
        after = end + int(angle)
        if not inline:
            return start, end, size
        tail = after
        while tail < size and line[tail] in ' \t':
            tail += 1
        if tail > after and tail < size and line[tail] in "\"'(":
            close = ')' if line[tail] == '(' else line[tail]
            tail += 1
            while tail < size and line[tail] != close and line[tail] not in '\r\n':
                tail += 2 if line[tail] == '\\' and tail + 1 < size else 1
            if tail == size or line[tail] != close:
                return None
            tail += 1
            while tail < size and line[tail] in ' \t':
                tail += 1
        return (start, end, tail + 1) if tail < size and line[tail] == ')' else None

    scheme = re.compile(r'(?<![A-Za-z0-9_./#%+-])[A-Za-z][A-Za-z0-9+.-]*:')

    def rewrite_line(line):
        # Recognize destination/URI spans before ANY free-path processing.
        # RFC3986 sub-delimiters include apostrophe and unbalanced parentheses.
        blocked = bytearray(len(line))
        replacements = []

        def protect(start, end):
            blocked[start:end] = b'\x01' * (end - start)

        # Definitions own the remainder of their line, including any title.
        definition = re.match(r'^[ \t]*\[[^\]\r\n]+\]:[ \t]*', line)
        if definition:
            span = markdown_destination(line, definition.end(), inline=False)
            if span:
                start, end, framing_end = span
                replacements.append((start, end, relocate(line[start:end], link=True)))
                protect(0, framing_end)

        # Match label brackets once, avoiding repeated forward label searches.
        labels, stack, escaped = {}, [], False
        for position, char in enumerate(line):
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '[':
                stack.append(position)
            elif char == ']' and stack:
                labels[stack.pop()] = position

        # Recognize a complete link before entering its label or destination.
        # Otherwise a scheme-based token owns its full RFC3986 lexical span.
        # This distinguishes closing Markdown framing from valid bare-URI ')',
        # without letting either span consume a neighboring recognized link.
        uri_chars = ":/?#[]@!$&'()*+,;=-._~%"
        cursor = 0
        while cursor < len(line):
            if blocked[cursor]:
                cursor += 1
                continue
            close = labels.get(cursor)
            if close is not None and line.startswith('(', close + 1):
                span = markdown_destination(line, close + 2, inline=True)
                if span:
                    start, end, framing_end = span
                    replacements.append((start, end, relocate(line[start:end], link=True)))
                    protect(cursor, framing_end)
                    cursor = framing_end
                    continue
            match = scheme.match(line, cursor) if line[cursor].isalpha() else None
            if match:
                end = match.end()
                while end < len(line) and (line[end].isalnum() or line[end] in uri_chars):
                    end += 1
                protect(cursor, end)
                cursor = end
                continue
            cursor += 1

        # Only unclaimed prose/code spans are eligible for standalone paths.
        # Consume whole tokens (not suffixes), retaining non-entry extensions.
        delimiters = '()[]{}<>`"*'
        cursor = 0
        while cursor < len(line):
            if blocked[cursor] or line[cursor].isspace() or line[cursor] in delimiters:
                cursor += 1
                continue
            start = cursor
            while cursor < len(line) and not blocked[cursor] and not line[cursor].isspace():
                if line.startswith('<slug>', cursor):
                    cursor += len('<slug>')
                elif line[cursor] in delimiters:
                    break
                else:
                    cursor += 1
            token = line[start:cursor]
            end = len(token.rstrip('.,;!'))
            leading = 0
            if token.startswith("'") and token[:end].endswith("'") and end > 1:
                leading, end = 1, end - 1
            value = relocate(token[leading:end])
            replacements.append((start + leading, start + end, value))

        # Splice original spans once: untouched framing/newlines stay identical,
        # and emitted paths are never rescanned as canonical references.
        output, cursor = [], 0
        for start, end, value in sorted(replacements):
            output.extend((line[cursor:start], value))
            cursor = end
        output.append(line[cursor:])
        return ''.join(output)

    historical = False
    lines = []
    for line in text.splitlines(keepends=True):
        if re.match(r'^migrated_from:', line):
            historical = True
        elif historical and line.strip() and not line.startswith((' ', '\t')):
            historical = False
        if historical:
            lines.append(line)
            continue
        lines.append(rewrite_line(line))
    return ''.join(lines)


def preflight_project_standards(project: Path) -> None:
    """Fence effective canonical-validator inputs before it reads any standards.

    The existing standards owner applies defaults/validates path semantics; only
    directory spelling normalization and bounded source fencing happen here.
    """
    owner = project_config.standards_tool
    config, errors = owner.load_config(project)  # Config bytes already fenced.
    if errors:
        raise AdapterBuildError('project configuration invalid: ' + '; '.join(errors))
    # PurePosixPath removes './', repeated separators and trailing '/', never '..'.
    rel = str(PurePosixPath(config['path']))

    def fence(relative):
        # Config owner already rejects absolute/traversal. Unlike generated
        # output names, canonical project directories may contain Unicode/spaces.
        path = project
        for component in PurePosixPath(relative).parts:
            path = path / component
            if path.is_symlink():
                raise AdapterBuildError(f'{relative}: symlink paths are not allowed')
        if not path.resolve().is_relative_to(project.resolve()):
            raise AdapterBuildError(f'{relative}: path escapes project')
        return path

    base = fence(rel)
    # Missing inherited default directories are legitimate (canonical behavior).
    if not base.is_dir():
        return
    for path in sorted(base.glob('*.md')):
        if path.name not in owner.SKIPPED_FILES:
            relative = path.relative_to(project).as_posix()
            _read_utf8(fence(relative), relative)


def role_body(agent: dict, model: dict, capability: dict) -> str:
    if agent['id'] == 'A1':
        context = ('Load the public product-coach skill SKILL.md using native skill loading. '
                   'Its absolute directory is the ProductCoach root; pass that root in every role context pack. '
                   'If the loader does not supply that root, stop and escalate; do not guess an installation.')
    else:
        context = ('Obtain the absolute ProductCoach root from the supplied role context pack. '
                   'If missing, stop and escalate through the declared role chain to A1; '
                   'do not guess paths or find another installation.')
    return '\n\n'.join((
        context,
        f'Read <ProductCoach root>/{ADAPTER_CONTEXT_REL} before executing the role. '
        'Use only actually exposed native tools/modes under existing user controls; follow its declared fallbacks.',
        f"Read <ProductCoach root>/agents/{agent['slug']}.md and its declared loads. "
        'Execute only the supplied workflow step and authorized boundaries; internal skills use instructions.md.',
        f"Requested model preference: {model['model']} ({model['tier']}; {model['source']}). "
        'Record requested and actual separately. If unavailable, use an available fresh-context generic subagent '
        'with the same canonical role pack, or the declared sequential fallback; independent review/QA in shared '
        'context records independence=not_achieved. Never change providers or require a model. '
        'Selecting a primary agent does not guarantee a session model switch.',
        capability['native_agent']['repository_instructions'],
        'No adapter grants permissions, tools, provider settings or MCP connections. Honor existing user controls; '
        'stop and escalate blocked actions without bypass. Product go-ahead remains separate from native approval.',
    ))


def render_codex_ui(raw: bytes) -> bytes:
    """Validate the shipped instruction-only UI subset; copy source bytes exactly.

    Official skills optional-metadata and skill-creator openai_yaml.md document
    these fields. This deliberately restricted flat two-section subset accepts
    JSON-escaped, double-quoted YAML strings and a boolean, not arbitrary YAML,
    assets, dependencies or native-agent/session settings. No Template expansion:
    $product-coach is a literal native skill mention.
    """
    schema = {'interface': {'display_name': str, 'short_description': str, 'default_prompt': str},
              'policy': {'allow_implicit_invocation': bool}}
    parsed, section = {}, None
    try:
        for line in raw.decode('utf-8').splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            if line in ('interface:', 'policy:'):
                section = line[:-1]
                if section in parsed:
                    raise ValueError(f'duplicate section {section}')
                parsed[section] = {}
                continue
            match = re.fullmatch(r'  ([a-z_]+): (.+)', line)
            if section is None or not match:
                raise ValueError('expected interface/policy sections and two-space scalar fields')
            key, value = match.groups()
            if key not in schema[section] or key in parsed[section]:
                raise ValueError(f'{section}.{key}: unsupported or duplicate field')
            parsed[section][key] = json.loads(value)
        if set(parsed) != set(schema):
            raise ValueError('interface and policy sections are required')
        for group, fields in schema.items():
            if set(parsed[group]) != set(fields):
                raise ValueError(f'{group}: expected exactly {", ".join(fields)}')
            for key, kind in fields.items():
                value = parsed[group][key]
                if type(value) is not kind or (kind is str and
                        (not value.strip() or any(ord(c) < 32 for c in value))):
                    raise ValueError(f'{group}.{key}: expected nonempty single-line string or boolean')
        if not 25 <= len(parsed['interface']['short_description']) <= 64:
            raise ValueError('interface.short_description: expected 25–64 characters')
        if not re.search(r'\$product-coach(?![a-z0-9-])', parsed['interface']['default_prompt']):
            raise ValueError('interface.default_prompt: must mention literal $product-coach')
    except (UnicodeError, ValueError) as exc:
        raise AdapterBuildError(f'{CODEX_UI_REL}: invalid skill UI metadata: {exc}') from exc
    return raw


def render_adapter_context(adapter: dict) -> bytes:
    """Installed runtime projection of ready S1 data, not a second capability map."""
    lines = [
        f'# Runtime adapter context — {adapter["harness"]}', '',
        'Generated from verified adapter data. Static documentation evidence is not live native conformance.', '',
        '## Root and progressive loading', '',
        'The ProductCoach root is the absolute directory of the loaded public product-coach SKILL.md. '
        'Keep the real project root separate. Pass both roots and the work id in every role context pack. '
        'If the resolved ProductCoach root is missing, stop and escalate through A1; never guess another installation. '
        'Read only the current canonical role, its loads, the selected workflow step and needed private instructions.md.', '',
        '## Canonical intent and interaction mapping', '',
        '- ask: conversational intent, no product/code/configuration edits; use the available conversation channel.',
        '- plan: analysis/review intent, no product/code edits. Native planning surfaces and switch limits are below.',
        '- agent(write_scope): execute only the authorized canonical scope; native agent placement is not a security grant.',
        '- With no exposed programmatic switch, keep current native mode and apply required_mode intent. '
        'Record detected actual mode only when observable, never invent mode_switch=switched.',
        '- Only A1 interacts with the stakeholder. For short/closed questions prefer the actually exposed native '
        'question UI (interaction_channel=native_ui); for open/long conversations use ask when available; '
        'otherwise use plain text (text). Native tool names and exposure limits are in the verified cells below.',
        '- Plan approval uses an available native UI or explicit yes/no. Record product go-ahead separately; '
        'a native permission approval never substitutes for it. Never activate automatic/autopilot execution.', '',
        '## Execution and preserved controls', '',
        'Native model fields are preferences, not entitlements or mandatory policies. Keep model_requested and '
        'model_actual separate; if unavailable use an available fresh generic child with the canonical role pack '
        'or sequential separate role packs. Never change provider/authentication or user configuration to fulfill a preference. '
        'A8/A7 require fresh non-producing context: if unavailable record independence=not_achieved per step. '
        'A1 reports relevant limitations/lost guarantees once per session; gates still apply.', '',
        'No adapter grants permissions, tool allowlists, sandbox exceptions, credentials, dependencies or MCP connections. '
        'Honor existing user controls. Stop a blocked action, record permission_blocked and escalate without another '
        'tool/path bypass. Carry denied operational writes as pending events. Native token readouts need actual '
        'actor/step attribution; otherwise usage is unavailable, never fabricated from shared aggregates.', '',
        '## Verified native mappings and limitations', '',
    ]
    excluded = {'skill_format', 'skill_discovery', 'agent_format', 'agent_discovery', 'installation_scope'}
    for name, cell in sorted(adapter['capabilities']['capabilities'].items()):
        if name in excluded:
            continue
        lines.extend((f'### {name} — {cell["status"]}', '', cell['summary'], ''))
        for group in ('limitation', 'security'):
            for key, value in sorted(cell.get(group, {}).items()):
                lines.append(f'- {group}.{key}: {value}')
        for key, evidence in sorted(cell['evidence'].items()):
            lines.append(f'- evidence.{key}: {evidence["url"]} (verified {evidence["date"]}) — {evidence["detail"]}')
        lines.append('')
    return ('\n'.join(lines) + '\n').encode('utf-8')


def entry_with_adapter_context(raw: bytes) -> bytes:
    """Insert a generated prelude after frontmatter, preserving canonical body."""
    header, separator, body = raw.partition(b'\n---\n')
    if not raw.startswith(b'---\n') or not separator:
        raise AdapterBuildError('SKILL.md: required public skill frontmatter missing')
    prelude = (
        '\n## Installed adapter context (generated)\n\n'
        'Resolve this loaded skill directory to its absolute ProductCoach root; keep the real project root separate. '
        'If the loader does not expose that absolute root, stop and escalate rather than guessing another installation. '
        f'Before routing or delegating, read <ProductCoach root>/{ADAPTER_CONTEXT_REL}. '
        'Pass that same resolved root, the real project root and work id in every role context pack. '
        'Apply the selected-harness mappings and honest fallbacks under existing user controls. '
        'Then follow the canonical entrypoint below, loading roles and instructions progressively.\n'
    ).encode('utf-8')
    return header + separator + prelude + body


def render_agent(root: Path, agent: dict, model: dict, adapter: dict) -> tuple[str, bytes]:
    """Render one validated native wrapper from the selected harness template."""
    name = adapter.get('harness')
    if name not in resolve_models.HARNESSES:
        raise AdapterBuildError(f'harness: unsupported selection {name!r}')
    for data in ('capabilities', 'models'):
        read_source(root, f'adapters/{name}/{data}.yaml')
    verified = load_adapter(root / 'adapters', name)
    if adapter != verified:
        raise AdapterBuildError(f'{name}: renderer requires the current verified adapter data')
    cap = adapter['capabilities']
    native = cap['native_agent']
    slug = agent['slug']
    if not isinstance(slug, str) or not re.fullmatch(r'[a-z][a-z0-9-]*', slug):
        raise AdapterBuildError(f'agents: unsafe slug {slug!r}')
    body = role_body(agent, model, cap)
    values = {
        'name': agent['display_name'], 'description': agent['mission'],
        native['model_field']: model['model'],
    }
    if 'include-custom-instructions' in native['fields']:
        values['include-custom-instructions'] = True
    if 'mode' in native['fields']:
        mode = 'primary' if agent['id'] == 'A1' else 'subagent'
        if mode not in native['mode_values']:
            raise AdapterBuildError(f'{adapter["harness"]}: unsupported native mode {mode}')
        values['mode'] = mode
    if native['instruction_source'] == 'developer_instructions':
        values['developer_instructions'] = body
    values = {key: values[key] for key in native['fields']}
    is_toml = native['format'] == 'toml'
    if any(isinstance(v, str) and any(ord(c) < 32 for c in v) for k, v in values.items()
           if k != 'developer_instructions'):
        raise AdapterBuildError(f'agents/{slug}: native metadata must be single-line text')

    # JSON strings are safe YAML double-quoted scalars and TOML basic strings.
    # Do not use the canonical YAML subset parser for native escaped strings.
    header = '\n'.join(f'{key}{" = " if is_toml else ": "}{json.dumps(value, ensure_ascii=False)}'
                       for key, value in values.items())
    template_rel = f'adapters/{adapter["harness"]}/templates/agent.{"toml" if is_toml else "md"}.tmpl'
    template = read_source(root, template_rel).decode('utf-8')
    try:
        rendered = Template(template).substitute(header=header, body='' if is_toml else body)
        if is_toml:
            parsed = tomllib.loads(rendered)
        else:
            match = re.fullmatch(r'---\n(.*?)\n---\n(.*)', rendered, re.S)
            if not match or match.group(2).strip() != body:
                raise ValueError('Markdown template must preserve the supplied role body and frontmatter')
            parsed = {}
            for line in match.group(1).splitlines():
                key, separator, value = line.partition(': ')
                if not separator or key in parsed:
                    raise ValueError('expected unique flat native fields with JSON-escaped scalar values')
                parsed[key] = json.loads(value)
        if parsed != values or any(type(parsed[key]) is not type(value) for key, value in values.items()):
            raise ValueError('template must emit exactly the validated native fields (no grants or extra fields)')
    except (KeyError, ValueError) as exc:
        raise AdapterBuildError(f'{template_rel}: invalid header/body template: {exc}') from exc
    return f'agents/{slug}{cap["installation"]["agent_extension"]}', rendered.encode('utf-8')


def render_registers(root: Path) -> dict[str, bytes]:
    """Render root registers independently of templates, gating every S1 pair."""
    root = Path(root).absolute()
    adapters = {}
    for name in sorted(resolve_models.HARNESSES):
        for data in ('capabilities', 'models'):
            read_source(root, f'adapters/{name}/{data}.yaml')
        adapters[name] = load_adapter(root / 'adapters', name)
    return _render_registers(adapters)


def _render_registers(adapters: dict) -> dict[str, bytes]:
    capabilities = ['# Verified harness capabilities', '', 'Generated from verified adapter data; not native conformance evidence.', '']
    limitations = ['# Harness limitations and security boundaries', '', 'Generated from all verified cells; adapters change no user security controls.', '']
    for harness, adapter in sorted(adapters.items()):
        for target in (capabilities, limitations):
            target.extend([f'## {harness}', ''])
        for dimension, cell in sorted(adapter['capabilities']['capabilities'].items()):
            entry = [f'### {dimension} — {cell["status"]}', '', cell['summary'], '']
            for source, evidence in sorted(cell['evidence'].items()):
                entry.append(f'- {source}: {evidence["url"]} (verified {evidence["date"]}) — {evidence["detail"]}')
            entry.append('')
            capabilities.extend(entry)
            detail = []
            if 'limitation' in cell:
                for key, text in sorted(cell['limitation'].items()):
                    detail.append(f'- {key}: {text}')
            if 'security' in cell:
                for key, text in sorted(cell['security'].items()):
                    detail.append(f'- security.{key}: {text}')
            if detail:
                capabilities.extend(detail + [''])
                limitations.extend(entry + detail + [''])
    return {'dist/CAPABILITIES.md': ('\n'.join(capabilities) + '\n').encode('utf-8'),
            'dist/LIMITATIONS.md': ('\n'.join(limitations) + '\n').encode('utf-8')}


def render_build(root: Path, harness: str = 'all', project: Path | None = None) -> dict[str, bytes]:
    """Fresh render of complete expected scope. No writes; all S1 data must be ready."""
    root = Path(root).absolute()
    if root.is_symlink() or not root.is_dir():
        raise AdapterBuildError('root: expected an existing non-symlink ProductCoach directory')
    if harness not in resolve_models.HARNESSES + ['all']:
        raise AdapterBuildError(f'harness: unsupported selection {harness!r}')
    selected = sorted(resolve_models.HARNESSES if harness == 'all' else [harness])
    provenance = {}
    sources = {}
    originals = {}

    def source(rel):
        if rel not in originals:
            originals[rel] = read_source(root, rel)
        raw = originals[rel]
        provenance[rel] = digest(raw)
        return raw

    destinations = resource_destinations()
    discovered = set()
    for tree in SUPPORT_TREES:
        if not safe_path(root, tree).is_dir():
            raise AdapterBuildError(f'{tree}: required canonical directory missing')
        for rel in tree_files(root, tree):
            if '__pycache__' in PurePosixPath(rel).parts:
                continue
            if rel not in CANONICAL_RESOURCES and rel != INDEX_REL:
                raise AdapterBuildError(f'{rel}: undeclared canonical resource; unexpected private source preserved (not packaged)')
            discovered.add(rel)
    missing = CANONICAL_RESOURCES - discovered
    if missing:
        raise AdapterBuildError('Required declared canonical resources missing: ' + ', '.join(sorted(missing)))
    for rel in sorted(CANONICAL_RESOURCES):
        dest = destinations[rel]
        sources[dest] = rewrite_refs(source(rel).decode('utf-8'), rel, dest, destinations).encode('utf-8')
    # Preflight all source paths before legacy parsers read them.
    agents, overlay_registry = load_agents(root, sources=originals)
    agent_tiers = {agent['id']: agent.get('model_tier', '') for agent in agents}
    overlays = {name: overlay_registry.get(f'{name}_base_actors', [])
                for name in overlay_registry.get('overlays', []) or []}
    if not agents or not any(a.get('id') == 'A1' for a in agents):
        raise AdapterBuildError('agents: canonical roster must include A1')
    ids = set()
    for agent in agents:
        for key in ('id', 'slug', 'display_name', 'mission', 'model_tier'):
            if not isinstance(agent.get(key), str) or not agent[key].strip():
                raise AdapterBuildError(f'agents: required text field {key} missing')
        if agent['id'] in ids:
            raise AdapterBuildError(f'agents: duplicate id {agent["id"]}')
        ids.add(agent['id'])
        if f'agents/{agent["slug"]}.md' not in sources:
            raise AdapterBuildError(f'agents: slug {agent["slug"]!r} must identify its canonical role file')
    sources['SKILL.md'] = rewrite_refs(source('SKILL.md').decode('utf-8'), destinations=destinations).encode('utf-8')
    index = render_index(root, roster=(agents, overlay_registry)).encode('utf-8')
    sources[INDEX_REL] = rewrite_refs(index.decode('utf-8'), INDEX_REL, destinations=destinations).encode('utf-8')
    for tool in RUNTIME_TOOLS:
        sources[f'tools/{tool}'] = source(f'tools/{tool}')
    # Optional own integration descriptors are absent until their adapter story
    # supplies them. The generic API rejects unknown paths/hashes before copying.
    from observability import integration_descriptor
    integrations = {}
    for name in sorted(resolve_models.HARNESSES):
        try:
            loaded = integration_descriptor(root, name)
        except Exception as exc:
            raise AdapterBuildError(f'{name}: invalid own observability integration inventory') from exc
        if loaded is not None:
            descriptor, files = loaded
            integrations[name] = (descriptor, files)
            for rel, raw in files.items():
                provenance[rel] = digest(raw)
    for tool in ('adapter_build.py', 'build_adapters.py'):
        source(f'tools/{tool}')  # Build provenance only; never runtime payload.
    adapters = {}
    for name in sorted(resolve_models.HARNESSES):
        for data in ('capabilities', 'models'):
            rel = f'adapters/{name}/{data}.yaml'
            raw = source(rel)
            if data == 'models':
                sources[rel] = raw
        adapters[name] = load_adapter(root / 'adapters', name)
    context = {'harnesses': selected, 'model_context': 'shipped_defaults'}
    if project is not None:
        project = Path(project).absolute()
        config_raw = read_source(project, project_config.CONFIG_REL)
        _state, _config_data, config_errors = project_config.read_config(project)
        if config_errors:
            raise AdapterBuildError('project configuration invalid: ' + '; '.join(config_errors))
        preflight_project_standards(project)
        result = project_config.validate(project, project_config.Context(
            root, agent_tiers=agent_tiers, overlays=overlays))
        if not result['valid']:
            raise AdapterBuildError('project configuration invalid: ' + '; '.join(result['errors']))
        context.update(model_context='validated_project', project_identity=digest(str(project.resolve()).encode('utf-8')),
                       config_sha256=digest(config_raw))
    rows = resolve_models.resolve_all(root, project, root / 'adapters', selected,
                                     agent_tiers=agent_tiers, overlays=overlays)
    expected = {INDEX_REL: index, **_render_registers(adapters)}
    expected[BUILD_REL] = json_bytes({'schema': 'adapter_build.v1', **context})
    for name in selected:
        adapter = adapters[name]
        template_rel = f'adapters/{name}/templates/agent.{"toml" if adapter["capabilities"]["native_agent"]["format"] == "toml" else "md"}.tmpl'
        local_provenance = dict(provenance)
        local_provenance[template_rel] = digest(read_source(root, template_rel))
        payload = {f'skills/product-coach/{rel}': raw for rel, raw in sources.items()}
        if name in integrations:
            descriptor, files = integrations[name]
            for rel, raw in files.items():
                payload[f'skills/product-coach/{rel}'] = raw
        payload['skills/product-coach/SKILL.md'] = entry_with_adapter_context(sources['SKILL.md'])
        payload[f'skills/product-coach/{ADAPTER_CONTEXT_REL}'] = render_adapter_context(adapter)
        if name == 'codex':
            ui = read_source(root, CODEX_UI_REL)
            payload['skills/product-coach/agents/openai.yaml'] = render_codex_ui(ui)
            local_provenance[CODEX_UI_REL] = digest(ui)
        models = [row for row in rows if row['harness'] == name]
        for agent in agents:
            model = next(row for row in models if row['agent'] == agent['id'])
            rel, raw = render_agent(root, agent, model, adapter)
            if rel in payload:
                raise AdapterBuildError(f'{name}/{rel}: native agent collision')
            payload[rel] = raw
        manifest = {
            'schema': 'adapter_manifest.v1', 'harness': name, 'build_context': context,
            'payload_roots': {'skill': 'skills/product-coach', 'agents': 'agents'},
            'installation': adapter['capabilities']['installation'],
            'native_agent': adapter['capabilities']['native_agent'],
            'files': [{'path': rel, 'sha256': digest(raw), 'bytes': len(raw)} for rel, raw in sorted(payload.items())],
            'models': models, 'model_setup': {'kind': 'preferences_only', 'actual_model': 'record_at_execution',
                'unavailable': 'fresh generic subagent with canonical role pack or declared sequential fallback',
                'primary_session_switch': 'not_guaranteed', 'permissions_emitted': False},
            'provenance': local_provenance,
        }
        if name in integrations:
            manifest['observability_integration'] = {
                'integration_id': descriptor['integration_id'], 'revision': descriptor['revision'],
                'native_trust': 'separate', 'native_observed': False}
        payload['manifest.json'] = json_bytes(manifest)
        for rel, raw in payload.items():
            expected[f'dist/{name}/{rel}'] = raw
    preflight(root, expected)
    return dict(sorted(expected.items()))


def preflight(root: Path, expected: dict[str, bytes]) -> None:
    folded = set()
    components = {}
    all_keys = {rel.casefold() for rel in expected}
    for rel, raw in sorted(expected.items()):
        if rel != INDEX_REL and not rel.startswith('dist/'):
            raise AdapterBuildError(f'{rel}: output outside generated boundaries')
        if rel == 'dist/README.md' or not isinstance(raw, bytes):
            raise AdapterBuildError(f'{rel}: invalid generated output')
        path = safe_path(root, rel)
        for component in (PurePosixPath(rel), *PurePosixPath(rel).parents):
            spelling = str(component)
            key = spelling.casefold()
            if key in components and components[key] != spelling:
                raise AdapterBuildError(f'{rel}: component case/path output collision with {components[key]}')
            components[key] = spelling
        if path.exists() and not path.is_file():
            raise AdapterBuildError(f'{rel}: output collides with a directory/non-regular file')
        for parent in path.parents:
            if parent == root:
                break
            if parent.exists() and not parent.is_dir():
                raise AdapterBuildError(f'{rel}: output parent collides with a file')
        key = rel.casefold()
        if key in folded or any(str(p).casefold() in all_keys for p in PurePosixPath(rel).parents if str(p) != '.'):
            raise AdapterBuildError(f'{rel}: case/path output collision')
        folded.add(key)


def check_build(root: Path, expected: dict[str, bytes]) -> list[str]:
    """Compare fresh expected bytes, including root registers and excluded harnesses."""
    root = Path(root).absolute()
    preflight(root, expected)
    actual = set(tree_files(root, 'dist')) - {'dist/README.md'}
    drift = [f'extra: {rel}' for rel in actual - set(expected)]
    for rel, raw in expected.items():
        path = safe_path(root, rel)
        if not path.exists():
            drift.append(f'missing: {rel}')
        elif path.read_bytes() != raw:
            drift.append(f'changed: {rel}')
    return sorted(drift)


def write_build(root: Path, expected: dict[str, bytes]) -> list[str]:
    """Prepare all changed outputs before per-file atomic publication.

    Staging is owned, same-filesystem, and bounded to the supplied changed bytes.
    Preparation failure leaves outputs untouched. Publication is NOT a multi-file
    transaction: ordinary errors/crashes can leave a published prefix; rerun a
    fresh check/build to detect/repair it. No rollback or deletion of extras.
    """
    root = Path(root).absolute()
    preflight(root, expected)
    extras = [item for item in check_build(root, expected) if item.startswith('extra:')]
    if extras:
        raise AdapterBuildError('Unexpected files preserved; reconcile scope or move them explicitly before rebuild:\n' + '\n'.join(extras))
    changed = [rel for rel, raw in sorted(expected.items())
               if not (safe_path(root, rel).is_file()
                       and safe_path(root, rel).read_bytes() == raw)]
    if not changed:
        return []
    # No project-local runtime/state convention is needed by distributed builds.
    with tempfile.TemporaryDirectory(dir=root, prefix='.adapter-build-') as owned:
        staging = Path(owned)
        staged = {}
        for rel in changed:
            with tempfile.NamedTemporaryFile(dir=staging, prefix='output-', delete=False) as stream:
                staged[rel] = Path(stream.name)
                stream.write(expected[rel])
                stream.flush()
                os.fsync(stream.fileno())
        for rel, temp in staged.items():
            if temp.read_bytes() != expected[rel]:
                raise AdapterBuildError(f'{rel}: prepared output byte validation failed; nothing published')
        # Validate the entire scope again, not just whichever file publishes next.
        preflight(root, expected)
        extras = [item for item in check_build(root, expected) if item.startswith('extra:')]
        if extras:
            raise AdapterBuildError('Unexpected files preserved; nothing published:\n' + '\n'.join(extras))
        published = []
        try:
            for rel, temp in staged.items():
                path = safe_path(root, rel)
                path.parent.mkdir(parents=True, exist_ok=True)
                safe_path(root, rel)
                temp.replace(path)
                published.append(rel)
        except (OSError, AdapterBuildError) as exc:
            raise AdapterBuildError(
                f'Publication interrupted after {len(published)} known files '
                f'({", ".join(published) or "none"}); run fresh --check and rebuild: {exc}') from exc
    return changed


def build(root: Path, harness: str = 'all', project: Path | None = None, *, check=False) -> list[str]:
    expected = render_build(root, harness, project)
    return check_build(root, expected) if check else write_build(root, expected)
