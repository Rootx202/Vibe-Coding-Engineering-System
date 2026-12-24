"""Structured JSONL audit logger with automatic secret redaction."""
import json
import re
import time
from pathlib import Path
from typing import Any, Dict

REDACT_PATTERNS = [
    re.compile(r"(AKIA[0-9A-Z]{16})"),
    re.compile(r"(sk-[a-zA-Z0-9_-]{20,})"),
    re.compile(r"(ghp_[a-zA-Z0-9]{20,})"),
    re.compile(r"(AIza[0-9A-Za-z_-]{35})"),
    re.compile(r"(?i)(password|secret|api[_-]?key|token|passwd)(\s*[:=]\s*['\"]?)([^'\"\s,;}{]{6,})"),
]


def redact_secrets(text: str) -> str:
    if not text:
        return text
    out = text
    for pat in REDACT_PATTERNS:
        if pat.groups == 3:
            out = pat.sub(r"\1\2[REDACTED]", out)
        else:
            out = pat.sub("[REDACTED]", out)
    return out


class AuditLogger:
    def __init__(self, project_root: Path):
        self.log_dir = project_root / ".vibe" / "logs"
        self.log_file = self.log_dir / "audit.jsonl"

    def log(self, event: str, platform: str, status: str, details: Dict[str, Any]) -> None:
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            safe_details = json.loads(redact_secrets(json.dumps(details, ensure_ascii=False, default=str)))
            entry = {
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "platform": platform,
                "event": event,
                "status": status,
                "details": safe_details,
            }
            with self.log_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception:
            pass
