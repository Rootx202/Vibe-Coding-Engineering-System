#!/usr/bin/env python3
"""Unified CLI for the Vibe Coding Engineering System (supports pip install entrypoints)."""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.core.assets import installed_asset_roots
from engine.core.checks import run_tier
from engine.core.project_mapper import build_project_maps
from engine.core.router import route_skills


def _copy_missing_tree(src: Path, dst: Path) -> int:
    """Copy files from src into dst without overwriting existing paths; returns copied file count."""
    if not dst.exists():
        if src.is_dir():
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            return sum(1 for p in dst.rglob("*") if p.is_file())
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            return 1
        return 0
    if src.is_dir() and dst.is_dir():
        copied = 0
        for child in sorted(src.iterdir()):
            if child.name == "__pycache__" or child.suffix == ".pyc":
                continue
            copied += _copy_missing_tree(child, dst / child.name)
        return copied
    return 0


def _asset_root() -> Path:
    if (ROOT / "AGENTS.md").is_file() and (ROOT / ".agents").is_dir():
        return ROOT
    installed_roots = installed_asset_roots()
    return next(
        (root for root in installed_roots if (root / "AGENTS.md").is_file() and (root / ".agents").is_dir()),
        installed_roots[0] if installed_roots else ROOT,
    )


def init_workspace(target_dir: str = ".") -> dict:
    """Initialize AGENTS.md, GEMINI.md, .agents/, .opencode/, and opencode.jsonc in target_dir."""
    assets = _asset_root()
    if not (assets / "AGENTS.md").is_file() or not (assets / ".agents").is_dir():
        return {
            "status": "Blocked",
            "reason": "Packaged Vibe assets are missing; reinstall the package or use the repository checkout.",
        }

    target = Path(target_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    skipped = []
    notes = []
    for item in ("AGENTS.md", "GEMINI.md", "opencode.jsonc", ".agents", ".opencode", "engine"):
        src = assets / item if item != "engine" else PACKAGE_ROOT
        dst = target / item
        if not src.exists():
            continue
        existed = dst.exists()
        if _copy_missing_tree(src, dst):
            copied.append(item)
        else:
            skipped.append(item)
        if existed and item in ("opencode.jsonc", "AGENTS.md"):
            notes.append(f"{item} already existed and was left untouched; merge the Vibe settings manually if missing.")
    return {
        "status": "Passed",
        "target": str(target),
        "copied": copied,
        "skipped_existing": skipped,
        "notes": notes,
    }


def _copy_overwrite_tree(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    elif src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def _load_json_object(path: Path, notes: list):
    if not path.exists():
        return {}, True
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data, True
    except Exception as exc:
        notes.append(f"{path} is not valid JSON ({exc}); left untouched.")
    else:
        notes.append(f"{path} is not a JSON object; left untouched.")
    return {}, False


def _rewrite_hook_commands(hooks: dict, adapter: Path) -> dict:
    command = f'python3 "{adapter}"'
    updated = json.loads(json.dumps(hooks))
    for hook in updated.values():
        if not isinstance(hook, dict):
            continue
        for handlers in hook.values():
            if not isinstance(handlers, list):
                continue
            for entry in handlers:
                if not isinstance(entry, dict):
                    continue
                targets = entry.get("hooks", [entry]) if isinstance(entry.get("hooks"), list) else [entry]
                for handler in targets:
                    if isinstance(handler, dict) and "command" in handler:
                        handler["command"] = command
    return updated


def install_global(home: Path = None) -> dict:
    """Install Vibe skills, engine, and platform configs globally for the current user."""
    assets = _asset_root()
    if not (assets / "AGENTS.md").is_file() or not (assets / ".agents").is_dir():
        return {
            "status": "Blocked",
            "reason": "Packaged Vibe assets are missing; reinstall the package or use the repository checkout.",
        }

    home = (home or Path.home()).resolve()
    data_root = home / ".local" / "share" / "vibe-coding-engineering-system"
    engine_dst = data_root / "engine"
    _copy_overwrite_tree(PACKAGE_ROOT, engine_dst)
    adapter = engine_dst / "hooks" / "antigravity_adapter.py"
    mcp_server = engine_dst / "mcp_server.py"

    installed = ["engine"]
    notes: list = []

    # Shared cross-tool global skills (OpenCode + Antigravity both scan ~/.agents/skills).
    skills_dst = home / ".agents" / "skills"
    if _copy_missing_tree(assets / ".agents" / "skills", skills_dst):
        installed.append(".agents/skills")

    # Antigravity global customizations.
    antigravity_cfg = home / ".gemini" / "config"
    rules_dst = antigravity_cfg / "rules" / "auto-engineering.md"
    rules_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(assets / ".agents" / "rules" / "auto-engineering.md", rules_dst)
    installed.append(".gemini/config/rules/auto-engineering.md")

    hooks_src = json.loads((assets / ".agents" / "hooks.json").read_text(encoding="utf-8"))
    hooks_path = antigravity_cfg / "hooks.json"
    hooks_data, hooks_ok = _load_json_object(hooks_path, notes)
    if hooks_ok:
        hooks_data.update(_rewrite_hook_commands(hooks_src, adapter))
        hooks_path.parent.mkdir(parents=True, exist_ok=True)
        hooks_path.write_text(json.dumps(hooks_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        installed.append(".gemini/config/hooks.json")

    mcp_path = antigravity_cfg / "mcp_config.json"
    mcp_data, mcp_ok = _load_json_object(mcp_path, notes)
    if mcp_ok:
        servers = mcp_data.setdefault("mcpServers", {})
        if isinstance(servers, dict):
            servers["vibe-engineering"] = {"command": "python3", "args": [str(mcp_server)], "env": {}}
            mcp_path.write_text(json.dumps(mcp_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            installed.append(".gemini/config/mcp_config.json")
        else:
            notes.append(f"{mcp_path} has a non-object mcpServers value; left untouched.")

    # OpenCode global plugin and instructions.
    opencode_cfg = home / ".config" / "opencode"
    _copy_overwrite_tree(assets / ".opencode" / "plugins" / "vibe-engineering", opencode_cfg / "plugins" / "vibe-engineering")
    installed.append(".config/opencode/plugins/vibe-engineering")

    instructions_path = opencode_cfg / "AGENTS.md"
    marker = "Vibe Coding Engineering System"
    if not instructions_path.exists():
        instructions_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(assets / "AGENTS.md", instructions_path)
        installed.append(".config/opencode/AGENTS.md")
    else:
        existing = instructions_path.read_text(encoding="utf-8")
        if marker not in existing:
            with instructions_path.open("a", encoding="utf-8") as handle:
                handle.write(f"\n\n<!-- {marker} -->\nFollow the global Vibe Coding Engineering System rules and skills in ~/.agents/skills.\n")
            installed.append(".config/opencode/AGENTS.md (appended)")
        else:
            notes.append(f"{instructions_path} already references Vibe; left untouched.")

    opencode_config = opencode_cfg / "opencode.jsonc"
    alt_config = opencode_cfg / "opencode.json"
    if not opencode_config.exists() and not alt_config.exists():
        raw = (assets / "opencode.jsonc").read_text(encoding="utf-8")
        config = json.loads(re.sub(r",(\s*[}\]])", r"\1", raw))
        config.setdefault("mcp", {}).setdefault("vibe-engineering", {})
        config["mcp"]["vibe-engineering"].update({
            "type": "local",
            "command": ["python3", str(mcp_server)],
            "enabled": True,
        })
        config["mcp"]["vibe-engineering"].pop("cwd", None)
        opencode_config.parent.mkdir(parents=True, exist_ok=True)
        opencode_config.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        installed.append(".config/opencode/opencode.jsonc")
    else:
        notes.append("Existing global OpenCode config detected; merge the MCP server/permissions manually if missing.")

    return {
        "status": "Passed",
        "scope": "global",
        "home": str(home),
        "installed": installed,
        "notes": notes,
    }


def _run_init(args) -> None:
    result = install_global() if getattr(args, "global_install", False) else init_workspace(args.path)
    print(json.dumps(result, indent=2, ensure_ascii=False))


def init_cli() -> None:
    parser = argparse.ArgumentParser(description="Initialize Vibe Coding Engineering System in a project (or globally)")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--global", dest="global_install", action="store_true", help="Install globally for the current user")
    _run_init(parser.parse_args())


def main() -> None:
    parser = argparse.ArgumentParser(description="Vibe Coding Engineering System CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_map = sub.add_parser("map", help="Build all 10 project intelligence maps")
    p_map.add_argument("path", nargs="?", default=".")

    p_route = sub.add_parser("route", help="Route task to minimal relevant skills")
    p_route.add_argument("prompt")
    p_route.add_argument("--files", nargs="*", default=[])

    p_chk = sub.add_parser("check", help="Run multi-tier validation checks")
    p_chk.add_argument("--tier", choices=["fast", "targeted", "full", "security", "release"], default="fast")
    p_chk.add_argument("--path", default=".")
    p_chk.add_argument("--no-cache", action="store_true")

    p_init = sub.add_parser("init", help="Copy Vibe rules, skills, hooks & MCP configs into a target project (or globally)")
    p_init.add_argument("path", nargs="?", default=".")
    p_init.add_argument("--global", dest="global_install", action="store_true", help="Install globally for the current user")

    sub.add_parser("mcp", help="Run the MCP stdio JSON-RPC 2.0 server")

    args = parser.parse_args()
    if args.cmd == "map":
        res = build_project_maps(Path(args.path).resolve())
        print(json.dumps({"status": "Passed", "maps_generated": 10, "findings": res["security_risk_map"]["total_findings"]}, indent=2))
    elif args.cmd == "route":
        print(json.dumps(route_skills(args.prompt, args.files), indent=2, ensure_ascii=False))
    elif args.cmd == "check":
        res = run_tier(Path(args.path).resolve(), tier=args.tier, use_cache=not args.no_cache)
        print(json.dumps(res.to_dict(), indent=2, ensure_ascii=False, default=str))
    elif args.cmd == "init":
        _run_init(args)
    elif args.cmd == "mcp":
        from engine.mcp_server import main as mcp_main
        mcp_main()


if __name__ == "__main__":
    main()
