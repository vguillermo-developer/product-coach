"""S4 owned-scratch installer API/actual CLI contracts; no native discovery."""

import contextlib
import io
import json
import os
import select
import signal
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import adapter_build as builder, adapter_install as installer, project_config
from tools.resolve_models import HARNESSES

ROOT = Path(__file__).resolve().parents[2]


def snapshot(path):
    if not path.exists():
        return None
    return {p.relative_to(path).as_posix(): (p.read_bytes() if p.is_file() else None)
            for p in path.rglob('*') if not p.is_symlink()}


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve(),
                                                prefix='product-coach-s4-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'canonical'
        self.root.mkdir()
        for name in (*builder.SUPPORT_TREES, 'tools', 'adapters'):
            shutil.copytree(ROOT / name, self.root / name,
                            ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copyfile(ROOT / 'SKILL.md', self.root / 'SKILL.md')
        self.target = self.base / 'scratch project café 日本'
        builder.build(self.root)
        self.source_before = snapshot(self.root)

    def api(self, **kwargs):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = installer.main(root=self.root, harness=kwargs.pop('harness', 'all'),
                                  target=kwargs.pop('target', self.target), **kwargs)
        return code, output.getvalue(), errors.getvalue()

    def cli(self, *args, target=None):
        return subprocess.run(
            [sys.executable, '-B', str(self.root / 'tools/build_adapters.py'), 'install',
             '--root', str(self.root), '--target', str(target or self.target), *args],
            cwd=self.base, capture_output=True, text=True, timeout=40,
            env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'HOME': str(self.base / 'DO-NOT-USE')})

    def installed_path(self, harness='opencode', scope='project', rel='SKILL.md', target=None):
        metadata = json.loads((self.root / f'dist/{harness}/manifest.json').read_bytes())['installation']
        directory = metadata[scope]['skills'].removeprefix('~/')
        return (target or self.target) / directory / 'product-coach' / rel

    def conflict(self):
        path = self.installed_path()
        path.parent.mkdir(parents=True)
        path.write_bytes(b'User-owned differing entry.\n')
        return path

    def test_default_missing_target_dry_run_no_source_target_or_home_writes(self):
        code, output, errors = self.api()
        self.assertEqual(code, 0, errors)
        self.assertIn('DRY RUN: no files written', output)
        self.assertIn(f'Scope: project. Target: {self.target}', output)
        self.assertIn('CREATE .opencode/skills/product-coach/SKILL.md', output)
        self.assertIn('--apply', output)
        self.assertFalse(self.target.exists())
        self.assertEqual(snapshot(self.root), self.source_before)
        result = self.cli('--harness', 'all')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.target.exists())
        self.assertFalse((self.base / 'DO-NOT-USE').exists())
        self.assertEqual(snapshot(self.root), self.source_before)

    def test_api_all_single_harnesses_project_user_placement_and_idempotence(self):
        for scope in ('project', 'user'):
            for harness in (*HARNESSES, 'all'):
                with self.subTest(scope=scope, harness=harness):
                    target = self.base / f'api {scope} {harness}'
                    target.mkdir()
                    (target / 'unrelated-settings.json').write_bytes(b'{"fixture": true}\n')
                    before = snapshot(target)
                    code, output, error = self.api(harness=harness, target=target, scope=scope)
                    self.assertEqual(code, 0, error)
                    self.assertEqual(snapshot(target), before)
                    code, output, error = self.api(harness=harness, target=target, scope=scope, apply=True)
                    self.assertEqual(code, 0, error)
                    self.assertIn('Installed:', output)
                    selected = HARNESSES if harness == 'all' else [harness]
                    expected_files = {'unrelated-settings.json'}
                    for name in selected:
                        manifest = json.loads((self.root / f'dist/{name}/manifest.json').read_bytes())
                        roots = manifest['installation'][scope]
                        for entry in manifest['files']:
                            parts = entry['path'].split('/')
                            dest = (roots['skills'].removeprefix('~/') + '/' + '/'.join(parts[1:])
                                    if parts[0] == 'skills'
                                    else roots['agents'].removeprefix('~/') + '/' + parts[1])
                            expected_files.add(dest)
                            self.assertEqual((target / dest).read_bytes(),
                                             (self.root / f'dist/{name}' / entry['path']).read_bytes())
                        skill = self.installed_path(name, scope, target=target)
                        self.assertTrue(skill.exists())
                        self.assertTrue((skill.parent / 'adapter-context.md').exists())
                        self.assertEqual(len(list((target / roots['agents'].removeprefix('~/')).iterdir())), 8)
                        self.assertEqual(len(list(skill.parent.rglob('SKILL.md'))), 1)
                        self.assertTrue((skill.parent / 'adapters/opencode/models.yaml').exists())
                        self.assertEqual((skill.parent / 'agents/openai.yaml').exists(), name == 'codex')
                    self.assertEqual({p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()},
                                     expected_files)
                    installed = snapshot(target)
                    code, output, error = self.api(harness=harness, target=target, scope=scope, apply=True)
                    self.assertEqual(code, 0, error)
                    self.assertIn('0 files written', output)
                    self.assertIn('UNCHANGED', output)
                    self.assertEqual(snapshot(target), installed)
        self.assertEqual(snapshot(self.root), self.source_before)

    def test_actual_cli_all_single_project_user_and_relocated_runtime(self):
        for scope in ('project', 'user'):
            for harness in (*HARNESSES, 'all'):
                target = self.base / f'cli {scope} {harness}'
                result = self.cli('--harness', harness, '--scope', scope, '--apply', target=target)
                self.assertEqual(result.returncode, 0, result.stderr)
                for name in HARNESSES if harness == 'all' else [harness]:
                    skill = self.installed_path(name, scope, target=target).parent
                    result = subprocess.run(
                        [sys.executable, '-B', str(skill / 'tools/resolve_models.py'),
                         '--project', str(target), '--harness', name, '--json'],
                        cwd=target, capture_output=True, text=True, timeout=20)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    rows = json.loads(result.stdout)
                    self.assertTrue(any(row['agent'] == 'A1' for row in rows))
                    config = target / '.productcoach/config.yaml'
                    config.parent.mkdir(exist_ok=True)
                    config.write_text(project_config.dump({'schema': 'project_config.v1',
                                                           'models': {'profile': 'default'}}))
                    result = subprocess.run(
                        [sys.executable, '-B', str(skill / 'tools/project_config.py'),
                         'validate', '--project', str(target)],
                        cwd=target, capture_output=True, text=True, timeout=20)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.base / 'DO-NOT-USE').exists())

    def test_conflicts_noninteractive_decline_default_eof_interrupt_cancel_all(self):
        path = self.conflict()
        before = snapshot(self.target)
        for reply in ('n', '', 'no'):
            with self.subTest(reply=reply), patch('sys.stdin.isatty', return_value=True), patch('builtins.input', return_value=reply):
                code, output, errors = self.api(apply=True)
                self.assertEqual(code, 2, errors)
                self.assertIn('Cancelled. No files changed.', output)
                self.assertIn(str(path), output)
                self.assertEqual(snapshot(self.target), before)
        for exception in (EOFError, KeyboardInterrupt):
            with patch('sys.stdin.isatty', return_value=True), patch('builtins.input', side_effect=exception):
                self.assertEqual(self.api(apply=True)[0], 2)
                self.assertEqual(snapshot(self.target), before)
        with patch('sys.stdin.isatty', return_value=False):
            code, output, errors = self.api(apply=True)
        self.assertEqual(code, 2, errors)
        self.assertIn('--apply --overwrite', output)
        self.assertEqual(snapshot(self.target), before)
        result = self.cli('--harness', 'all', '--apply')
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(snapshot(self.target), before)

    def test_overwrite_yes_and_preserve_unknown_configs(self):
        for reply in ('y', 'YES', None):
            target = self.base / f'consent {reply}'
            path = self.installed_path(target=target)
            path.parent.mkdir(parents=True)
            path.write_text('old')
            unknown = path.parent / 'my-note.txt'
            unknown.write_bytes(b'unknown fixture note')
            config = target / '.opencode/opencode.json'
            config.write_bytes(b'{"fixture": "unchanged"}')
            with patch('sys.stdin.isatty', return_value=True), patch('builtins.input', return_value=reply):
                code, output, error = self.api(target=target, apply=True, overwrite=reply is None)
            self.assertEqual(code, 0, error)
            self.assertIn('PRESERVE unknown file', output)
            self.assertEqual(unknown.read_bytes(), b'unknown fixture note')
            self.assertEqual(config.read_bytes(), b'{"fixture": "unchanged"}')
            self.assertEqual(path.read_bytes(), (self.root / 'dist/opencode/skills/product-coach/SKILL.md').read_bytes())
        self.assertEqual(self.api(overwrite=True)[0], 1)

    def test_actual_cli_tty_prompt_yes_decline_default_and_eof(self):
        import pty
        for answer in (b'y\n', b'n\n', b'\n', b'\x04', None):
            target = self.base / ('tty-' + (answer.hex() if answer is not None else 'interrupt'))
            path = self.installed_path(target=target)
            path.parent.mkdir(parents=True)
            path.write_bytes(b'old')
            before = snapshot(target)
            master, slave = pty.openpty()
            process = subprocess.Popen(
                [sys.executable, '-B', str(self.root / 'tools/build_adapters.py'), 'install',
                 '--root', str(self.root), '--target', str(target), '--harness', 'all', '--apply'],
                stdin=slave, stdout=slave, stderr=slave, cwd=self.base, close_fds=True)
            os.close(slave)
            data = b''
            try:
                while b'Overwrite these files? [y/N]' not in data:
                    readable, _, _ = select.select([master], [], [], 20)
                    self.assertTrue(readable, 'CLI prompt timeout')
                    data += os.read(master, 65536)
                if answer is None:
                    process.send_signal(signal.SIGINT)
                else:
                    os.write(master, answer)
                # Drain the PTY while waiting: the successful path prints > pipe capacity.
                while process.poll() is None:
                    readable, _, _ = select.select([master], [], [], 20)
                    self.assertTrue(readable, 'CLI completion timeout')
                    try:
                        data += os.read(master, 65536)
                    except OSError:
                        break
                process.wait(timeout=20)
            finally:
                os.close(master)
                if process.poll() is None:
                    process.kill()
                    process.wait()
            self.assertEqual(process.returncode, 0 if answer == b'y\n' else 2, data.decode())
            if answer != b'y\n':
                self.assertEqual(snapshot(target), before)
            else:
                self.assertNotEqual(path.read_bytes(), b'old')

    def test_build_scope_single_from_all_and_all_from_single_failure(self):
        self.assertEqual(self.api(harness='codex')[0], 0)
        # Recreate dist scope intentionally within this owned canonical fixture.
        shutil.rmtree(self.root / 'dist')
        builder.build(self.root, 'codex')
        self.assertEqual(self.api(harness='codex')[0], 0)
        code, _, error = self.api(harness='all', apply=True)
        self.assertEqual(code, 1)
        self.assertIn('not in built scope', error)
        self.assertFalse(self.target.exists())

    def test_project_build_identity_config_and_user_globalization(self):
        self.target.mkdir()
        config = self.target / '.productcoach/config.yaml'
        config.parent.mkdir()
        config.write_text(project_config.dump({'schema': 'project_config.v1', 'models': {
            'profile': 'default', 'agents': {'A5': {'model': {'opencode': 'github-copilot/gpt-6.1-sol#medium'}}}}}))
        builder.build(self.root, project=self.target)
        code, _, error = self.api()
        self.assertEqual(code, 0, error)
        other = self.base / 'other-project'
        self.assertEqual(self.api(target=other, apply=True)[0], 1)
        self.assertFalse(other.exists())
        code, _, error = self.api(scope='user', apply=True)
        self.assertEqual(code, 1)
        self.assertIn('cannot be installed at user scope', error)
        config.write_text(config.read_text() + '\n# changed config\n')
        before = snapshot(self.target)
        code, _, error = self.api(apply=True)
        self.assertEqual(code, 1)
        self.assertIn('context', error)
        self.assertEqual(snapshot(self.target), before)
        builder.build(self.root, project=self.target)
        code, _, error = self.api(apply=True)
        self.assertEqual(code, 0, error)
        agent = (self.target / '.opencode/agents/software-engineer.md').read_text()
        self.assertIn('github-copilot/gpt-6.1-sol#medium', agent)

    def test_stale_missing_modified_extra_forged_sources_never_write(self):
        payload = self.root / 'dist/opencode/skills/product-coach/SKILL.md'
        manifest_path = self.root / 'dist/opencode/manifest.json'
        build_path = self.root / 'dist/BUILD.json'
        original = {p: p.read_bytes() for p in (payload, manifest_path, build_path)}
        cases = [
            (payload, b'forged payload'), (payload, None),
            (manifest_path, b'{}'), (manifest_path, b'[]'),
            (manifest_path, b'x' * 2_000_001),
            (build_path, b'{"harnesses":["all"],"model_context":"shipped_defaults"}'),
            (build_path, b'{"harnesses":["codex"],"harnesses":["opencode"]}'),
            (build_path, b'[' * 3000),
        ]
        for path, raw in cases:
            with self.subTest(path=path, raw_length=len(raw) if raw else 0):
                if raw is None:
                    path.unlink()
                else:
                    path.write_bytes(raw)
                code, _, error = self.api(apply=True)
                self.assertEqual(code, 1, error)
                self.assertFalse(self.target.exists())
                path.write_bytes(original[path])
        # Self-consistent forged manifest/hash must still fail canonical render comparison.
        payload.write_bytes(b'forged payload')
        manifest = json.loads(original[manifest_path])
        for entry in manifest['files']:
            if entry['path'] == 'skills/product-coach/SKILL.md':
                entry.update(sha256=builder.digest(b'forged payload'), bytes=len(b'forged payload'))
        manifest['installation']['project']['skills'] = '../../escape'
        manifest_path.write_bytes(builder.json_bytes(manifest))
        self.assertEqual(self.api(apply=True)[0], 1)
        payload.write_bytes(original[payload])
        manifest_path.write_bytes(original[manifest_path])
        extra = self.root / 'dist/opencode/extra'
        extra.write_bytes(b'not declared')
        self.assertEqual(self.api(apply=True)[0], 1)
        extra.unlink()
        source = self.root / 'agents/ux.md'
        source.write_bytes(source.read_bytes() + b'\nCanonical change.\n')
        self.assertEqual(self.api(apply=True)[0], 1)
        self.assertFalse(self.target.exists())

    def test_symlinks_nonregular_boundaries_and_all_harness_preflight(self):
        for kind in ('target-link', 'ancestor-link', 'file-parent', 'file-target', 'directory-file', 'fifo-file', 'case-parent', 'source-link'):
            with self.subTest(kind=kind):
                target = self.base / kind
                source = self.root / 'dist/opencode/skills/product-coach/SKILL.md'
                saved = source.read_bytes()
                if kind == 'target-link':
                    target.symlink_to(self.base, target_is_directory=True)
                elif kind == 'ancestor-link':
                    target.mkdir()
                    (target / '.opencode').symlink_to(self.base, target_is_directory=True)
                elif kind == 'file-parent':
                    target.mkdir()
                    (target / '.opencode').write_text('file, not directory')
                elif kind == 'file-target':
                    target.write_text('file root')
                elif kind in ('directory-file', 'fifo-file'):
                    path = self.installed_path(target=target)
                    path.parent.mkdir(parents=True)
                    path.mkdir() if kind == 'directory-file' else os.mkfifo(path)
                elif kind == 'case-parent':
                    target.mkdir()
                    (target / '.OpenCode').mkdir()
                elif kind == 'source-link':
                    source.unlink()
                    source.symlink_to(self.root / 'SKILL.md')
                code, _, error = self.api(target=target, apply=True, overwrite=True)
                self.assertEqual(code, 1, error)
                # Other harnesses must not be partially installed.
                self.assertFalse((target / '.github').exists())
                self.assertFalse((target / '.codex').exists())
                if kind == 'source-link':
                    source.unlink()
                    source.write_bytes(saved)

    def test_traversal_invalid_flags_and_source_fifo(self):
        for kwargs in ({'target': self.base / 'x/../escape'}, {'scope': 'global'},
                       {'harness': 'bad'}, {'apply': 'yes'}, {'overwrite': True}):
            self.assertEqual(self.api(**kwargs)[0], 1)
        path = self.root / 'dist/BUILD.json'
        path.unlink()
        os.mkfifo(path)
        self.assertEqual(self.api(apply=True)[0], 1)
        self.assertFalse(self.target.exists())

    def test_cli_without_bytecode_flags_does_not_modify_source(self):
        env = {key: value for key, value in os.environ.items()
               if key not in ('PYTHONDONTWRITEBYTECODE', 'PYTHONPYCACHEPREFIX')}
        result = subprocess.run(
            [sys.executable, str(self.root / 'tools/build_adapters.py'), 'install',
             '--harness', 'all', '--target', str(self.target)],
            cwd=self.base, env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(snapshot(self.root), self.source_before)
        self.assertFalse(any(self.root.rglob('__pycache__')))
        self.assertFalse(self.target.exists())

    def test_all_conflicts_are_reported_and_other_harness_new_files_wait(self):
        paths = [self.installed_path(name) for name in HARNESSES]
        for path in paths:
            path.parent.mkdir(parents=True)
            path.write_bytes(b'user file differs')
        before = snapshot(self.target)
        result = self.cli('--harness', 'all', '--apply')
        self.assertEqual(result.returncode, 2, result.stderr)
        for path in paths:
            self.assertIn(str(path), result.stdout)
            self.assertIn('CONFLICT ' + str(path.relative_to(self.target)), result.stdout)
        self.assertEqual(snapshot(self.target), before)

    def test_forged_manifest_provenance_models_roots_context_and_path_reject(self):
        path = self.root / 'dist/codex/manifest.json'
        original = path.read_bytes()
        for field, value in (
                ('provenance', {}), ('models', []),
                ('build_context', {'model_context': 'shipped_defaults', 'harnesses': ['codex']}),
                ('installation', {'project': {'skills': '../../elsewhere', 'agents': '/outside'}}),
                ('files', [{'path': '../outside', 'sha256': '0' * 64, 'bytes': 0}])):
            with self.subTest(field=field):
                data = json.loads(original)
                data[field] = value
                path.write_bytes(builder.json_bytes(data))
                self.assertEqual(self.api(apply=True)[0], 1)
                self.assertFalse(self.target.exists())
        path.write_bytes(original)

    def test_dangling_links_and_ancestor_file_no_partial_apply(self):
        for kind in ('dangling-target', 'dangling-file', 'symlink-file', 'ancestor-file'):
            with self.subTest(kind=kind):
                target = self.base / kind
                if kind == 'dangling-target':
                    target.symlink_to(self.base / 'missing')
                elif kind == 'ancestor-file':
                    target.write_bytes(b'not directory')
                    target = target / 'child'
                else:
                    path = self.installed_path(target=target)
                    path.parent.mkdir(parents=True)
                    path.symlink_to(self.root / 'SKILL.md' if kind == 'symlink-file'
                                    else self.base / 'missing')
                self.assertEqual(self.api(target=target, apply=True, overwrite=True)[0], 1)
                self.assertFalse((target / '.github').exists())
                self.assertFalse((self.base / 'missing').exists())

    def test_recheck_rejects_changed_topology_or_content_without_other_publication(self):
        path = self.conflict()
        expected = installer.verified_build(self.root, 'all', self.target, 'project')
        planned, _ = installer.plan_install(expected, 'all', self.target, 'project')
        path.write_bytes(b'another writer changed content')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'target changed'):
            installer.publish(planned, self.target)
        self.assertFalse((self.target / '.github').exists())
        path.unlink()
        path.symlink_to(self.base / 'absent')
        with self.assertRaisesRegex(builder.AdapterBuildError, 'symlink'):
            installer.publish(planned, self.target)
        self.assertFalse((self.target / '.github').exists())

    def test_staging_or_global_recheck_failure_before_any_target_changes(self):
        with patch('tools.adapter_install.tempfile.TemporaryDirectory', side_effect=OSError('fixture staging failure')):
            code, _, error = self.api(apply=True)
        self.assertEqual(code, 1)
        self.assertIn('staging failure', error)
        self.assertFalse(self.target.exists())
        with patch('tools.adapter_install._recheck', side_effect=builder.AdapterBuildError('fixture recheck failure')):
            self.assertEqual(self.api(apply=True)[0], 1)
        self.assertFalse(self.target.exists())

    def test_ordinary_publication_failure_reports_prefix_and_preserves_unknown(self):
        self.target.mkdir()
        unknown = self.target / 'my-config'
        unknown.write_bytes(b'untouched')
        real_replace = Path.replace
        count = 0

        def replace(path, destination):
            nonlocal count
            count += 1
            if count == 2:
                raise OSError('fixture publication failure')
            return real_replace(path, destination)

        with patch.object(Path, 'replace', replace):
            code, _, error = self.api(apply=True)
        self.assertEqual(code, 1)
        self.assertIn('1 known files published', error)
        self.assertIn('No rollback', error)
        self.assertEqual(unknown.read_bytes(), b'untouched')
        self.assertFalse(any(p.name.startswith('.product-coach-') for p in self.target.rglob('*')))


if __name__ == '__main__':
    unittest.main()
