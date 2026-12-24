#!/usr/bin/env python3
"""CLI JSON bridge called by the OpenCode V2 TypeScript server plugin."""
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def main() -> None:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        action = payload.get("action", "")
        cwd = Path(payload.get("cwd") or ".")
        from engine.core.checks import run_tier
        from engine.core.logger import AuditLogger
        from engine.core.router import route_skills
        from engine.hooks.policy import evaluate_tool_call

        logger = AuditLogger(cwd)

        if action == "before_tool":
            tool = payload.get("tool", "")
            args = payload.get("input")
            policy_args = {**args, "_cwd": str(cwd)} if isinstance(args, dict) else {"_cwd": str(cwd)}
            decision, reason = evaluate_tool_call(tool, policy_args)
            logger.log("execute.before", "opencode", decision, {"tool": tool, "reason": reason})
            print(json.dumps({"decision": decision, "reason": reason}))
            return

        if action == "after_tool":
            tool = payload.get("tool", "")
            args = payload.get("input") if isinstance(payload.get("input"), dict) else {}
            target = args.get("filePath") or args.get("path")
            result = {"status": "Passed", "summary": "No file check triggered"}
            if target:
                target_path = Path(str(target))
                if not target_path.is_absolute():
                    target_path = cwd / target_path
                if target_path.is_file():
                    chk = run_tier(cwd, tier="fast", files=[target_path], use_cache=True)
                    result = chk.to_dict()
                    logger.log("execute.after", "opencode", chk.status, {"file": str(target_path), "summary": chk.summary})
            print(json.dumps(result, default=str))
            return

        if action == "route":
            res = route_skills(payload.get("prompt", ""), payload.get("changed_files", []))
            print(json.dumps(res, ensure_ascii=False))
            return

        print(json.dumps({"status": "Not Applicable", "reason": f"Unknown action: {action}"}))
    except Exception as exc:
        print(json.dumps({"decision": "deny", "reason": f"OpenCode bridge error (fail-closed): {exc}"}))


if __name__ == "__main__":
    main()
