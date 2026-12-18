"""S1-C3: real isolated git common-dir and loaded runtime provenance."""
import json
import shutil
import subprocess
import sys
import uuid
from unittest import mock

from tests.observability.test_contract import ROOT, observation
from tests.observability.test_state import StateCase
from observability import invoke, runtime_provenance


class IdentityTest(StateCase):
    def test_homonyms_moves_live_copies_and_mapping(self):
        first = self.root / "a/same"
        second = self.root / "b/same"
        first.mkdir(parents=True)
        second.mkdir(parents=True)
        a = invoke(first, ROOT, self.state, harness="opencode")
        b = invoke(second, ROOT, self.state, harness="opencode")
        self.assertNotEqual(a["project_id"], b["project_id"])
        copied = self.root / "copy"
        shutil.copytree(first, copied)
        c = invoke(copied, ROOT, self.state, harness="opencode")
        self.assertEqual(c["project_identity_status"], "conflict")
        self.assertNotEqual(c["project_id"], a["project_id"])
        moved = self.root / "moved"
        first.rename(moved)
        m = invoke(moved, ROOT, self.state, harness="opencode")
        self.assertEqual(m["project_id"], a["project_id"])
        self.assertNotEqual(m["invocation_id"], a["invocation_id"])
        trace = str(uuid.uuid4())
        x = self.state.map_otlp(a["project_id"], trace, trace)
        self.assertEqual(x, self.state.map_otlp(a["project_id"], trace, trace))
        self.assertNotEqual(x, self.state.map_otlp(b["project_id"], trace, trace))
        self.assertRegex(x["trace_id"], r"^[0-9a-f]{32}$")
        self.assertRegex(x["span_id"], r"^[0-9a-f]{16}$")
        self.assertNotEqual(int(x["span_id"], 16), 0)

    def test_git_worktrees_share_project_not_checkout(self):
        repo, linked = self.root / "git", self.root / "linked"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=Fixture", "-c",
                        "user.email=fixture@example.invalid", "commit", "--allow-empty", "-qm", "fixture"], check=True)
        subprocess.run(["git", "-C", str(repo), "worktree", "add", "-qb", "fixture", str(linked)], check=True)
        a = invoke(repo, ROOT, self.state, harness="opencode")
        b = invoke(linked, ROOT, self.state, harness="opencode")
        self.assertEqual(a["project_id"], b["project_id"])
        self.assertNotEqual(a["checkout_id"], b["checkout_id"])

    def test_loaded_manifest_not_consumer_head(self):
        runtime = self.root / "runtime"
        runtime.mkdir()
        (runtime / "SKILL.md").write_text("---\nname: product-coach\n---\n")
        manifest = {"schema": "pc_runtime.v1", "version": "4.1", "source_commit": "a" * 40,
                    "build_id": str(uuid.uuid4()), "role_identity_contract": "v2"}
        (runtime / "runtime-provenance.json").write_text(json.dumps(manifest))
        self.assertEqual(runtime_provenance(runtime), {k: v for k, v in manifest.items() if k != "schema"})
        self.assertNotIn("project_id", runtime_provenance(runtime))

    def test_denied_identity_is_unique_unresolved_no_paths_in_result(self):
        from observability import invoke
        project = self.root / "project"
        project.mkdir()
        with mock.patch("observability._identity", side_effect=PermissionError("CONTENT_MARKER")):
            a = invoke(project, ROOT, self.state, harness="opencode")
            b = invoke(project, ROOT, self.state, harness="opencode")
        self.assertEqual(a["project_identity_status"], "unresolved")
        self.assertNotEqual(a["unresolved_invocation_id"], b["unresolved_invocation_id"])
        self.assertNotIn("CONTENT_MARKER", json.dumps(a))
        self.assertNotIn(str(project), json.dumps(a))

    def test_global_ack_cross_project_sessions_and_new_condition(self):
        first, second = self.root / "first", self.root / "second"
        first.mkdir()
        second.mkdir()
        a = invoke(first, ROOT, self.state, harness="opencode")
        self.assertTrue(a["warning"]["notify"])
        self.state.ack_warning("service_unavailable")
        b = invoke(second, ROOT, self.state, harness="opencode")
        self.assertFalse(b["warning"]["notify"])
        lifecycle = mock.Mock()
        lifecycle.check_start.return_value = "docker_unavailable"
        c = invoke(second, ROOT, self.state, harness="opencode", lifecycle=lifecycle)
        self.assertTrue(c["warning"]["notify"])
        self.assertEqual(lifecycle.check_start.call_args.kwargs["timeout"], 0.25)
        self.assertEqual(lifecycle.check_start.call_args.kwargs["startup_budget"], 10)

    def test_conflicting_explicit_id_is_provisional_and_not_merged(self):
        project = self.root / "project"
        project.mkdir()
        original = invoke(project, ROOT, self.state, harness="opencode")
        conflicting = invoke(project, ROOT, self.state, harness="opencode", explicit_id=str(uuid.uuid4()))
        self.assertEqual(conflicting["project_identity_status"], "conflict")
        self.assertNotEqual(original["project_id"], conflicting["project_id"])

    def test_startup_cas_lease_survives_invocation_return_and_expires(self):
        project = self.root / "project"
        project.mkdir()
        lifecycle = mock.Mock()
        lifecycle.check_start.return_value = "starting"
        a = invoke(project, ROOT, self.state, harness="opencode", lifecycle=lifecycle)
        b = invoke(project, ROOT, self.state, harness="opencode", lifecycle=lifecycle)
        self.assertEqual(a["reason"], "startup_in_progress")
        self.assertEqual(b["reason"], "startup_in_progress")
        self.assertEqual(lifecycle.check_start.call_count, 1)
        self.clock[0] += 11
        invoke(project, ROOT, self.state, harness="opencode", lifecycle=lifecycle)
        self.assertEqual(lifecycle.check_start.call_count, 2)

    def test_concurrent_invocations_have_one_identity_and_distinct_handles(self):
        project = self.root / "project"
        project.mkdir()
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "invoke",
                   "--project", str(project), "--runtime-root", str(ROOT),
                   "--observability-root", str(self.root / "shared"), "--harness", "opencode"]
        processes = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for _ in range(2)]
        results = []
        for process in processes:
            stdout, stderr = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, stdout + stderr)
            results.append(json.loads(stdout))
        self.assertEqual(results[0]["project_id"], results[1]["project_id"])
        self.assertEqual(results[0]["checkout_id"], results[1]["checkout_id"])
        self.assertNotEqual(results[0]["invocation_id"], results[1]["invocation_id"])

    def test_native_aliases_are_private_stable_and_not_arbitrary_content(self):
        from observation_contract import ContractError
        source = str(uuid.uuid4())
        identity = self.state.register_native_id(source, "session", "ses_12345678ABCDEF")
        self.assertEqual(identity, self.state.register_native_id(source, "session", "ses_12345678ABCDEF"))
        self.assertNotEqual(identity, self.state.register_native_id(str(uuid.uuid4()), "session",
                                                                    "ses_12345678ABCDEF"))
        with self.assertRaises(ContractError) as caught:
            self.state.register_native_id(source, "session", "CONTENT_MARKER/private/prompt")
        self.assertEqual(str(caught.exception), "invalid_identity")
        self.assertNotIn("CONTENT_MARKER", str(list(self.state.db.iterdump())))
