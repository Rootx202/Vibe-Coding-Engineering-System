#!/usr/bin/env python3
"""Unified CLI for the Vibe Coding Engineering System (supports pip install entrypoints)."""
import argparse
import json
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


def init_cli() -> None:
    parser = argparse.ArgumentParser(description="Initialize Vibe Coding Engineering System in a project")
    parser.add_argument("path", nargs="?", default=".")
    args = parser.parse_args()
    print(json.dumps(init_workspace(args.path), indent=2, ensure_ascii=False))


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

    p_init = sub.add_parser("init", help="Copy Vibe rules, skills, hooks & MCP configs into a target project")
    p_init.add_argument("path", nargs="?", default=".")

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
        print(json.dumps(init_workspace(args.path), indent=2, ensure_ascii=False))
    elif args.cmd == "mcp":
        from engine.mcp_server import main as mcp_main
        mcp_main()


if __name__ == "__main__":
    main()
