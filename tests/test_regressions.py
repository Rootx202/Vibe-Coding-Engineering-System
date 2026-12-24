"""Regression tests for security boundaries and validation behavior."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.core.cache import ValidationCache, compute_env_fingerprint
from engine.core.checks import get_changed_files, run_tier
from engine.core.project_mapper import iter_project_files
from engine.core.router import route_skills
from engine.core.assets import installed_asset_roots
from engine.hooks.policy import evaluate_tool_call
from engine.mcp_server import _resolve_artifact_path, _resolve_project_path, _resolve_skill_file, handle_request


class RegressionTests(unittest.TestCase):
    def test_dependency_changes_and_hard_reset_require_approval(self):
        for command in (
            "npm ci",
            "npm --prefix ./web ci",
            "pnpm add sample",
            "bun add sample",
            "pipenv install sample",
            "uv pip sync",
            "pip3 install sample",
            "python3 -m pip install sample",
            "uv add sample",
            "git reset --hard",
        ):
            with self.subTest(command=command):
                decision, _ = evaluate_tool_call("shell", {"command": command})
                self.assertEqual(decision, "ask")

        decision, _ = evaluate_tool_call("shell", {"command": "rm -rf ./build-output"})
        self.assertEqual(decision, "deny")
        self.assertEqual(evaluate_tool_call("shell", {"command": "cat .env"})[0], "deny")
        self.assertEqual(evaluate_tool_call("shell", {"command": "cat .env.example"})[0], "allow")

    def test_direct_path_alias_to_env_is_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            secret = root / ".env"
            secret.write_text("dummy=true\n", encoding="utf-8")
            alias = root / "config-link"
            alias.symlink_to(secret)
            decision, _ = evaluate_tool_call(
                "read_file", {"Path": str(alias), "_cwd": str(root)}
            )
            self.assertEqual(decision, "deny")
            decision, _ = evaluate_tool_call(
                "shell", {"command": "cat config-link", "_cwd": str(root)}
            )
            self.assertEqual(decision, "deny")
            subdir = root / "subdir"
            subdir.mkdir()
            (subdir / "config-link").symlink_to(secret)
            decision, _ = evaluate_tool_call(
                "shell", {"command": "cd subdir; cat config-link", "_cwd": str(root)}
            )
            self.assertEqual(decision, "deny")
            self.assertEqual(evaluate_tool_call("shell", {"command": "cat .env;"})[0], "deny")

    def test_policy_blocks_protected_paths_in_patch_payloads(self):
        decision, _ = evaluate_tool_call("patch", {"patchText": "--- a/.env.local\n+++ b/.env.local\n"})
        self.assertEqual(decision, "deny")
        decision, _ = evaluate_tool_call("edit", {"filePath": ".env.production"})
        self.assertEqual(decision, "deny")
        decision, _ = evaluate_tool_call("patch", {"patchText": "--- a/src/app.py\n+++ b/src/app.py\n"})
        self.assertEqual(decision, "allow")

    def test_router_uses_word_boundaries_and_handles_arabic_compatibility(self):
        res = route_skills("update the specific dependency")
        self.assertIn("dependency-management", res["selected_skills"])
        self.assertNotIn("devops-deployment", res["selected_skills"])
        res = route_skills("explain prompt performance")
        self.assertIn("performance-engineering", res["selected_skills"])
        self.assertNotIn("code-review-audit", res["selected_skills"])
        self.assertNotIn("database-engineering", res["selected_skills"])
        res = route_skills("حلل مشاكل التوافق مع OpenCode")
        self.assertIn("ai-agent-governance", res["selected_skills"])
        res = route_skills("capital city")
        self.assertEqual(res["selected_skills"], ["project-intelligence-mapping", "code-quality"])

    def test_antigravity_adapter_fails_closed_on_missing_tool_call(self):
        adapter = ROOT / "engine" / "hooks" / "antigravity_adapter.py"
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, str(adapter)],
                input=json.dumps({"hookEventName": "PreToolUse", "cwd": tmp}),
                capture_output=True,
                text=True,
                timeout=15,
            )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["decision"], "deny")

    def test_opencode_bridge_resolves_relative_targets_against_cwd(self):
        bridge = ROOT / "engine" / "hooks" / "opencode_bridge.py"
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "app.py").write_text("value = 1\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(bridge)],
                input=json.dumps({"action": "after_tool", "tool": "edit", "input": {"filePath": "app.py"}, "cwd": tmp}),
                capture_output=True,
                text=True,
                timeout=15,
            )
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "Passed")
        self.assertIn("scanned 1 file(s)", result["summary"])

    def test_platform_configs_reference_existing_files(self):
        raw_config = (ROOT / "opencode.jsonc").read_text(encoding="utf-8")
        raw_config = re.sub(r"(?m)^\s*//.*$", "", raw_config)
        config = json.loads(re.sub(r",(\s*[}\]])", r"\1", raw_config))
        self.assertIn("mcp", config)
        edit_env_rules = [r for r in config["permissions"] if r["action"] == "edit" and "env" in r["resource"]]
        self.assertTrue(any(r["effect"] == "deny" and "*.env.*" in r["resource"] for r in edit_env_rules))
        self.assertEqual(config["mcp"]["vibe-engineering"]["command"][1], "engine/mcp_server.py")
        self.assertTrue((ROOT / "engine" / "mcp_server.py").is_file())

        hooks = json.loads((ROOT / ".agents" / "hooks.json").read_text(encoding="utf-8"))
        for hook in hooks.values():
            for event_handlers in hook.values():
                if not isinstance(event_handlers, list):
                    continue
                for handler in event_handlers:
                    entries = handler.get("hooks", [handler])
                    for entry in entries:
                        script = entry["command"].split()[-1]
                        self.assertTrue((ROOT / script).is_file(), script)

        mcp_config = json.loads((ROOT / ".agents" / "mcp_config.json").read_text(encoding="utf-8"))
        self.assertEqual(list(mcp_config["mcpServers"]), ["vibe-engineering"])
        self.assertTrue((ROOT / "engine" / "mcp_server.py").is_file())
        skills_manifest = json.loads((ROOT / ".agents" / "skills.json").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / skills_manifest["entries"][0]["path"]).is_dir())

    def test_mcp_project_path_cannot_escape_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workspace"
            root.mkdir()
            child = root / "project"
            child.mkdir()
            outside = Path(tmp) / "outside"
            outside.mkdir()
            with patch("pathlib.Path.cwd", return_value=root):
                self.assertEqual(_resolve_project_path("project"), child.resolve())
                with self.assertRaises(ValueError):
                    _resolve_project_path(str(outside))
                with self.assertRaises(ValueError):
                    _resolve_project_path("../outside")

                link = root / ".vibe"
                link.symlink_to(outside, target_is_directory=True)
                with self.assertRaises(ValueError):
                    _resolve_artifact_path(root, ".vibe", "maps")

    def test_skill_file_symlink_cannot_escape_skill_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "skills"
            skill_dir = skills / "demo-skill"
            skill_dir.mkdir(parents=True)
            outside = root / "outside.md"
            outside.write_text("not a skill", encoding="utf-8")
            (skill_dir / "SKILL.md").symlink_to(outside)
            with patch("engine.mcp_server._skills_dir", return_value=skills):
                with self.assertRaises(ValueError):
                    _resolve_skill_file("demo-skill")

    def test_mcp_rejects_non_object_requests_and_params(self):
        self.assertEqual(handle_request([])["error"]["code"], -32600)
        response = handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": []})
        self.assertEqual(response["error"]["code"], -32602)
        missing_name = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {}})
        self.assertEqual(missing_name["error"]["code"], -32602)

    def test_changed_files_include_untracked_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tracked = root / "tracked.py"
            untracked = root / "new.py"
            tracked.write_text("value = 1\n", encoding="utf-8")
            untracked.write_text("value = 2\n", encoding="utf-8")
            responses = [
                SimpleNamespace(returncode=0, stdout="tracked.py\0"),
                SimpleNamespace(returncode=0, stdout="new.py\0"),
            ]
            with patch("engine.core.checks.subprocess.run", side_effect=responses):
                self.assertEqual(set(get_changed_files(root)), {tracked, untracked})

    def test_scanner_source_change_invalidates_environment_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def fake_hash(version):
                return lambda path: version if path.name == "security_scanner.py" else path.name

            with patch("engine.core.cache.sha256_file", side_effect=fake_hash("scanner-v1")):
                before = compute_env_fingerprint(root)
            with patch("engine.core.cache.sha256_file", side_effect=fake_hash("scanner-v2")):
                after = compute_env_fingerprint(root)
            self.assertNotEqual(before, after)

    def test_run_tier_rejects_external_files_without_writing_bytecode(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "project"
            root.mkdir()
            inside = root / "valid.py"
            outside = base / "outside.py"
            inside.write_text("value = 1\n", encoding="utf-8")
            outside.write_text("value = 2\n", encoding="utf-8")

            result = run_tier(root, tier="fast", files=[inside, outside], use_cache=False)

            self.assertEqual(result.status, "Passed")
            self.assertIn("scanned 1 file(s)", result.summary)
            self.assertFalse((root / "__pycache__").exists())
            self.assertIn("tests and builds were not run", result.summary)

    def test_cache_refuses_symlinked_directory_outside_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "project"
            outside = base / "outside"
            root.mkdir()
            outside.mkdir()
            (root / ".vibe").symlink_to(outside, target_is_directory=True)
            cache = ValidationCache(root)
            cache.set("sample", {"status": "Passed"})
            self.assertFalse((outside / "cache").exists())

    def test_cache_refuses_symlinked_file_inside_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache_dir = root / ".vibe" / "cache"
            cache_dir.mkdir(parents=True)
            victim = root / "important.json"
            victim.write_text("keep-me", encoding="utf-8")
            (cache_dir / "checks.json").symlink_to(victim)
            cache = ValidationCache(root)
            cache.set("sample", {"status": "Passed"})
            self.assertEqual(victim.read_text(encoding="utf-8"), "keep-me")

    def test_project_mapper_skips_symlinked_source_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            outside = Path(tmp) / "outside.py"
            outside.write_text("secret = True\n", encoding="utf-8")
            (root / "linked.py").symlink_to(outside)
            files = iter_project_files(root)
            self.assertNotIn(root / "linked.py", files)

    def test_assets_include_user_install_scheme(self):
        def fake_path(_name, scheme=None):
            return "/home/test-user/.local" if scheme == "posix_user" else "/usr/local"

        with patch("engine.core.assets.sysconfig.get_path", side_effect=fake_path):
            with patch("engine.core.assets.sysconfig.get_scheme_names", return_value=["posix_prefix", "posix_user"]):
                roots = installed_asset_roots()
        self.assertIn(Path("/home/test-user/.local/share/vibe-coding-engineering-system"), roots)


if __name__ == "__main__":
    unittest.main()
