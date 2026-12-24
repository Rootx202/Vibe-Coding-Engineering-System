#!/usr/bin/env python3
"""Official Google Antigravity CLI hook adapter (stdin JSON -> stdout JSON).

IMPORTANT: Per official Antigravity docs, user/workspace hooks fail open on
non-zero exit, crashes, or timeouts. Safety gates MUST wrap all errors and
exit 0 with {"decision": "deny", "reason": "..."}.
"""
import json
import sys
from pathlib import Path

# Add repo root to sys.path
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _workspace_cwd(payload: dict) -> Path:
    raw = payload.get("cwd")
    if not raw:
        workspaces = payload.get("workspacePaths") or []
        raw = workspaces[0] if isinstance(workspaces, list) and workspaces else "."
    return Path(str(raw))


def _resolve_target(cwd: Path, target: str) -> Path:
    path = Path(target)
    return path if path.is_absolute() else cwd / path


def handle_event(payload: dict) -> dict:
    # Lazy imports: an import error must still be caught by main() and fail closed.
    from engine.core.checks import run_tier
    from engine.core.logger import AuditLogger, redact_secrets
    from engine.hooks.policy import evaluate_tool_call

    event = payload.get("hookEventName", "")
    cwd = _workspace_cwd(payload)
    logger = AuditLogger(cwd)

    if event == "SessionStart":
        map_file = cwd / ".vibe" / "maps" / "project_intelligence_map.json"
        if not map_file.is_file():
            msg = "AUTO-ENGINEERING MODE active. No project map found yet — run project-intelligence-mapping first."
        else:
            msg = "AUTO-ENGINEERING MODE active. Project intelligence map detected and ready."
        logger.log(event, "antigravity", "Passed", {"map_exists": map_file.is_file()})
        return {
            "injectSteps": [
                {"systemMessage": {"systemMessage": msg, "metadata": {"source": "vibe-engineering"}}}
            ]
        }

    if event == "PreToolUse":
        tool_call = payload.get("toolCall")
        if not isinstance(tool_call, dict) or not tool_call.get("name"):
            reason = "Malformed PreToolUse payload (missing toolCall); blocked fail-closed."
            logger.log(event, "antigravity", "deny", {"reason": reason})
            return {"decision": "deny", "reason": reason}
        tool_name = tool_call.get("name", "")
        args = tool_call.get("args") or {}
        if not isinstance(args, dict):
            return {"decision": "deny", "reason": "Malformed tool arguments; blocked fail-closed."}
        decision, reason = evaluate_tool_call(tool_name, {**args, "_cwd": str(cwd)})
        logger.log(event, "antigravity", decision, {"tool": tool_name, "reason": reason})
        if decision == "deny":
            return {"decision": "deny", "reason": reason}
        if decision == "ask":
            return {"decision": "ask", "reason": reason}
        return {"decision": "allow"}

    if event == "PostToolUse":
        result_text = str(payload.get("result") or "")
        redacted = redact_secrets(result_text)
        tool_call = payload.get("toolCall") or {}
        tool_name = tool_call.get("name", "")
        args = tool_call.get("args") or {}
        target = args.get("Path") or args.get("filePath") or args.get("path")
        if tool_name in ("write_file", "edit_file") and target:
            resolved = _resolve_target(cwd, str(target))
            if resolved.is_file():
                chk = run_tier(cwd, tier="fast", files=[resolved], use_cache=True)
                logger.log(event, "antigravity", chk.status, {"file": str(resolved), "summary": chk.summary})
        if redacted != result_text:
            logger.log(event, "antigravity", "Redacted", {"tool": tool_name})
            return {"overwriteResult": redacted}
        return {}

    if event == "Stop":
        # Guard against infinite continuation loops per official docs
        if payload.get("continuationActive", False):
            logger.log(event, "antigravity", "Passed", {"note": "Continuation already active; allowing stop"})
            return {"decision": "allow"}
        if payload.get("fullyIdle") is False:
            logger.log(event, "antigravity", "Passed", {"note": "Background tasks still running; allowing stop"})
            return {"decision": "allow"}
        chk = run_tier(cwd, tier="release", use_cache=True)
        logger.log(event, "antigravity", chk.status, {"summary": chk.summary})
        if chk.status == "Failed":
            return {
                "decision": "continue",
                "reason": f"Vibe Stop Gate failed: {chk.summary}. Fix critical/syntax issues before stopping.",
            }
        return {"decision": "allow"}

    return {}


def main() -> None:
    event_hint = ""
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            raise ValueError("Hook payload must be a JSON object")
        event_hint = payload.get("hookEventName", "")
        out = handle_event(payload)
        sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
        sys.exit(0)
    except Exception as exc:
        # FAIL CLOSED with exit 0 for PreToolUse safety gates!
        if event_hint == "PreToolUse" or not event_hint:
            fallback = {"decision": "deny", "reason": f"Vibe safety gate internal error (fail-closed): {exc}"}
        else:
            fallback = {}
        sys.stdout.write(json.dumps(fallback, ensure_ascii=False) + "\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
