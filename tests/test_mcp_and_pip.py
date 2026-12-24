#!/usr/bin/env python3
"""Automated tests for MCP stdio server & pip init scaffolding."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cli import init_workspace, install_global
from engine.mcp_server import PROTOCOL_VERSION, SUPPORTED_PROTOCOL_VERSIONS

MCP_SERVER = ROOT / "engine" / "mcp_server.py"


def send_mcp(messages: list) -> list:
    payload = "\n".join(json.dumps(m) for m in messages) + "\n"
    proc = subprocess.run(
        [sys.executable, str(MCP_SERVER)],
        input=payload,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert proc.returncode == 0, f"MCP server exited {proc.returncode}: {proc.stderr}"
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


def main():
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "vibe_list_skills", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "vibe_route_skills", "arguments": {"prompt": "fix SQL injection"}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "vibe_check_safety_policy", "arguments": {"tool_name": "read_file", "args": {"Path": ".env"}}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "vibe_get_skill", "arguments": {"skill_id": "secure-development"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "ping"},
        {"jsonrpc": "2.0", "id": 8, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}},
        {"jsonrpc": "2.0", "id": 9, "method": "initialize", "params": {"protocolVersion": "2026-07-28"}},
    ]
    resps = {r["id"]: r for r in send_mcp(reqs)}
    assert resps[1]["result"]["serverInfo"]["name"] == "vibe-coding-engineering-system"
    assert resps[1]["result"]["protocolVersion"] == "2025-11-25"
    assert resps[8]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert PROTOCOL_VERSION in SUPPORTED_PROTOCOL_VERSIONS
    assert resps[9]["result"]["protocolVersion"] == "2026-07-28"
    tool_names = [t["name"] for t in resps[2]["result"]["tools"]]
    assert "vibe_map_project" in tool_names and "vibe_run_checks" in tool_names and len(tool_names) == 6
    assert json.loads(resps[3]["result"]["content"][0]["text"])["count"] == 29
    assert "secure-development" in json.loads(resps[4]["result"]["content"][0]["text"])["selected_skills"]
    assert json.loads(resps[5]["result"]["content"][0]["text"])["decision"] == "deny"
    assert "name: secure-development" in resps[6]["result"]["content"][0]["text"]
    assert resps[7]["result"] == {}

    # Test init_workspace scaffolding
    with tempfile.TemporaryDirectory() as tmp:
        init_res = init_workspace(tmp)
        assert init_res["status"] == "Passed"
        assert (Path(tmp) / "AGENTS.md").is_file()
        assert (Path(tmp) / ".agents" / "mcp_config.json").is_file()
        assert (Path(tmp) / ".agents" / "hooks.json").is_file()
        assert (Path(tmp) / "engine" / "mcp_server.py").is_file()
        assert (Path(tmp) / "engine" / "hooks" / "antigravity_adapter.py").is_file()
        skills_manifest = json.loads((Path(tmp) / ".agents" / "skills.json").read_text(encoding="utf-8"))
        assert skills_manifest["entries"][0]["path"] == ".agents/skills"
        assert (Path(tmp) / skills_manifest["entries"][0]["path"]).is_dir()

    # Test init_workspace merges into an existing project without overwriting user files
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / ".agents").mkdir()
        (root / ".agents" / "custom.txt").write_text("keep me", encoding="utf-8")
        (root / "opencode.jsonc").write_text('{ "model": "custom" }\n', encoding="utf-8")
        init_res = init_workspace(tmp)
        assert init_res["status"] == "Passed"
        assert (root / ".agents" / "custom.txt").read_text(encoding="utf-8") == "keep me"
        assert (root / ".agents" / "hooks.json").is_file()
        assert (root / ".agents" / "skills" / "secure-development" / "SKILL.md").is_file()
        assert (root / "opencode.jsonc").read_text(encoding="utf-8") == '{ "model": "custom" }\n'
        assert any("opencode.jsonc" in note for note in init_res["notes"])

    # Test global installation into an isolated HOME without touching real user configs
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        (home / ".gemini" / "config").mkdir(parents=True)
        (home / ".gemini" / "config" / "hooks.json").write_text(
            json.dumps({"user-existing-hook": {"enabled": True}}), encoding="utf-8"
        )
        res = install_global(home=home)
        assert res["status"] == "Passed"
        assert (home / ".agents" / "skills" / "secure-development" / "SKILL.md").is_file()
        global_engine = home / ".local" / "share" / "vibe-coding-engineering-system" / "engine"
        assert (global_engine / "hooks" / "antigravity_adapter.py").is_file()
        assert (global_engine / "mcp_server.py").is_file()
        hooks = json.loads((home / ".gemini" / "config" / "hooks.json").read_text(encoding="utf-8"))
        assert "user-existing-hook" in hooks
        assert str(global_engine / "hooks" / "antigravity_adapter.py") in hooks["vibe-safety-gate"]["PreToolUse"][0]["hooks"][0]["command"]
        mcp = json.loads((home / ".gemini" / "config" / "mcp_config.json").read_text(encoding="utf-8"))
        assert mcp["mcpServers"]["vibe-engineering"]["args"] == [str(global_engine / "mcp_server.py")]
        assert (home / ".gemini" / "config" / "rules" / "auto-engineering.md").is_file()
        assert (home / ".config" / "opencode" / "plugins" / "vibe-engineering" / "index.ts").is_file()
        assert (home / ".config" / "opencode" / "AGENTS.md").is_file()
        oconfig = json.loads((home / ".config" / "opencode" / "opencode.jsonc").read_text(encoding="utf-8"))
        assert oconfig["mcp"]["vibe-engineering"]["command"][1] == str(global_engine / "mcp_server.py")
        assert "permissions" in oconfig

    # Check pyproject.toml exists and parses if tomllib available
    pyproject = ROOT / "pyproject.toml"
    assert pyproject.is_file()
    if sys.version_info >= (3, 11):
        import tomllib
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        assert "vibe-eng" in data["project"]["scripts"]
        assert "vibe-mcp" in data["project"]["scripts"]
        assert "vibe-init" in data["project"]["scripts"]

    print(json.dumps({
        "status": "Passed",
        "mcp_tools_verified": len(tool_names),
        "pip_entrypoints": ["vibe-eng", "vibe-mcp", "vibe-init"],
        "init_workspace_verified": True,
    }, indent=2))


if __name__ == "__main__":
    main()
