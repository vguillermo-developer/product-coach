"""S2 infrastructure regressions with owned scratch header/body fixtures.

S3 real-template coverage lives in test_projections. No native runs or installs.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import adapter_build as builder
from tools import build_adapters, project_config, resolve_models
from tools.adapter_data import AdapterDataError, load_adapter

ROOT = Path(__file__).resolve().parents[2]
FIXTURE_TEMPLATES = {
    'copilot': '---\n$header\n---\n\n$body\n',
    'opencode': '---\n$header\n---\n\n$body\n',
    'codex': '$header\n',
}


def native_fields(text):
    """Decode generator's documented flat, JSON-escaped YAML scalar subset."""
    return {key: json.loads(value) for key, value in
            (line.split(': ', 1) for line in text.split('---\n')[1].splitlines())}


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='product-coach-s2-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'canonical'
        self.root.mkdir()
        for name in (*builder.SUPPORT_TREES, 'tools'):
            shutil.copytree(ROOT / name, self.root / name, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copyfile(ROOT / 'SKILL.md', self.root / 'SKILL.md')
        for harness in resolve_models.HARNESSES:
            directory = self.root / 'adapters' / harness
            directory.mkdir(parents=True)
            for name in ('capabilities.yaml', 'models.yaml'):
                shutil.copyfile(ROOT / 'adapters' / harness / name, directory / name)
            template = directory / 'templates' / f'agent.{"toml" if harness == "codex" else "md"}.tmpl'
            template.parent.mkdir()
            template.write_text(FIXTURE_TEMPLATES[harness], encoding='utf-8')
            if harness == 'codex':
                shutil.copyfile(ROOT / builder.CODEX_UI_REL, directory / 'templates/openai.yaml')
        self.project = Path(self.temp.name) / 'target-project'
        self.project.mkdir()
        (self.root / 'dist').mkdir()
        (self.root / 'dist/README.md').write_text('Human documentation — keep me.\n', encoding='utf-8')

    def config(self, models=None):
        directory = self.project / '.productcoach'
        directory.mkdir(exist_ok=True)
        data = {'schema': 'project_config.v1', 'models': models or {'profile': 'default'}}
        (directory / 'config.yaml').write_text(project_config.dump(data), encoding='utf-8')
        return data

    def cli(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(self.root / 'tools/build_adapters.py'), *args],
                              cwd=cwd or self.project, capture_output=True, text=True, timeout=30)

    def test_old_index_api_and_roster_only_cli(self):
        self.assertEqual(build_adapters.INDEX_REL, 'agents/INDEX.md')
        expected = (ROOT / build_adapters.INDEX_REL).read_text(encoding='utf-8')
        self.assertEqual(build_adapters.render_index(self.root), expected)
        agents, overlays = build_adapters.load_agents(self.root)
        self.assertEqual([a['id'] for a in agents], [f'A{i}' for i in range(1, 9)])
        self.assertTrue(overlays)
        (self.root / build_adapters.INDEX_REL).write_text('stale')
        # No templates/config needed for legacy roster regeneration.
        (self.root / 'adapters/copilot/templates/agent.md.tmpl').unlink()
        result = self.cli('--root', str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / build_adapters.INDEX_REL).read_text(), expected)
        self.assertEqual(list((self.root / 'dist').iterdir()), [self.root / 'dist/README.md'])

    def test_deterministic_complete_build_check_and_manifest(self):
        before = builder.render_build(self.root)
        self.assertEqual(list(before), sorted(before))
        self.assertEqual(before, builder.render_build(self.root))
        self.assertTrue(builder.write_build(self.root, before))
        self.assertEqual(builder.build(self.root, check=True), [])
        self.assertEqual(builder.build(self.root), [])
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/'
            manifest = json.loads(before[prefix + 'manifest.json'])
            self.assertEqual(manifest['schema'], 'adapter_manifest.v1')
            self.assertEqual(manifest['payload_roots'], {'skill': 'skills/product-coach', 'agents': 'agents'})
            self.assertEqual(manifest['installation'], load_adapter(self.root / 'adapters', harness)['capabilities']['installation'])
            self.assertFalse(manifest['model_setup']['permissions_emitted'])
            files = {entry['path']: entry for entry in manifest['files']}
            self.assertEqual(set(files), {p[len(prefix):] for p in before if p.startswith(prefix)} - {'manifest.json'})
            for rel, entry in files.items():
                self.assertEqual(entry['sha256'], builder.digest(before[prefix + rel]))
                self.assertEqual(entry['bytes'], len(before[prefix + rel]))
            for rel, sha in manifest['provenance'].items():
                self.assertEqual(sha, builder.digest((self.root / rel).read_bytes()))
        combined = b''.join(before.values())
        self.assertNotIn(str(self.root).encode(), combined)
        self.assertIn('Human documentation', (self.root / 'dist/README.md').read_text())

    def test_identical_bytes_from_different_source_location(self):
        other = Path(self.temp.name) / 'second-root'
        shutil.copytree(self.root, other)
        self.assertEqual(builder.render_build(self.root), builder.render_build(other))

    def test_delivery_resources_and_helper_in_every_payload_and_provenance(self):
        expected = builder.render_build(self.root)
        resources = ('core/delivery.md', 'core/schemas/review_memory.v1.yaml',
                     'core/schemas/scope_change.v1.yaml', 'tools/delivery.py')
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/'
            manifest = json.loads(expected[prefix + 'manifest.json'])
            files = {entry['path']: entry for entry in manifest['files']}
            for rel in resources:
                with self.subTest(harness=harness, resource=rel):
                    raw = (self.root / rel).read_bytes()
                    payload = 'skills/product-coach/' + rel
                    self.assertEqual(expected[prefix + payload], raw)
                    self.assertEqual(manifest['provenance'][rel], builder.digest(raw))
                    self.assertEqual(files[payload]['sha256'], builder.digest(raw))
            self.assertNotIn(prefix + 'skills/product-coach/tools/conformance.py', expected)

    def test_relocated_delivery_schemas_memory_and_explicit_plan_adoption(self):
        from tools import workflow_rules

        # Owned example only: do not migrate the historical operating stories.
        old = {'story_id': 'S1', 'prd_ref': 'PRD-pack-fixture',
               'requirement_refs': ['FR-1'], 'description': 'Export requested rows',
               'owner_role': 'A5', 'boundaries': ['src/export.py'], 'depends_on': [],
               'parallel_group': 'sequential-S1', 'standards_refs': [],
               'acceptance_criteria': [{'id': 'S1-AC1', 'criterion': 'Rows exported',
                                        'verification': 'test_export'}]}
        adopted = {**old, 'planning_version': 2, 'acceptance_owner': 'A2',
                   'product_value': 'User receives requested rows',
                   'included_behavior': ['Export rows'], 'excluded_behavior': ['Other formats'],
                   'technical_contracts': ['CSV export interface'], 'implementation_steps': ['Export', 'Test'],
                   'escalate_when': ['Format changes'], 'slice_kind': 'vertical',
                   'acceptance_criteria': [{**old['acceptance_criteria'][0],
                                            'requirement_refs': ['FR-1'], 'case': 'Export rows',
                                            'expected': 'CSV contains requested rows'}]}
        adopted['planning_agreement'] = {
            'product_owner': 'A2', 'tech_lead': 'A4', 'po_ref': 'PO:fixture',
            'tl_ref': 'TL:fixture', 'content_ref': workflow_rules.story_content_ref(adopted)}
        plans = []
        for name, story in (('legacy', old), ('adopted', adopted)):
            path = Path(self.temp.name) / f'{name}-plan.json'
            path.write_text(json.dumps({'stories': [story], 'standards_effective': []}))
            plans.append(path)
        expected = builder.render_build(self.root)
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/skills/product-coach/'
            pack = Path(self.temp.name) / f'delivery-pack-{harness}'
            for rel, raw in expected.items():
                if rel.startswith(prefix):
                    output = pack / rel[len(prefix):]
                    output.parent.mkdir(parents=True, exist_ok=True)
                    output.write_bytes(raw)
            commands = [
                ([sys.executable, '-B', '-c',
                  'import workflow_rules as w; r=w.Repo(__import__("pathlib").Path.cwd()); '
                  'assert r.schema("review_memory"); assert r.schema("scope_change"); '
                  'import json,sys; assert w.check_plan(json.load(open(sys.argv[1]))["stories"], repo=r)==[]',
                  str(plans[0])], pack, 0),
            ]
            helper = [sys.executable, '-B', str(pack / 'tools/delivery.py')]
            commands.extend([
                (helper + ['memory', '--root', str(self.project), '--work-id', 'PRD-pack-fixture'], self.project, 0),
                (helper + ['plan', '--root', str(self.project), '--input', str(plans[0]), '--legacy'], self.project, 0),
                (helper + ['plan', '--root', str(self.project), '--input', str(plans[0])], self.project, 1),
                (helper + ['plan', '--root', str(self.project), '--input', str(plans[1])], self.project, 0),
            ])
            for command, cwd, status in commands:
                with self.subTest(harness=harness, command=command):
                    result = subprocess.run(command, cwd=cwd, env={
                        **env, 'PYTHONPATH': str(pack / 'tools')},
                        capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                    if 'memory' in command:
                        self.assertEqual(json.loads(result.stdout)['revision'], 0)
                    if status == 1:
                        self.assertIn('planning_version=2', result.stdout)
            self.assertEqual(list(self.project.iterdir()), [])
            self.assertFalse((pack / '.productcoach').exists())

    def test_delivery_inputs_participate_in_fresh_drift(self):
        builder.build(self.root)
        for rel in ('core/delivery.md', 'core/schemas/review_memory.v1.yaml',
                    'core/schemas/scope_change.v1.yaml', 'tools/delivery.py'):
            with self.subTest(source=rel):
                path = self.root / rel
                original = path.read_bytes()
                path.write_bytes(original + b'\n# Owned drift sentinel.\n')
                drift = builder.build(self.root, check=True)
                for harness in resolve_models.HARNESSES:
                    self.assertIn(f'changed: dist/{harness}/skills/product-coach/{rel}', drift)
                    self.assertIn(f'changed: dist/{harness}/manifest.json', drift)
                path.write_bytes(original)
        self.assertEqual(builder.build(self.root, check=True), [])

    def test_delivery_inventory_fails_closed_and_preserves_private_files(self):
        builder.build(self.root)
        before = {p: p.read_bytes() for p in (self.root / 'dist').rglob('*') if p.is_file()}
        for rel in ('core/schemas/private-review.v1.yaml', 'core/review-state.json',
                    'skills/implement-story/credentials.yaml'):
            path = self.root / rel
            path.write_text('owned_nonsecret_sentinel: preserve\n')
            with self.subTest(private=rel), self.assertRaisesRegex(
                    builder.AdapterBuildError, 'undeclared canonical resource'):
                builder.build(self.root)
            self.assertEqual(path.read_text(), 'owned_nonsecret_sentinel: preserve\n')
            path.unlink()
        for rel in ('core/delivery.md', 'core/schemas/review_memory.v1.yaml',
                    'core/schemas/scope_change.v1.yaml', 'tools/delivery.py'):
            path = self.root / rel
            raw = path.read_bytes()
            path.unlink()
            with self.subTest(missing=rel), self.assertRaises(builder.AdapterBuildError):
                builder.build(self.root)
            path.symlink_to(self.root / 'core/principles.md')
            with self.subTest(symlink=rel), self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
                builder.build(self.root)
            path.unlink()
            for invalid, message in ((b'\xff', 'UTF-8'), (b'x' * 2_000_001, 'budget')):
                path.write_bytes(invalid)
                with self.subTest(invalid=rel, message=message), self.assertRaisesRegex(
                        builder.AdapterBuildError, message):
                    builder.build(self.root)
            path.write_bytes(raw)
        self.assertEqual(before, {p: p.read_bytes() for p in (self.root / 'dist').rglob('*') if p.is_file()})

    def test_generated_index_never_defines_models_and_one_repair_converges(self):
        self.config()
        index = self.root / build_adapters.INDEX_REL
        agents, registry = build_adapters.load_agents(self.root)
        canonical_rows = {a['id'] for a in agents}
        canonical_rows.update(f'{base}:{name}' for name in registry['overlays']
                              for base in registry[f'{name}_base_actors'])
        for project in (None, self.project):
            clean = builder.render_build(self.root, project=project)
            for generated_id in (None, 'A9', 'A8'):
                with self.subTest(project=project, generated_id=generated_id):
                    if generated_id is None:
                        index.unlink(missing_ok=True)
                    else:
                        index.write_text(f'---\nkind: agent\nid: {generated_id}\nmodel_tier: fast\n---\n')
                    self.assertEqual(builder.render_build(self.root, project=project), clean)
                    for harness in resolve_models.HARNESSES:
                        rows = json.loads(clean[f'dist/{harness}/manifest.json'])['models']
                        self.assertEqual({row['agent'] for row in rows}, canonical_rows)
                    self.assertTrue(builder.build(self.root, project=project))
                    self.assertEqual(builder.build(self.root, project=project, check=True), [])
                    self.assertEqual(index.read_bytes(), clean[build_adapters.INDEX_REL])

    def test_original_model_and_role_changes_propagate_to_every_consumer(self):
        self.config()
        path = self.root / 'agents/software-engineer.md'
        path.write_text(path.read_text().replace('model_tier: balanced', 'model_tier: fast')
                        .replace('display_name: Software Engineer', 'display_name: Changed Engineer'))
        expected = builder.render_build(self.root, project=self.project)
        self.assertIn(b'Changed Engineer', expected[build_adapters.INDEX_REL])
        for harness in resolve_models.HARNESSES:
            row = next(r for r in json.loads(expected[f'dist/{harness}/manifest.json'])['models']
                       if r['agent'] == 'A5')
            self.assertEqual(row['tier'], 'fast')
            extension = load_adapter(self.root / 'adapters', harness)['capabilities']['installation']['agent_extension']
            self.assertIn(row['model'].encode(), expected[f'dist/{harness}/agents/software-engineer{extension}'])
        builder.build(self.root, project=self.project)
        self.assertEqual(builder.build(self.root, project=self.project, check=True), [])

    def test_preloaded_roster_is_reused_for_index_models_and_validation(self):
        self.config()
        original = builder.read_source
        role = self.root / 'agents/software-engineer.md'

        def read_then_change(root, rel):
            raw = original(root, rel)
            if rel == 'agents/software-engineer.md':
                role.write_text(role.read_text().replace('model_tier: balanced', 'model_tier: fast'))
            return raw

        with patch.object(builder, 'read_source', side_effect=read_then_change):
            expected = builder.render_build(self.root, project=self.project)
        self.assertIn(b'`balanced`', expected[build_adapters.INDEX_REL])
        for harness in resolve_models.HARNESSES:
            rows = json.loads(expected[f'dist/{harness}/manifest.json'])['models']
            self.assertEqual(next(r['tier'] for r in rows if r['agent'] == 'A5'), 'balanced')
            self.assertIn(b'model_tier: balanced',
                          expected[f'dist/{harness}/skills/product-coach/agents/software-engineer.md'])

    def test_complete_reference_targets_preserved_in_helper_and_all_payloads(self):
        targets = [
            'https://example.invalid/a;skills/review-code/SKILL.md',
            'https://example.invalid/(skills/review-code/SKILL.md)',
            'skills/review-code/SKILL.md.backup', 'skills/review-code/SKILL.md/old',
            'skills/review-code/SKILL.md.backup#purpose', 'skills/review-code/SKILL.md/old#purpose',
            'https://example.invalid/a,skills/review-code/SKILL.md',
            'ftp://example.invalid/(skills/review-code/SKILL.md)',
            'mailto:skills/review-code/SKILL.md', 'prefix;skills/review-code/SKILL.md',
            'skills/review-code/SKILL.md?old=1',
        ]
        text = '\n'.join(f'[Unchanged]({target})\n`{target}`\n[ref{i}]: {target}'
                         for i, target in enumerate(targets))
        self.assertEqual(builder.rewrite_refs(text, 'skills/implement-story/SKILL.md'), text)
        source = self.root / 'skills/implement-story/SKILL.md'
        source.write_text(source.read_text() + '\n' + text + '\n')
        expected = builder.render_build(self.root)
        for harness in resolve_models.HARNESSES:
            self.assertIn(text.encode(), expected[
                f'dist/{harness}/skills/product-coach/skills/implement-story/instructions.md'])
        for wrapper in ('({})', '[{}]', '`{}`', '{}.', '{},', '{};'):
            value = wrapper.format('skills/review-code/SKILL.md#purpose')
            self.assertEqual(builder.rewrite_refs(value),
                             wrapper.format('skills/review-code/instructions.md#purpose'))

    def test_destination_scanner_matrix_helper_payloads_and_materialized_targets(self):
        # Deterministic cross-product, not a set of one-character regex patches.
        targets = [
            ('SKILL.md#procedure', 'instructions.md#procedure'),
            ('../review-code/SKILL.md#purpose', '../review-code/instructions.md#purpose'),
            ('../record-telemetry/SKILL.md', '../record-telemetry/instructions.md'),
            ('../../SKILL.md#load-order', '../../SKILL.md#load-order'),
            ('../review-code/SKILL.md.backup', '../review-code/SKILL.md.backup'),
            ('../review-code/SKILL.md/old', '../review-code/SKILL.md/old'),
        ]
        # All non-parenthesis RFC3986 subdelimiters, plus balanced parentheses,
        # percent encoding, authority brackets, query and fragment boundaries.
        uris = [f'https://example.invalid/a{char}skills/review-code/SKILL.md'
                for char in "!$&'*+,;="]
        uris += [
            'https://example.invalid/(skills/review-code/SKILL.md)',
            'https://example.invalid/a%27skills/review-code/SKILL.md',
            'https://[::1]/a@skills/review-code/SKILL.md',
            'https://example.invalid/?q=skills/review-code/SKILL.md',
            'https://example.invalid/#skills/review-code/SKILL.md',
            'ftp://example.invalid/a\'skills/review-code/SKILL.md',
            'mailto:owned+skills/review-code/SKILL.md',
        ]
        targets += [(uri, uri) for uri in uris]
        forms = [
            '[Target]({})', '[Target](<{}> "Title")', "[Target]({} 'Title')",
            '[Target]({} (Title))', '([Target]({}))', '**[Target]({})**',
            '_[Target]({})_', '[ref]: {}', '[ref]: <{}> "Title"',
        ]
        cases = [(form.format(old), form.format(new))
                 for old, new in targets for form in forms]
        # Every target is independently recognized on BOTH sides of neighboring
        # links, including mixed external/internal pairs and no separator.
        for old, new in targets:
            for separator in ('', ';', ',', '**'):
                cases.append((f'[Self](SKILL.md){separator}[Other]({old})',
                              f'[Self](instructions.md){separator}[Other]({new})'))
                cases.append((f'[Other]({old}){separator}[Sibling](../review-code/SKILL.md)',
                              f'[Other]({new}){separator}[Sibling](../review-code/instructions.md)'))
        # Parentheses need balancing in plain Markdown destinations, but not in
        # RFC3986 bare/angle URI spans. No fallback may restart inside either.
        for char in '()':
            uri = f'https://example.invalid/a{char}skills/review-code/SKILL.md'
            for form in ('{}', '<{}>', '[External](<{}>)', '[external]: {}', '[external]: <{}>'):
                cases.append((form.format(uri), form.format(uri)))
        cases.append(('[https://example.invalid](../review-code/SKILL.md)',
                      '[https://example.invalid](../review-code/instructions.md)'))
        for original, wanted in cases:
            with self.subTest(text=original):
                self.assertEqual(builder.rewrite_refs(original, 'skills/implement-story/SKILL.md'), wanted)
        source = self.root / 'skills/implement-story/SKILL.md'
        marker = '\n\nCYCLE4_REFERENCE_MATRIX\n\n'
        source.write_bytes(source.read_bytes() + (marker + '\n\n'.join(old for old, _ in cases) + '\n').encode())
        expected = builder.render_build(self.root)
        import re
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/skills/product-coach/'
            relocated = Path(self.temp.name) / f'reference-pack-{harness}'
            for rel, raw in expected.items():
                if rel.startswith(prefix):
                    file = relocated / rel[len(prefix):]
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_bytes(raw)
            dest = relocated / 'skills/implement-story/instructions.md'
            actual = dest.read_text().split(marker, 1)[1]
            self.assertEqual(actual, '\n\n'.join(wanted for _, wanted in cases) + '\n')
            # Inspect actual emitted destinations, not merely the wanted strings.
            found = re.findall(r'\]\(<?([^\s)>]+)', actual)
            found += re.findall(r'^\[ref\]: <?([^\s>]+)', actual, re.M)
            for target in set(found):
                if ':' in target or target in ('../review-code/SKILL.md.backup', '../review-code/SKILL.md/old'):
                    continue  # Explicitly external or undeclared preservation cases.
                self.assertTrue((dest.parent / target.split('#')[0]).is_file(), (harness, target))

    def test_standalone_uri_protection_history_titles_and_newline_fidelity(self):
        uri = "https://example.invalid/a'skills/review-code/SKILL.md"
        unchanged = [
            uri, f'[External]({uri})', f'[external]: {uri}', f'`{uri}`',
            f"'{uri}'", f'({uri})', f'<{uri}>',
            "prefix'skills/review-code/SKILL.md",
            'skills/review-code/SKILL.md.backup', 'skills/review-code/SKILL.md/old',
            'SKILL.md', 'internal-skills/implementar-prd/SKILL.md',
        ]
        for text in unchanged:
            self.assertEqual(builder.rewrite_refs(text, 'skills/implement-story/SKILL.md'), text)
        title = '[Self](SKILL.md "Keep skills/review-code/SKILL.md unchanged")'
        self.assertEqual(builder.rewrite_refs(title, 'skills/implement-story/SKILL.md'),
                         '[Self](instructions.md "Keep skills/review-code/SKILL.md unchanged")')
        old = ("migrated_from:\r\n  - skills/review-code/SKILL.md\r\n"
               "\r\n# Text\r\n'../review-code/SKILL.md' `skills/review-code/SKILL.md#purpose`\r\n"
               "skills/<slug>/SKILL.md\n[Self](SKILL.md)")
        wanted = ("migrated_from:\r\n  - skills/review-code/SKILL.md\r\n"
                  "\r\n# Text\r\n'../review-code/instructions.md' `skills/review-code/instructions.md#purpose`\r\n"
                  "skills/<slug>/instructions.md\n[Self](instructions.md)")
        self.assertEqual(builder.rewrite_refs(old, 'skills/implement-story/SKILL.md'), wanted)

    def test_all_staging_precedes_publication_and_failure_preserves_outputs(self):
        builder.build(self.root)
        before = {p.relative_to(self.root).as_posix(): p.read_bytes()
                  for p in self.root.rglob('*') if p.is_file()}
        expected = builder.render_build(self.root)
        for rel in expected:
            expected[rel] += b'\n'
        count = 0
        fsync = os.fsync

        def fail_late(fd):
            nonlocal count
            count += 1
            if count == len(expected):
                raise OSError('owned late preparation failure')
            return fsync(fd)

        with patch.object(builder.os, 'fsync', side_effect=fail_late):
            with self.assertRaisesRegex(OSError, 'late preparation failure'):
                builder.write_build(self.root, expected)
        self.assertEqual(before, {p.relative_to(self.root).as_posix(): p.read_bytes()
                                  for p in self.root.rglob('*') if p.is_file()})
        self.assertEqual(list(self.root.glob('.adapter-build-*')), [])
        replace = Path.replace
        replaced = []

        def observe(temp, dest):
            staged = list(temp.parent.iterdir())
            self.assertEqual(len(staged), len(expected) - len(replaced))
            replaced.append(dest)
            return replace(temp, dest)

        with patch.object(Path, 'replace', observe):
            self.assertEqual(builder.write_build(self.root, expected), sorted(expected))
        self.assertEqual(builder.check_build(self.root, expected), [])

    def test_interrupted_publication_is_reported_and_fresh_check_repairs(self):
        expected = builder.render_build(self.root)
        replace = Path.replace
        calls = 0

        def fail_second(temp, dest):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError('owned publication interruption')
            return replace(temp, dest)

        with patch.object(Path, 'replace', fail_second):
            with self.assertRaisesRegex(builder.AdapterBuildError, 'Publication interrupted after 1 known files'):
                builder.write_build(self.root, expected)
        self.assertTrue(builder.build(self.root, check=True))
        builder.build(self.root)
        self.assertEqual(builder.build(self.root, check=True), [])
        self.assertEqual(list(self.root.glob('.adapter-build-*')), [])

    def test_prepared_byte_validation_failure_never_publishes(self):
        builder.build(self.root)
        expected = builder.render_build(self.root)
        expected[build_adapters.INDEX_REL] += b'\n'
        expected['dist/BUILD.json'] += b'\n'
        old = {rel: (self.root / rel).read_bytes() for rel in expected}

        def corrupt(fd):
            os.lseek(fd, 0, os.SEEK_SET)
            os.write(fd, b'!')

        with patch.object(builder.os, 'fsync', side_effect=corrupt):
            with self.assertRaisesRegex(builder.AdapterBuildError, 'prepared output byte validation failed'):
                builder.write_build(self.root, expected)
        self.assertEqual(old, {rel: (self.root / rel).read_bytes() for rel in expected})
        self.assertEqual(list(self.root.glob('.adapter-build-*')), [])

    def test_each_harness_selection_and_native_format(self):
        for harness in resolve_models.HARNESSES:
            with self.subTest(harness=harness):
                expected = builder.render_build(self.root, harness)
                cap = load_adapter(self.root / 'adapters', harness)['capabilities']
                for other in set(resolve_models.HARNESSES) - {harness}:
                    self.assertFalse(any(p.startswith(f'dist/{other}/') for p in expected))
                native_paths = [p for p in expected if p.startswith(f'dist/{harness}/agents/')]
                self.assertEqual(len(native_paths), 8)
                for path in native_paths:
                    self.assertTrue(path.endswith(cap['installation']['agent_extension']))
                    text = expected[path].decode('utf-8')
                    fields = tomllib.loads(text) if harness == 'codex' else native_fields(text)
                    self.assertEqual(set(fields), set(cap['native_agent']['fields']))
                    self.assertIn('ProductCoach root', text)
                    self.assertNotIn('permission =', text)
                    self.assertNotIn('tools:', text)
                primary = expected[f'dist/{harness}/agents/product-coach{cap["installation"]["agent_extension"]}'].decode()
                self.assertIn('Load the public product-coach skill', primary)
                self.assertIn('context pack', primary)

    def test_sole_discoverable_skill_all_refs_and_private_support(self):
        expected = builder.render_build(self.root)
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/skills/product-coach/'
            public = [p for p in expected if p.startswith(f'dist/{harness}/') and p.endswith('/SKILL.md')]
            self.assertEqual(public, [prefix + 'SKILL.md'])
            for rel in ('agents/overlays.md', 'agents/INDEX.md', 'workflows/README.md',
                        'core/models.md', 'core/schemas/project_config.v1.yaml', 'standards/README.md',
                        'skills/review-ui-ux/references/ui-review-playbook.md'):
                self.assertIn(prefix + rel, expected)
            helpers = {p[len(prefix + 'tools/'):] for p in expected if p.startswith(prefix + 'tools/')}
            self.assertEqual(helpers, set(builder.RUNTIME_TOOLS))
            for name in resolve_models.HARNESSES:
                self.assertIn(prefix + f'adapters/{name}/models.yaml', expected)
            for p, raw in expected.items():
                if p.startswith(prefix):
                    self.assertNotIn('/.productcoach/', p)
                    self.assertNotIn('/docs/', p)
                    self.assertNotIn('/tests/', p)
            self.assertIn(b'skills/<slug>/instructions.md', expected[prefix + 'SKILL.md'])
            self.assertIn(b'../skills/implement-story/instructions.md', expected[prefix + 'agents/INDEX.md'])
        self.assertEqual(build_adapters.render_index(self.root), (ROOT / 'agents/INDEX.md').read_text())

    def test_registers_include_all_evidence_fallbacks_and_security(self):
        expected = builder.render_build(self.root, 'copilot')
        caps = expected['dist/CAPABILITIES.md'].decode()
        limits = expected['dist/LIMITATIONS.md'].decode()
        for harness in resolve_models.HARNESSES:
            adapter = load_adapter(self.root / 'adapters', harness)
            for dimension, cell in adapter['capabilities']['capabilities'].items():
                self.assertIn(f'### {dimension} — {cell["status"]}', caps)
                self.assertIn(cell['summary'], caps)
                for evidence in cell['evidence'].values():
                    for value in evidence.values():
                        self.assertIn(value, caps)
                for value in cell.get('limitation', {}).values():
                    self.assertIn(value, caps)
                    self.assertIn(value, limits)
                for value in cell.get('security', {}).values():
                    self.assertIn(value, caps)
                    self.assertIn(value, limits)

    def test_missing_changed_extra_payload_and_root_drift(self):
        expected = builder.render_build(self.root)
        builder.write_build(self.root, expected)
        removed = 'dist/copilot/skills/product-coach/core/models.md'
        changed = 'dist/codex/agents/code-reviewer.toml'
        extra = 'dist/opencode/skills/product-coach/user-note.md'
        (self.root / removed).unlink()
        (self.root / changed).write_text('modified')
        (self.root / extra).write_text('user owned')
        (self.root / 'dist/CAPABILITIES.md').write_text('modified register')
        (self.root / 'agents/INDEX.md').write_text('modified roster')
        drift = builder.build(self.root, check=True)
        for value in (f'missing: {removed}', f'changed: {changed}', f'extra: {extra}',
                      'changed: dist/CAPABILITIES.md', 'changed: agents/INDEX.md'):
            self.assertIn(value, drift)
        with self.assertRaisesRegex(builder.AdapterBuildError, 'Unexpected files preserved'):
            builder.build(self.root)
        self.assertEqual((self.root / extra).read_text(), 'user owned')
        self.assertFalse((self.root / removed).exists())  # Failed whole preflight, no partial repair.

    def test_fresh_render_not_stored_manifest_or_index(self):
        builder.build(self.root)
        source = self.root / 'core/principles.md'
        source.write_text(source.read_text() + '\nCanonical revision.\n')
        # Forging a self-consistent stored manifest cannot mask canonical changes.
        payload = self.root / 'dist/copilot/skills/product-coach/core/principles.md'
        payload.write_text('forged')
        manifest_path = self.root / 'dist/copilot/manifest.json'
        manifest = json.loads(manifest_path.read_text())
        for entry in manifest['files']:
            if entry['path'] == 'skills/product-coach/core/principles.md':
                entry['sha256'] = builder.digest(payload.read_bytes())
        manifest_path.write_bytes(builder.json_bytes(manifest))
        drift = builder.build(self.root, check=True)
        self.assertIn('changed: dist/copilot/manifest.json', drift)
        self.assertIn('changed: dist/copilot/skills/product-coach/core/principles.md', drift)

    def test_harness_exclusion_and_project_context_drift(self):
        builder.build(self.root)
        drift = builder.build(self.root, 'copilot', check=True)
        self.assertTrue(any(x.startswith('extra: dist/codex/') for x in drift))
        self.assertIn('changed: dist/BUILD.json', drift)
        self.config()
        self.assertIn('changed: dist/BUILD.json', builder.build(self.root, project=self.project, check=True))
        builder.build(self.root, project=self.project)
        self.assertEqual(builder.build(self.root, project=self.project, check=True), [])
        second = Path(self.temp.name) / 'another-project'
        shutil.copytree(self.project, second)
        self.assertIn('changed: dist/BUILD.json', builder.build(self.root, project=second, check=True))
        self.assertIn('changed: dist/BUILD.json', builder.build(self.root, check=True))

    def test_all_effective_model_override_paths_and_overlay(self):
        models = {'profile': 'default', 'tiers': {'balanced': {'opencode': 'github-copilot/gpt-6-luna#high'}},
                  'agents': {'A5': {'tier': 'fast'}, 'A8': {'model': {'opencode': 'github-copilot/gpt-6.1-sol#medium'}},
                             'proposer_engineer': {'tier': 'fast'}}}
        self.config(models)
        before = (self.project / '.productcoach/config.yaml').read_bytes()
        expected = builder.render_build(self.root, project=self.project)
        manifest = json.loads(expected['dist/opencode/manifest.json'])
        rows = {r['agent']: r for r in manifest['models']}
        self.assertEqual(rows['A5']['tier_source'], 'project_tier')
        self.assertEqual(rows['A5']['model'], 'github-copilot/gpt-6-luna#high')
        self.assertEqual(rows['A8']['source'], 'project_model')
        self.assertEqual(rows['A8']['model'], 'github-copilot/gpt-6.1-sol#medium')
        self.assertTrue(any(r['source'] == 'project_tier_remap' for r in rows.values()))
        self.assertTrue(any(r['source'] == 'adapter_mapping' for r in rows.values()))
        self.assertTrue(any(r['tier_source'] == 'overlay_inherited' for r in rows.values()))
        self.assertTrue(any(r['tier_source'] == 'project_tier' for k, r in rows.items() if ':proposer_engineer' in k))
        for agent in ('A5', 'A8'):
            slug = next(a['slug'] for a in build_adapters.load_agents(self.root)[0] if a['id'] == agent)
            fields = native_fields(expected[f'dist/opencode/agents/{slug}.md'].decode())
            self.assertEqual(fields['model'], rows[agent]['model'])
        self.assertEqual(before, (self.project / '.productcoach/config.yaml').read_bytes())
        default = builder.render_build(self.root)
        a5 = native_fields(default['dist/opencode/agents/software-engineer.md'].decode())
        self.assertEqual(a5['model'], 'github-copilot/gpt-6.1-sol#medium')

    def test_missing_and_invalid_project_config_fail_without_writes(self):
        with self.assertRaisesRegex(builder.AdapterBuildError, 'required source missing'):
            builder.build(self.root, project=self.project)
        for models in ({'agents': {'A5': {'tier': 'unknown'}}},
                       {'tiers': {'balanced': {'opencode': 'unlisted/model'}}},
                       {'agents': {'not-a-role': {'tier': 'fast'}}}):
            with self.subTest(models=models):
                self.config(models)
                with self.assertRaisesRegex(builder.AdapterBuildError, 'project configuration invalid'):
                    builder.build(self.root, project=self.project)
        (self.project / '.productcoach/config.yaml').write_text('schema: [broken')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'project configuration invalid'):
            builder.build(self.root, project=self.project)
        self.assertEqual(list((self.root / 'dist').iterdir()), [self.root / 'dist/README.md'])

    def test_unready_selected_or_unselected_data_blocks_build(self):
        for rel in ('adapters/copilot/capabilities.yaml', 'adapters/codex/models.yaml'):
            path = self.root / rel
            original = path.read_text()
            if rel.endswith('capabilities.yaml'):
                altered = original.replace('status: supported', 'status: unverified', 1)
            else:
                altered = original.replace('status: verified', 'status: unverified', 1)
            path.write_text(altered)
            with self.assertRaises(AdapterDataError):
                builder.build(self.root, 'opencode')
            with self.assertRaises(AdapterDataError):
                builder.render_registers(self.root)
            path.write_text(original)
        self.assertEqual(list((self.root / 'dist').iterdir()), [self.root / 'dist/README.md'])

    def test_standalone_register_api_and_direct_renderer_gate(self):
        registers = builder.render_registers(self.root)
        expected = builder.render_build(self.root)
        self.assertEqual(registers, {key: expected[key] for key in registers})
        builder.write_build(self.root, registers)
        self.assertEqual(builder.check_build(self.root, builder.render_registers(self.root)), [])
        path = self.root / 'adapters/opencode/models.yaml'
        adapter = load_adapter(self.root / 'adapters', 'opencode')
        agent = build_adapters.load_agents(self.root)[0][0]
        model = resolve_models.resolve_all(self.root, None, self.root / 'adapters', ['opencode'])[0]
        path.write_text(path.read_text().replace('status: verified', 'status: unverified', 1))
        with self.assertRaises(AdapterDataError):
            builder.render_agent(self.root, agent, model, adapter)

    def test_overlay_concrete_and_tier_plus_concrete_precedence(self):
        concrete = 'github-copilot/gpt-6.1-sol#medium'
        models = {'profile': 'owned-test-profile',
                  'tiers': {'fast': {'opencode': 'github-copilot/gpt-6-luna#high'}},
                  'agents': {'A5': {'tier': 'fast', 'model': {'opencode': concrete}},
                             'proposer_engineer': {'tier': 'fast', 'model': {'opencode': concrete}}}}
        self.config(models)
        expected = builder.render_build(self.root, project=self.project)
        rows = json.loads(expected['dist/opencode/manifest.json'])['models']
        for row in rows:
            if row['agent'] == 'A5' or row['agent'].endswith(':proposer_engineer'):
                self.assertEqual(row['model'], concrete)
                self.assertEqual(row['source'], 'project_model')
                self.assertEqual(row['tier'], 'fast')
                self.assertEqual(row['profile'], 'owned-test-profile')

    def test_root_register_extra_missing_and_manifest_missing(self):
        builder.build(self.root)
        (self.root / 'dist/LIMITATIONS.md').unlink()
        (self.root / 'dist/opencode/manifest.json').unlink()
        (self.root / 'dist/owned-extra.txt').write_text('preserve extra root file')
        drift = builder.build(self.root, check=True)
        self.assertIn('missing: dist/LIMITATIONS.md', drift)
        self.assertIn('missing: dist/opencode/manifest.json', drift)
        self.assertIn('extra: dist/owned-extra.txt', drift)

    def test_missing_template_and_bad_substitution_and_grants(self):
        path = self.root / 'adapters/copilot/templates/agent.md.tmpl'
        path.unlink()
        with self.assertRaisesRegex(builder.AdapterBuildError, 'templates/agent.md.tmpl: required source missing'):
            builder.build(self.root)
        for text in ('---\n$unknown\n---\n$body\n', '---\n$header\ntools: [all]\n---\n$body\n', '$header\n'):
            path.write_text(text)
            with self.assertRaisesRegex(builder.AdapterBuildError, 'invalid header/body template'):
                builder.build(self.root)
        self.assertEqual(list((self.root / 'dist').iterdir()), [self.root / 'dist/README.md'])

    def test_native_string_escaping_and_template_toml_grants(self):
        agent = dict(build_adapters.load_agents(self.root)[0][0])
        agent.update(display_name='Coach "quoted" \\ path', mission="It's a 'quoted' description: # Unicode é")
        for harness in resolve_models.HARNESSES:
            adapter = load_adapter(self.root / 'adapters', harness)
            model = resolve_models.resolve_all(self.root, None, self.root / 'adapters', [harness])[0]
            rel, raw = builder.render_agent(self.root, agent, model, adapter)
            text = raw.decode()
            fields = tomllib.loads(text) if harness == 'codex' else native_fields(text)
            self.assertEqual(fields['description'], agent['mission'])
            if 'name' in fields:
                self.assertEqual(fields['name'], agent['display_name'])
        template = self.root / 'adapters/codex/templates/agent.toml.tmpl'
        template.write_text('$header\nsandbox_mode = "danger-full-access"\n')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'exactly the validated native fields'):
            builder.build(self.root)

    def test_unsafe_paths_and_collisions_preflight(self):
        for rel in ('../escape', '/absolute', 'dist/../x', 'dist//x', 'dist/./x', 'dist/a\\b', 'dist/a\n'):
            with self.subTest(rel=rel), self.assertRaises(builder.AdapterBuildError):
                builder.safe_path(self.root, rel)
        for expected in ({'tools/new.py': b'x'}, {'dist/README.md': b'x'},
                         {'dist/X': b'x', 'dist/x': b'x'}, {'dist/a': b'x', 'dist/a/b': b'x'},
                         {'dist/A/child': b'x', 'dist/a': b'x'},
                         {'dist/A/x': b'x', 'dist/a/y': b'y'}):
            with self.assertRaises(builder.AdapterBuildError):
                builder.write_build(self.root, expected)
        (self.root / 'dist/copilot').write_text('user file')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'parent collides'):
            builder.build(self.root)
        self.assertEqual((self.root / 'dist/copilot').read_text(), 'user file')
        self.assertFalse((self.root / 'dist/BUILD.json').exists())

    def test_symlink_source_template_output_and_config_fail_closed(self):
        outside = Path(self.temp.name) / 'outside'
        outside.write_text('external bytes')
        alias = Path(self.temp.name) / 'root-link'
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(builder.AdapterBuildError, 'non-symlink'):
            builder.render_registers(alias)
        self.assertEqual(self.cli('--root', str(alias)).returncode, 1)
        for rel in ('core/principles.md', 'adapters/copilot/models.yaml',
                    'adapters/copilot/templates/agent.md.tmpl'):
            path = self.root / rel
            original = path.read_bytes()
            path.unlink()
            path.symlink_to(outside)
            with self.subTest(rel=rel), self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
                builder.build(self.root)
            path.unlink()
            path.write_bytes(original)
        output = self.root / 'dist/copilot'
        output.symlink_to(self.project, target_is_directory=True)
        with self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
            builder.build(self.root)
        output.unlink()
        dangling = self.root / 'core/dangling'
        dangling.symlink_to(self.root / 'does-not-exist')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
            builder.build(self.root)
        dangling.unlink()
        self.config()
        config = self.project / '.productcoach/config.yaml'
        config.unlink()
        config.symlink_to(outside)
        with self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
            builder.build(self.root, project=self.project)
        self.assertEqual(outside.read_text(), 'external bytes')

    def test_private_name_collision_and_nonruntime_artifacts(self):
        (self.root / 'skills/implement-story/instructions.md').write_text('user collision')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'undeclared canonical resource'):
            builder.build(self.root)
        (self.root / 'skills/implement-story/instructions.md').unlink()
        (self.root / 'core/.env').write_text('not a secret; forbidden fixture')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'unexpected private source'):
            builder.build(self.root)
        (self.root / 'core/.env').unlink()
        (self.root / 'core/SKILL.md').write_text('not an authorized entry')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'undeclared canonical resource'):
            builder.build(self.root)

    def test_valid_project_standards_spellings_public_build_and_cli(self):
        directory = self.project / project_config.DEFAULT_STANDARDS_PATH
        directory.mkdir(parents=True)
        for spelling in ('docs/engineering/standards/', './docs/engineering/standards',
                         './docs/engineering/standards/', 'docs//engineering/standards'):
            with self.subTest(path=spelling):
                data = self.config()
                data['standards'] = {'path': spelling, 'inherit_defaults': True}
                config = self.project / project_config.CONFIG_REL
                config.write_text(project_config.dump(data))
                original = config.read_bytes()
                self.assertTrue(project_config.validate(self.project, project_config.Context(self.root))['valid'])
                builder.build(self.root, project=self.project)
                self.assertEqual(builder.build(self.root, project=self.project, check=True), [])
                result = self.cli('build', '--root', str(self.root), '--project', str(self.project), '--check')
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                self.assertEqual(config.read_bytes(), original)
        # A missing omitted/default directory is legal, explicit missing is not.
        directory.rmdir()
        self.config()
        builder.render_build(self.root, project=self.project)
        data['standards'] = {'path': './docs/engineering/standards/'}
        config.write_text(project_config.dump(data))
        with self.assertRaisesRegex(builder.AdapterBuildError, 'does not exist'):
            builder.render_build(self.root, project=self.project)
        # Directory names retain canonical config semantics, not output-name rules.
        unicode_directory = self.project / 'owned standards é'
        unicode_directory.mkdir()
        data['standards'] = {'path': './owned standards é/'}
        config.write_text(project_config.dump(data))
        builder.render_build(self.root, project=self.project)

    def test_effective_standards_sources_fenced_before_canonical_validator(self):
        directory = self.project / project_config.DEFAULT_STANDARDS_PATH
        directory.parent.mkdir(parents=True)
        outside = Path(self.temp.name) / 'outside-standards'
        outside.mkdir()
        external = outside / 'owned.md'
        external.write_bytes((self.root / 'standards/architecture.md').read_bytes())
        for explicit in (False, True):
            with self.subTest(explicit=explicit):
                data = self.config()
                if explicit:
                    data['standards'] = {'path': './docs/engineering/standards/'}
                    (self.project / project_config.CONFIG_REL).write_text(project_config.dump(data))
                directory.symlink_to(outside, target_is_directory=True)
                with patch.object(project_config, 'validate', side_effect=AssertionError('validator must not run')):
                    with self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
                        builder.build(self.root, project=self.project)
                directory.unlink()
                directory.mkdir()
                file = directory / 'owned.md'
                file.symlink_to(external)
                with patch.object(project_config, 'validate', side_effect=AssertionError('validator must not run')):
                    with self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
                        builder.build(self.root, project=self.project)
                file.unlink()
                for content, message in ((b'\xff', 'UTF-8'), (b'x' * 2_000_001, 'byte budget')):
                    file.write_bytes(content)
                    with patch.object(project_config, 'validate', side_effect=AssertionError('validator must not run')):
                        with self.assertRaisesRegex(builder.AdapterBuildError, message):
                            builder.build(self.root, project=self.project)
                    file.unlink()
                directory.rmdir()
        self.assertEqual(list((self.root / 'dist').iterdir()), [self.root / 'dist/README.md'])
        self.assertEqual(external.read_bytes(), (self.root / 'standards/architecture.md').read_bytes())

    def test_inventory_all_legitimate_assets_and_allowed_extension_sentinels(self):
        expected = builder.render_build(self.root)
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/skills/product-coach/'
            for source, dest in builder.resource_destinations().items():
                self.assertIn(prefix + dest, expected, source)
            for path in (self.root / 'core/schemas').glob('*.yaml'):
                self.assertIn(prefix + path.relative_to(self.root).as_posix(), expected)
            asset = 'skills/review-ui-ux/references/ui-review-playbook.md'
            self.assertEqual(expected[prefix + asset], (self.root / asset).read_bytes())
        for rel in ('core/tests/owned-fixture.yaml', 'skills/implement-story/references/project-state.yaml',
                    'standards/credentials.yaml', 'core/owned-note.md', 'skills/normalize-input/user-instructions.md'):
            with self.subTest(path=rel):
                path = self.root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('owned_nonsecret_sentinel: preserve me\n')
                before = path.read_bytes()
                with self.assertRaisesRegex(builder.AdapterBuildError, 'undeclared canonical resource'):
                    builder.build(self.root)
                self.assertEqual(path.read_bytes(), before)
                self.assertFalse((self.root / 'dist/BUILD.json').exists())
                path.unlink()
        required = self.root / 'skills/review-ui-ux/references/ui-review-playbook.md'
        required.unlink()
        with self.assertRaisesRegex(builder.AdapterBuildError, 'Required declared canonical resources missing'):
            builder.build(self.root)

    def test_source_aware_internal_reference_relocation_and_preservation(self):
        source = self.root / 'skills/implement-story/SKILL.md'
        additions = '''
[Self](SKILL.md) [Self fragment](SKILL.md#procedure)
[Sibling](../review-code/SKILL.md) [Sibling fragment](../review-code/SKILL.md#purpose)
[Root relative](../../skills/review-code/SKILL.md#purpose)
[Public](../../SKILL.md#load-order)
[External](https://example.invalid/skills/review-code/SKILL.md#purpose)
[External query](https://example.invalid/?p=skills/review-code/SKILL.md)
[Generic external](https://example.invalid/skills/<slug>/SKILL.md)
[self-ref]: SKILL.md#purpose
`skills/review-code/SKILL.md#purpose` `../review-code/SKILL.md#purpose`
`internal-skills/implementar-prd/SKILL.md` root entry is `SKILL.md`.
'''
        original = source.read_text()
        source.write_text(original + additions)
        expected = builder.render_build(self.root)
        relocated = Path(self.temp.name) / 'owned-reference-pack'
        prefix = 'dist/opencode/skills/product-coach/'
        for path, raw in expected.items():
            if path.startswith(prefix):
                output = relocated / path[len(prefix):]
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(raw)
        dest = relocated / 'skills/implement-story/instructions.md'
        text = dest.read_text()
        for reference in ('[Self](instructions.md)', '[Self fragment](instructions.md#procedure)',
                          '[Sibling](../review-code/instructions.md)',
                          '[Sibling fragment](../review-code/instructions.md#purpose)',
                          '[self-ref]: instructions.md#purpose'):
            self.assertIn(reference, text)
        for unchanged in ('[Public](../../SKILL.md#load-order)',
                          '[External](https://example.invalid/skills/review-code/SKILL.md#purpose)',
                          '[External query](https://example.invalid/?p=skills/review-code/SKILL.md)',
                          '[Generic external](https://example.invalid/skills/<slug>/SKILL.md)',
                          '`internal-skills/implementar-prd/SKILL.md`', 'root entry is `SKILL.md`.'):
            self.assertIn(unchanged, text)
        # Existing migrated_from provenance is intentionally historical, not loadable.
        self.assertEqual(text.split('---', 2)[1], original.split('---', 2)[1])
        import re
        for target in re.findall(r'\]\(([^)]+)\)', text[len(original):]):
            if not target.startswith('https:'):
                self.assertTrue((dest.parent / target.split('#')[0]).is_file(), target)
        ref_target = re.search(r'^\[self-ref\]: (.*)$', text, re.M)[1].split('#')[0]
        self.assertTrue((dest.parent / ref_target).is_file())
        # One-argument helper remains compatible for root-relative callers.
        self.assertEqual(builder.rewrite_refs('`skills/review-code/SKILL.md#purpose`'),
                         '`skills/review-code/instructions.md#purpose`')
    def test_cli_build_global_build_check_and_dry_run_install(self):
        result = self.cli('--root', str(self.root), 'build', '--harness', 'opencode')
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.cli('build', '--root', str(self.root), '--harness', 'opencode', '--check')
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.cli('--root', str(self.root), '--check', 'build', '--harness', 'opencode')
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.cli('--root', str(self.root), '--check')
        self.assertEqual(result.returncode, 1)  # Full all-harness scope mismatch.
        self.assertIn('DRIFT', result.stdout)
        result = self.cli('install', '--root', str(self.root), '--harness', 'opencode', '--target', str(self.project.resolve()))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('DRY RUN: no files written', result.stdout)
        self.assertIn('CREATE .opencode/skills/product-coach/SKILL.md', result.stdout)
        self.assertEqual(list(self.project.iterdir()), [])
        result = self.cli('install', '--harness', 'opencode', '--target', str(self.project), '--overwrite')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--overwrite requires --apply', result.stderr)

    def test_relocated_runtime_clis_work_from_target_project(self):
        builder.build(self.root, 'opencode')
        relocated = Path(self.temp.name) / 'owned-relocated-pack'
        shutil.copytree(self.root / 'dist/opencode/skills/product-coach', relocated)
        self.config({'profile': 'default', 'agents': {'A5': {'model': {'opencode': 'github-copilot/gpt-6.1-sol#medium'}}}})
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}

        def run(tool, *args):
            return subprocess.run([sys.executable, str(relocated / 'tools' / tool), *args],
                                  cwd=self.project, env=env, capture_output=True, text=True, timeout=30)

        for args in (('validate',), ('entry', 'W1'), ('entry', 'W8')):
            result = run('project_config.py', *args)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = run('resolve_models.py', '--project', str(self.project), '--harness', 'opencode', '--json')
        self.assertEqual(result.returncode, 0, result.stderr)
        a5 = next(r for r in json.loads(result.stdout) if r['agent'] == 'A5')
        self.assertEqual(a5['model'], 'github-copilot/gpt-6.1-sol#medium')
        self.assertEqual(a5['source'], 'project_model')
        result = run('standards.py', 'effective', '--project', str(self.project))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        handoff = {'handoff_id': 'fixture-handoff', 'trace_id': 'fixture-trace', 'work_id': 'PRD-fixture',
                   'from_workflow': 'W5', 'to_workflow': 'W5', 'from_step': 'W5.1', 'to_step': 'W5.2',
                   'sender': 'A5', 'receiver': 'A8', 'payload_refs': ['owned-story.json'],
                   'expected_outputs': ['review'], 'attempt': 1, 'result': 'accepted'}
        instance = self.project / 'owned-handoff.json'
        instance.write_text(json.dumps(handoff))
        result = run('workflow_rules.py', 'validate', 'handoff', str(instance))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        common = {'trace_id': 'fixture-trace', 'work_id': 'PRD-fixture', 'workflow_id': 'W5', 'step_id': 'W5.1',
                  'actor_id': 'A5', 'span_id': 'fixture-span', 'iteration': 1, 'harness': 'opencode',
                  'model_profile': 'default', 'model_tier': 'balanced', 'model_source': 'default',
                  'model_requested': a5['model'], 'model_actual': a5['model'], 'required_mode': 'agent(code)',
                  'execution_mode': 'subagent', 'independence': 'not_required'}
        events = [{**common, 'event_type': 'step_start'},
                  {**common, 'event_type': 'step_end', 'outcome': 'completed', 'token_usage_source': 'unavailable'}]
        result = run('telemetry.py', 'record', '--work-id', 'PRD-fixture', '--event', json.dumps(events))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = run('telemetry.py', 'validate', '--work-id', 'PRD-fixture')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        instance.write_text('{}')
        result = run('workflow_rules.py', 'validate', 'handoff', str(instance))
        self.assertEqual(result.returncode, 1)
        self.assertIn('FAIL', result.stdout)
        self.assertFalse((relocated / '.productcoach').exists())
        self.assertEqual(list(relocated.rglob('SKILL.md')), [relocated / 'SKILL.md'])


if __name__ == '__main__':
    unittest.main()
