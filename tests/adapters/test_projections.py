"""S3 real-template static projections, not native discovery/model conformance."""

import json
import shutil
import tomllib
import unittest

from tests.adapters import test_build as fixtures
from tools import adapter_build as builder
from tools import build_adapters, project_config, resolve_models
from tools.adapter_data import load_adapter

ROOT = fixtures.ROOT


class ProjectionTest(unittest.TestCase):
    config = fixtures.BuildTest.config

    def setUp(self):
        fixtures.BuildTest.setUp(self)
        for harness in resolve_models.HARNESSES:
            source = ROOT / 'adapters' / harness / 'templates'
            for path in source.iterdir():
                if path.is_file():
                    shutil.copyfile(path, self.root / 'adapters' / harness / 'templates' / path.name)

    def fields(self, payload, harness, slug):
        cap = load_adapter(self.root / 'adapters', harness)['capabilities']
        text = payload[f'dist/{harness}/agents/{slug}{cap["installation"]["agent_extension"]}'].decode()
        return tomllib.loads(text) if harness == 'codex' else fixtures.native_fields(text), text

    def test_real_templates_one_entry_eight_roles_and_no_security_fields(self):
        payload = builder.render_build(self.root)
        agents, _ = build_adapters.load_agents(self.root)
        allowed = {
            'copilot': {'name', 'description', 'model', 'include-custom-instructions'},
            'opencode': {'description', 'mode', 'model'},
            'codex': {'name', 'description', 'model', 'developer_instructions'},
        }
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/'
            self.assertEqual(sum(p.startswith(prefix + 'agents/') for p in payload), 8)
            self.assertEqual([p for p in payload if p.startswith(prefix) and p.endswith('/SKILL.md')],
                             [prefix + 'skills/product-coach/SKILL.md'])
            manifest = json.loads(payload[prefix + 'manifest.json'])
            self.assertFalse(manifest['model_setup']['permissions_emitted'])
            rows = {r['agent']: r for r in manifest['models']}
            for agent in agents:
                fields, text = self.fields(payload, harness, agent['slug'])
                self.assertEqual(set(fields), allowed[harness])
                for key, value in fields.items():
                    self.assertIs(type(value), bool if key == 'include-custom-instructions' else str)
                self.assertEqual(fields['model'], rows[agent['id']]['model'])
                self.assertIn('Requested model preference: ' + fields['model'], text)
                self.assertIn('Record requested and actual separately', text)
                self.assertIn('Never change providers or require a model', text)
                if harness == 'opencode':
                    self.assertEqual(fields['mode'], 'primary' if agent['id'] == 'A1' else 'subagent')
                if harness == 'copilot':
                    self.assertIs(fields['include-custom-instructions'], True)
                for forbidden in ('permissions:', 'tools:', 'model-policy:', 'sandbox_mode =',
                                  'model_provider =', '[mcp_servers', 'allowed-tools:'):
                    self.assertNotIn(forbidden, text)

    def test_resolved_root_progressive_canonical_loads_and_installed_context(self):
        payload = builder.render_build(self.root)
        agents, _ = build_adapters.load_agents(self.root)
        canonical_entry = builder.rewrite_refs((ROOT / 'SKILL.md').read_text()).split('\n---\n', 1)[1]
        for harness in resolve_models.HARNESSES:
            prefix = f'dist/{harness}/skills/product-coach/'
            entry = payload[prefix + 'SKILL.md'].decode()
            self.assertTrue(entry.endswith(canonical_entry))  # Canonical process body unchanged.
            self.assertIn('<ProductCoach root>/adapter-context.md', entry)
            self.assertLess(entry.index('adapter-context.md'), entry.index('# Product Coach'))
            self.assertIn('If the loader does not expose that absolute root, stop', entry)
            context = payload[prefix + builder.ADAPTER_CONTEXT_REL].decode()
            self.assertIn('— ' + harness, context)
            self.assertIn('ask:', context)
            self.assertIn('plan:', context)
            self.assertIn('agent(write_scope):', context)
            for token in ('native_ui', 'ask when available', 'plain text (text)', 'required_mode',
                          'mode_switch=switched', 'go-ahead', 'independence=not_achieved',
                          'once per session', 'model_requested', 'model_actual', 'pending events'):
                self.assertIn(token, context)
            for agent in agents:
                _, wrapper = self.fields(payload, harness, agent['slug'])
                self.assertIn(f'<ProductCoach root>/agents/{agent["slug"]}.md and its declared loads', wrapper)
                self.assertIn('<ProductCoach root>/adapter-context.md', wrapper)
                self.assertIn('instructions.md', wrapper)
                if agent['id'] != 'A1':
                    self.assertIn('If missing, stop and escalate', wrapper)
                    self.assertIn('supplied role context pack', wrapper)
                # Private role is a relocation, never an adapter-specific prompt fork.
                original = (self.root / 'agents' / (agent['slug'] + '.md')).read_text()
                self.assertEqual(payload[prefix + f'agents/{agent["slug"]}.md'].decode(),
                                 builder.rewrite_refs(original, f'agents/{agent["slug"]}.md'))
            combined = b''.join(v for p, v in payload.items() if p.startswith(f'dist/{harness}/'))
            for forbidden in (str(ROOT), str(self.root), '.productcoach/local-toolset', 'manage.py'):
                self.assertNotIn(forbidden.encode(), combined)

    def test_context_projects_selected_ready_cells_without_invented_guarantees(self):
        payload = builder.render_build(self.root)
        for harness in resolve_models.HARNESSES:
            adapter = load_adapter(self.root / 'adapters', harness)
            context = payload[f'dist/{harness}/skills/product-coach/adapter-context.md'].decode()
            for name, cell in adapter['capabilities']['capabilities'].items():
                if name in ('skill_format', 'skill_discovery', 'agent_format', 'agent_discovery', 'installation_scope'):
                    continue
                self.assertIn(f'### {name} — {cell["status"]}', context)
                self.assertIn(cell['summary'], context)
                for group in ('limitation', 'security'):
                    for value in cell.get(group, {}).values():
                        self.assertIn(value, context)
            # These names are supported by the S1 evidence, not inferred from fixture success.
            if harness == 'copilot':
                self.assertIn('ask_user', context)
            elif harness == 'opencode':
                self.assertIn('question', context)
                self.assertIn('primary/subagent/all', context)
            else:
                self.assertIn('requestUserInput', context)
                self.assertIn('fork_turns=none', context)
            self.assertIn('Static documentation evidence is not live native conformance', context)

    def test_codex_ui_is_exact_source_not_native_agent_or_template_expansion(self):
        payload = builder.render_build(self.root)
        rel = 'dist/codex/skills/product-coach/agents/openai.yaml'
        source = (self.root / builder.CODEX_UI_REL).read_bytes()
        self.assertEqual(payload[rel], source)
        self.assertIn(b'$product-coach', payload[rel])
        self.assertIn(b'W0..W8', payload[rel])
        self.assertNotIn(b'developer_instructions', payload[rel])
        for harness in ('copilot', 'opencode'):
            self.assertNotIn(f'dist/{harness}/skills/product-coach/agents/openai.yaml', payload)
        manifest = json.loads(payload['dist/codex/manifest.json'])
        self.assertEqual(manifest['provenance'][builder.CODEX_UI_REL], builder.digest(source))
        files = {v['path']: v for v in manifest['files']}
        self.assertEqual(files['skills/product-coach/agents/openai.yaml']['sha256'], builder.digest(source))
        for harness in resolve_models.HARNESSES:
            manifest = json.loads(payload[f'dist/{harness}/manifest.json'])
            self.assertIn('skills/product-coach/adapter-context.md', {v['path'] for v in manifest['files']})

    def test_ui_escaped_strings_and_boolean_false_remain_valid_literal_yaml(self):
        raw = (self.root / builder.CODEX_UI_REL).read_bytes()
        raw = raw.replace(b'"Product Coach"', json.dumps('Coach "quoted" \\ é', ensure_ascii=False).encode())
        raw = raw.replace(b'allow_implicit_invocation: true', b'allow_implicit_invocation: false')
        self.assertEqual(builder.render_codex_ui(raw), raw)
        (self.root / builder.CODEX_UI_REL).write_bytes(raw)
        self.assertEqual(builder.render_build(self.root)['dist/codex/skills/product-coach/agents/openai.yaml'], raw)
        with self.assertRaisesRegex(builder.AdapterBuildError, 'single-line'):
            builder.render_codex_ui(raw.replace(b'Coach', b'Coach\\n', 1))

    def test_ui_rejects_extras_dependencies_types_duplicates_and_missing_sources_before_writes(self):
        path = self.root / builder.CODEX_UI_REL
        raw = path.read_text()
        invalid = [
            raw + 'dependencies:\n  tools: []\n', raw + 'permissions:\n  shell: true\n',
            raw + 'model_provider: "other"\n', raw + 'mcp_servers: {}\n',
            raw + 'policy:\n  allow_implicit_invocation: true\n',
            raw.replace('  display_name:', '  unexpected:'),
            raw.replace('  display_name:', '  display_name: "Duplicate"\n  display_name:'),
            raw.replace('allow_implicit_invocation: true', 'allow_implicit_invocation: "true"'),
            raw.replace('display_name: "Product Coach"', 'display_name: false'),
            raw.replace('  short_description:', '  short_description: []\n  bad:'),
            raw.replace('$product-coach', 'product-coach'),
            raw.replace('Single entrypoint for agile product work', 'short'),
            raw.replace('interface:', 'interface: {display_name: "bad"}'),
        ]
        for text in invalid:
            with self.subTest(text=text):
                path.write_text(text)
                with self.assertRaisesRegex(builder.AdapterBuildError, 'openai.yaml: invalid skill UI metadata'):
                    builder.build(self.root)
                self.assertEqual(list((self.root / 'dist').iterdir()), [self.root / 'dist/README.md'])
        path.unlink()
        with self.assertRaisesRegex(builder.AdapterBuildError, 'openai.yaml: required source missing'):
            builder.build(self.root)

    def test_real_native_templates_escape_strings_and_forbid_extra_fields(self):
        agent = dict(build_adapters.load_agents(self.root)[0][0])
        agent.update(display_name='Coach "quotes" \\ é', mission='Symbols: # [] "quotes" \\ é')
        for harness in resolve_models.HARNESSES:
            adapter = load_adapter(self.root / 'adapters', harness)
            model = resolve_models.resolve_all(self.root, None, self.root / 'adapters', [harness])[0]
            _, raw = builder.render_agent(self.root, agent, model, adapter)
            fields = tomllib.loads(raw.decode()) if harness == 'codex' else fixtures.native_fields(raw.decode())
            self.assertEqual(fields['description'], agent['mission'])
            if 'name' in fields:
                self.assertEqual(fields['name'], agent['display_name'])
            template = self.root / 'adapters' / harness / 'templates' / f'agent.{"toml" if harness == "codex" else "md"}.tmpl'
            original = template.read_text()
            bad = original + 'approval_policy = "never"\n' if harness == 'codex' else original.replace('$header', '$header\npermissions: []')
            template.write_text(bad)
            with self.assertRaisesRegex(builder.AdapterBuildError, 'invalid header/body template'):
                builder.render_agent(self.root, agent, model, adapter)
            template.write_text(original)

    def test_all_three_kickoff_listed_concrete_overrides_and_unknown_keypaths(self):
        ctx = project_config.Context(self.root)
        offered = ctx.offered_models()
        for harness in resolve_models.HARNESSES:
            with self.subTest(harness=harness):
                mapping = load_adapter(self.root / 'adapters', harness)['models']['tiers']
                self.assertEqual(offered[harness]['models'], sorted(set(mapping.values())))
                chosen = mapping['fast']
                self.config({'profile': 'default', 'agents': {'A5': {'model': {harness: chosen}}}})
                config_path = self.project / '.productcoach/config.yaml'
                before = config_path.read_bytes()
                validation = project_config.validate(self.project, ctx)
                self.assertTrue(validation['valid'], validation['errors'])
                payload = builder.render_build(self.root, project=self.project)
                fields, _ = self.fields(payload, harness, 'software-engineer')
                self.assertEqual(fields['model'], chosen)
                row = next(r for r in json.loads(payload[f'dist/{harness}/manifest.json'])['models'] if r['agent'] == 'A5')
                self.assertEqual(row['source'], 'project_model')
                self.assertEqual(row['model'], chosen)
                self.assertEqual(before, config_path.read_bytes())
                self.config({'profile': 'default', 'agents': {'A5': {'model': {harness: 'not-listed'}}}})
                validation = project_config.validate(self.project, ctx)
                self.assertFalse(validation['valid'])
                key = f'models.agents.A5.model.{harness}'
                self.assertTrue(any(key in e for e in validation['errors']), validation['errors'])
                with self.assertRaisesRegex(builder.AdapterBuildError, key.replace('.', r'\.')):
                    builder.render_build(self.root, project=self.project)

    def test_all_three_tier_remaps_agent_tier_concrete_and_overlay_owner_precedence(self):
        for harness in resolve_models.HARNESSES:
            mapping = load_adapter(self.root / 'adapters', harness)['models']['tiers']
            self.config({'profile': 'default',
                         'tiers': {'balanced': {harness: mapping['fast']}},
                         'agents': {'A5': {'tier': 'fast', 'model': {harness: mapping['balanced']}},
                                    'proposer_engineer': {'tier': 'fast', 'model': {harness: mapping['deep-reasoning']}}}})
            payload = builder.render_build(self.root, project=self.project)
            rows = {r['agent']: r for r in json.loads(payload[f'dist/{harness}/manifest.json'])['models']}
            self.assertEqual(rows['A5']['tier'], 'fast')
            self.assertEqual(rows['A5']['tier_source'], 'project_tier')
            self.assertEqual(rows['A5']['source'], 'project_model')
            self.assertEqual(rows['A5']['model'], mapping['balanced'])
            self.assertEqual(self.fields(payload, harness, 'software-engineer')[0]['model'], mapping['balanced'])
            remapped = [r for r in rows.values() if r['source'] == 'project_tier_remap']
            self.assertTrue(remapped)
            self.assertTrue(all(r['model'] == mapping['fast'] for r in remapped))
            overlays = [r for key, r in rows.items() if key.endswith(':proposer_engineer')]
            self.assertTrue(overlays)
            self.assertTrue(all(r['source'] == 'project_model' and r['model'] == mapping['deep-reasoning'] for r in overlays))
            self.assertTrue(any(r['tier_source'] == 'overlay_inherited' for r in rows.values()))
            # The same original resolver is the oracle; no projection-specific tier resolution.
            resolved = resolve_models.resolve_all(self.root, self.project, self.root / 'adapters', [harness])
            self.assertEqual(list(rows.values()), resolved)

    def test_source_metadata_context_and_templates_all_participate_in_fresh_drift(self):
        builder.build(self.root)
        self.assertEqual(builder.build(self.root, check=True), [])
        ui = self.root / builder.CODEX_UI_REL
        original = ui.read_bytes()
        ui.write_bytes(original + b'# metadata source revision\n')
        drift = builder.build(self.root, check=True)
        self.assertIn('changed: dist/codex/skills/product-coach/agents/openai.yaml', drift)
        self.assertIn('changed: dist/codex/manifest.json', drift)
        ui.write_bytes(original)
        context = self.root / 'dist/opencode/skills/product-coach/adapter-context.md'
        original = context.read_bytes()
        context.write_bytes(original + b'forged guarantee')
        self.assertIn('changed: dist/opencode/skills/product-coach/adapter-context.md', builder.build(self.root, check=True))
        context.write_bytes(original)
        # A valid source data change alters installed context and manifest provenance.
        cap = self.root / 'adapters/opencode/capabilities.yaml'
        original = cap.read_bytes()
        cap.write_bytes(original.replace(b'question pauses execution', b'question conditionally pauses execution'))
        drift = builder.build(self.root, check=True)
        self.assertIn('changed: dist/opencode/skills/product-coach/adapter-context.md', drift)
        self.assertIn('changed: dist/opencode/manifest.json', drift)
        cap.write_bytes(original)
        for harness in resolve_models.HARNESSES:
            template = self.root / 'adapters' / harness / 'templates' / f'agent.{"toml" if harness == "codex" else "md"}.tmpl'
            original = template.read_bytes()
            template.write_bytes(original + b'\n')
            drift = builder.build(self.root, check=True)
            self.assertIn(f'changed: dist/{harness}/manifest.json', drift)
            self.assertTrue(any(p.startswith(f'changed: dist/{harness}/agents/') for p in drift))
            template.write_bytes(original)
        self.assertEqual(builder.build(self.root, check=True), [])


if __name__ == '__main__':
    unittest.main()
