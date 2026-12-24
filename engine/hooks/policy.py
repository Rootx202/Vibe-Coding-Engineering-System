"""Centralized safety policy enforcing least privilege and secret protection."""
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PROTECTED_PATH_PATTERNS = [
    re.compile(r"(^|/)\.env($|\.(?!example$).+)"),
    re.compile(r"(^|/)\.git/"),
    re.compile(r"id_rsa|id_ed25519|\.pem$|\.key$|credentials\.json$"),
    re.compile(r"\.aws/credentials|\.ssh/"),
]

DESTRUCTIVE_CMD_PATTERNS = [
    (re.compile(r"\brm\s+-rf\b"), "Blocked destructive rm -rf command"),
    (re.compile(r"\bgit\s+push\s+.*--force\b|\bgit\s+push\s+-f\b"), "Force push is blocked by Vibe safety policy"),
    (re.compile(r"\bDROP\s+(TABLE|DATABASE)\b", re.I), "Destructive SQL DROP operation blocked"),
    (re.compile(r"\bchmod\s+-R?\s*777\b"), "Insecure chmod 777 blocked"),
    (re.compile(r"curl\s+[^|]+\|\s*(sh|bash)\b", re.I), "Remote pipe-to-shell execution blocked"),
    (re.compile(r"\bsudo\s+"), "Sudo commands are blocked by Vibe safety policy"),
]

ASK_CMD_PATTERNS = [
    (
        re.compile(
            r"\b(npm|pnpm|yarn|bun)\s+(?:--prefix\s+\S+\s+)?(install|ci|add)\b"
            r"|\bpip3?\s+install\b"
            r"|\bpython(?:3(?:\.\d+)?)?\s+-m\s+pip\s+install\b"
            r"|\buv\s+(pip\s+(install|sync)|add)\b"
            r"|\bpoetry\s+add\b"
            r"|\bpipenv\s+install\b"
        ),
        "Installing or syncing new dependencies requires review/approval",
    ),
    (re.compile(r"\bgit\s+reset\s+--hard\b"), "Hard git reset may discard user changes"),
]

PATH_TOOL_NAMES = ("write_file", "edit_file", "read_file", "read", "write", "edit", "patch", "apply_patch")


def _is_protected_text(value: str) -> bool:
    return any(pat.search(value) for pat in PROTECTED_PATH_PATTERNS)


def _path_variants(value: str, cwd: Optional[Path]) -> List[str]:
    """Return normalized lexical and symlink-resolved path candidates."""
    variants = [value]
    try:
        raw = Path(os.path.expanduser(value))
        absolute = raw if raw.is_absolute() else ((cwd or Path.cwd()) / raw)
        variants.append(str(absolute))
        normalized = Path(os.path.normpath(str(absolute)))
        variants.append(str(normalized))
        resolved = absolute.resolve()
        variants.append(str(resolved))
        # Basename catches symlink to e.g. root/.env
        variants.append(resolved.name)
    except (OSError, RuntimeError, ValueError):
        pass
    return variants


def _is_protected_path(value: str, cwd: Optional[Path] = None) -> bool:
    return any(_is_protected_text(candidate) for candidate in _path_variants(value, cwd))


def _extract_patch_paths(text: str) -> List[str]:
    """Extract touched file paths from unified/git/Codex-style patch text."""
    paths: List[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        candidate = ""
        if line.startswith(("+++ ", "--- ")):
            candidate = line[4:].split("\t")[0].strip()
        elif line.startswith("diff --git "):
            for part in line.split()[2:]:
                paths.append(re.sub(r"^[ab]/", "", part))
            continue
        elif line.startswith("*** ") and "File:" in line:
            candidate = line.split("File:", 1)[1].strip()
        elif line.startswith(("rename from ", "rename to ")):
            candidate = line.split(" ", 2)[2].strip()
        if candidate and candidate != "/dev/null":
            paths.append(re.sub(r"^[ab]/", "", candidate))
    return paths


def _extract_paths(tool_name: str, args: Dict[str, object]) -> List[str]:
    paths = [str(args[k]) for k in ("Path", "filePath", "path") if args.get(k)]
    if (tool_name or "").lower() in ("patch", "apply_patch"):
        text = "\n".join(str(args[k]) for k in ("patchText", "patch", "diff") if args.get(k))
        paths.extend(_extract_patch_paths(text))
    return paths


def _looks_like_path(token: str, cwd: Path) -> bool:
    if any(ch in token for ch in ("/", "\\", ".")):
        return True
    candidate = Path(token) if Path(token).is_absolute() else cwd / token
    return candidate.exists() or candidate.is_symlink()


def _shell_mentions_protected_path(cmd: str, cwd: Optional[Path]) -> Optional[str]:
    """Inspect shell tokens (including symlinks and sequential `cd` changes) for protected paths."""
    current_dir = cwd or Path.cwd()
    tokens = [raw.strip("\"'") for raw in re.findall(r"[^\s;|&<>()]+", cmd)]
    index = 0
    while index < len(tokens):
        token = tokens[index]
        index += 1
        if not token or token.startswith("-"):
            continue
        if token in ("cd", "pushd"):
            if index < len(tokens):
                target = tokens[index]
                index += 1
                if target and not target.startswith("-"):
                    current_dir = Path(target) if Path(target).is_absolute() else current_dir / target
            continue
        if not _looks_like_path(token, current_dir):
            continue
        if _is_protected_path(token, current_dir):
            return token
    return None


def evaluate_tool_call(tool_name: str, args: Dict[str, object]) -> Tuple[str, str]:
    """Return (decision, reason) where decision in allow | ask | deny."""
    t = (tool_name or "").lower()
    cwd_value = args.get("_cwd") if isinstance(args, dict) else None
    cwd = Path(str(cwd_value)) if cwd_value else None

    # Check file path protections (including paths embedded in patch payloads)
    if t in PATH_TOOL_NAMES:
        for path_val in _extract_paths(t, args):
            if _is_protected_path(path_val, cwd):
                return ("deny", f"Protected sensitive path blocked by Vibe safety policy: {path_val}")

    # Check shell command protections
    cmd = str(args.get("CommandLine") or args.get("command") or "")
    if cmd and t in ("run_command", "shell", "bash"):
        protected_ref = _shell_mentions_protected_path(cmd, cwd)
        if protected_ref:
            return ("deny", f"Shell command references protected path blocked by Vibe safety policy: {protected_ref}")
        for pat, reason in DESTRUCTIVE_CMD_PATTERNS:
            if pat.search(cmd):
                return ("deny", reason)
        for pat, reason in ASK_CMD_PATTERNS:
            if pat.search(cmd):
                return ("ask", reason)

    return ("allow", "Allowed by Vibe safety policy.")
