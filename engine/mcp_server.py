#!/usr/bin/env python3
"""Zero-dependency MCP (Model Context Protocol) stdio server for Vibe Coding Engineering System.

Works directly with Google Antigravity CLI (.agents/mcp_config.json),
OpenCode, Claude Desktop, and any standard MCP client over stdio JSON-RPC 2.0.
"""
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.core.checks import run_tier
from engine.core.assets import installed_asset_roots
from engine.core.project_mapper import build_project_maps
from engine.core.router import SKILL_RULES, route_skills
from engine.hooks.policy import evaluate_tool_call

# Newest first. Keep this list to actual MCP specification revisions.
SUPPORTED_PROTOCOL_VERSIONS = ("2026-07-28", "2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
PROTOCOL_VERSION = "2025-11-25"
SERVER_INFO = {"name": "vibe-coding-engineering-system", "version": "1.2.0"}

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "vibe_map_project",
        "description": "Analyze real source code & ASTs to build/update all 10 project intelligence maps.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Project directory inside the MCP server working directory (default: '.')"}
            },
        },
    },
    {
        "name": "vibe_route_skills",
        "description": "Route a task prompt and optional changed files to the minimal set of relevant skills (AUTO-ENGINEERING MODE).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Task description"},
                "changed_files": {"type": "array", "items": {"type": "string"}, "description": "Optional list of changed file paths"},
                "max_skills": {"type": "integer", "description": "Maximum number of skills to select (default: 4)"},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "vibe_run_checks",
        "description": "Run multi-tier validation checks (fast, targeted, full, security, release) with incremental caching.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Project directory inside the MCP server working directory (default: '.')"},
                "tier": {"type": "string", "enum": ["fast", "targeted", "full", "security", "release"], "default": "fast"},
                "use_cache": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "vibe_check_safety_policy",
        "description": "Evaluate whether a proposed tool call (file read/write/edit or shell command) is allow, ask, or deny.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tool_name": {"type": "string", "description": "Tool name (e.g. run_command, read_file, shell)"},
                "args": {"type": "object", "description": "Tool arguments dictionary"},
            },
            "required": ["tool_name"],
        },
    },
    {
        "name": "vibe_list_skills",
        "description": "List all 29 registered Vibe Coding Engineering System skill IDs.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "vibe_get_skill",
        "description": "Read the SKILL.md content of a specific skill by ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "skill_id": {"type": "string", "description": "Skill directory name (e.g. secure-development)"}
            },
            "required": ["skill_id"],
        },
    },
]


def _skills_dir() -> Path:
    bases = [Path.cwd().resolve(), ROOT.resolve()] + installed_asset_roots()
    for base in bases:
        candidate = base / ".agents" / "skills"
        if not candidate.is_dir():
            continue
        try:
            candidate.resolve(strict=True).relative_to(base.resolve())
        except (OSError, ValueError):
            continue
        return candidate.resolve()
    return bases[-1] / ".agents" / "skills"


def _resolve_skill_file(skill_id: str) -> Path:
    skills_root = _skills_dir().resolve(strict=True)
    skill_file = (skills_root / skill_id / "SKILL.md").resolve(strict=True)
    try:
        skill_file.relative_to(skills_root)
    except ValueError as exc:
        raise ValueError("Skill file is outside the configured skills directory") from exc
    return skill_file


def _resolve_project_path(value: Any) -> Path:
    """Resolve a requested project directory without allowing traversal outside cwd."""
    if value is not None and not isinstance(value, str):
        raise ValueError("Project path must be a string")
    root = Path.cwd().resolve()
    requested = Path(value or ".")
    target = (requested if requested.is_absolute() else root / requested).resolve(strict=True)
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise ValueError("Project path must be inside the MCP server working directory") from exc
    if not target.is_dir():
        raise ValueError("Project path must be an existing directory")
    return target


def _resolve_artifact_path(project_root: Path, *parts: str) -> Path:
    root = project_root.resolve()
    artifact = root
    for part in parts:
        artifact = artifact / part
        if artifact.is_symlink():
            raise ValueError("Generated artifact paths must not traverse symlinks")
    artifact = artifact.resolve()
    try:
        artifact.relative_to(root)
    except ValueError as exc:
        raise ValueError("Generated artifacts must remain inside the project directory") from exc
    return artifact


def handle_tool_call(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "vibe_map_project":
        target = _resolve_project_path(args.get("path"))
        map_dir = _resolve_artifact_path(target, ".vibe", "maps")
        maps = build_project_maps(target, output_dir=map_dir)
        summary = {
            "status": "Passed",
            "maps_generated": 10,
            "output_file": str(target / ".vibe" / "maps" / "project_intelligence_map.json"),
            "total_findings": maps["security_risk_map"]["total_findings"],
            "by_severity": maps["security_risk_map"]["by_severity"],
            "analysis_duration_ms": maps["analysis_duration_ms"],
        }
        return {"content": [{"type": "text", "text": json.dumps(summary, ensure_ascii=False, indent=2)}]}

    if name == "vibe_route_skills":
        res = route_skills(
            prompt=str(args.get("prompt", "")),
            changed_files=list(args.get("changed_files") or []),
            max_skills=int(args.get("max_skills") or 4),
        )
        return {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]}

    if name == "vibe_run_checks":
        target = _resolve_project_path(args.get("path"))
        tier = str(args.get("tier") or "fast")
        use_cache = bool(args.get("use_cache", True))
        res = run_tier(target, tier=tier, use_cache=use_cache)
        return {"content": [{"type": "text", "text": json.dumps(res.to_dict(), ensure_ascii=False, indent=2, default=str)}]}

    if name == "vibe_check_safety_policy":
        decision, reason = evaluate_tool_call(str(args.get("tool_name", "")), dict(args.get("args") or {}))
        return {"content": [{"type": "text", "text": json.dumps({"decision": decision, "reason": reason}, ensure_ascii=False, indent=2)}]}

    if name == "vibe_list_skills":
        skills = sorted(SKILL_RULES.keys())
        return {"content": [{"type": "text", "text": json.dumps({"count": len(skills), "skills": skills}, ensure_ascii=False, indent=2)}]}

    if name == "vibe_get_skill":
        sid = str(args.get("skill_id", "")).strip()
        if sid not in SKILL_RULES:
            return {"content": [{"type": "text", "text": "Invalid skill_id"}], "isError": True}
        try:
            skill_file = _resolve_skill_file(sid)
        except FileNotFoundError:
            return {"content": [{"type": "text", "text": f"Skill not found: {sid}"}], "isError": True}
        except (OSError, ValueError):
            return {"content": [{"type": "text", "text": "Skill file is outside the configured skills directory"}], "isError": True}
        return {"content": [{"type": "text", "text": skill_file.read_text(encoding="utf-8")}]}

    return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True}


def handle_request(req: Any) -> Optional[Dict[str, Any]]:
    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
        return {"jsonrpc": "2.0", "id": req.get("id") if isinstance(req, dict) else None,
                "error": {"code": -32600, "message": "Invalid Request"}}

    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid params"}}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        requested = params.get("protocolVersion")
        negotiated = requested if isinstance(requested, str) and requested in SUPPORTED_PROTOCOL_VERSIONS else PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": negotiated,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = params.get("name", "")
        arguments = params.get("arguments", {})
        if arguments is None:
            arguments = {}
        if not isinstance(name, str) or not name or not isinstance(arguments, dict):
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid params"}}
        try:
            result = handle_tool_call(name, arguments)
            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }

    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
