"""Real static security, reliability, and performance scanner."""
import re
from pathlib import Path
from typing import List, Set
from .status import Finding

SECRET_RULES = [
    ("SEC-SECRET-001", "critical", re.compile(r"AKIA[0-9A-Z]{16}"), "Hardcoded AWS access key detected", "Move credentials to environment variables or a secret manager."),
    ("SEC-SECRET-002", "critical", re.compile(r"sk-[a-zA-Z0-9_-]{20,}"), "Hardcoded API secret key detected", "Revoke this key immediately and load it from env."),
    ("SEC-SECRET-003", "critical", re.compile(r"ghp_[a-zA-Z0-9]{20,}"), "Hardcoded GitHub personal access token", "Revoke token and use short-lived OAuth/App tokens."),
    ("SEC-SECRET-004", "high", re.compile(r"(?i)(password|passwd|api_key|secret_key|jwt_secret)\s*=\s*['\"][^'\"]{6,}['\"]"), "Potential hardcoded secret or password", "Replace literal secret with os.environ / secret store."),
    ("SEC-SECRET-005", "critical", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "Private key committed in source file", "Remove private key from repo and rotate credentials."),
]

SQLI_RULES = [
    ("SEC-SQLI-001", "critical", re.compile(r"(?i)(execute|query)\s*\(\s*f['\"].*(select|insert|update|delete).*\{"), "SQL injection via f-string interpolation", "Use parameterized queries with bound placeholders."),
    ("SEC-SQLI-002", "critical", re.compile(r"(?i)(execute|query)\s*\([^\n]*(select|insert|update|delete)[^\n]*(\+|\.format\(|%)"), "SQL injection via string concatenation/formatting", "Use parameterized SQL queries instead of string concat."),
]

AUTH_RULES = [
    ("SEC-IDOR-001", "high", re.compile(r"(?i)@app\.(get|post|put|delete|patch)\(['\"]/.*\{(user_id|account_id|order_id|id)\}.*['\"]"), "Route takes resource ID; verify ownership/authorization check (IDOR risk)", "Enforce resource ownership check against authenticated principal."),
    ("SEC-AUTH-001", "high", re.compile(r"(?i)(is_admin\s*=\s*True|admin['\"]?\s*\)?\s*or\s+True|\bor\s+True\s*:|verify\s*=\s*False)"), "Weak or bypassed authorization/TLS verification", "Enforce strict server-side RBAC/ABAC and TLS verification."),
]

CONCURRENCY_RULES = [
    ("REL-RACE-001", "high", re.compile(r"(?i)(balance|stock|inventory|quota|count)['\"\]]*\s*[-+]=\s*"), "Potential non-atomic read-modify-write (race condition risk)", "Wrap update in DB transaction with SELECT FOR UPDATE or atomic SQL UPDATE."),
    ("REL-TX-001", "medium", re.compile(r"(?i)\.execute\s*\([^)]*\b(insert|update|delete)\b"), "Write query executed; verify explicit transaction & rollback handling", "Ensure atomic transaction commit/rollback on failure."),
]

PERF_RULES = [
    ("PERF-SQL-001", "medium", re.compile(r"(?i)select\s+\*\s+from\s+"), "SELECT * query without explicit columns/LIMIT", "Select only required columns and apply pagination/indexes."),
    ("PERF-N1-001", "medium", re.compile(r"(?i)for\s+\w+\s+in\s+.*:"), "Loop header checked for nested DB queries (N+1 scan)", "Use JOIN or batch fetching outside loops."),
]

DANGEROUS_CODE_RULES = [
    ("SEC-EXEC-001", "high", re.compile(r"\b(eval|exec)\s*\("), "Dynamic code execution via eval/exec", "Remove eval/exec; use safe parsers like ast.literal_eval."),
    ("SEC-CMD-001", "high", re.compile(r"subprocess\.(run|Popen|call)\([^)]*shell\s*=\s*True"), "Shell command execution with shell=True", "Pass command arguments as a list with shell=False."),
    ("SEC-DESER-001", "high", re.compile(r"pickle\.loads?\("), "Unsafe deserialization with pickle", "Use JSON or validated schema deserialization."),
]

VULN_DEP_PATTERNS = {
    "pyyaml": ("5.3", "CVE-2020-14343", "Upgrade pyyaml>=6.0.1"),
    "requests": ("2.25", "CVE-2023-32681", "Upgrade requests>=2.31.0"),
    "flask": ("1.1", "CVE-2023-30861", "Upgrade flask>=2.3.2"),
    "django": ("2.2", "Multiple CVEs", "Upgrade django>=4.2"),
    "lodash": ("4.17.15", "CVE-2020-8203", "Upgrade lodash>=4.17.21"),
    "jsonwebtoken": ("8.5.0", "CVE-2022-23529", "Upgrade jsonwebtoken>=9.0.0"),
}

SCAN_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".java", ".rb", ".php", ".sql", ".yml", ".yaml", ".env", ".json", ".toml", ".txt"}


def scan_file(path: Path, project_root: Path) -> List[Finding]:
    findings: List[Finding] = []
    if path.suffix.lower() not in SCAN_EXTS and not path.name.startswith(".env"):
        return findings
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return findings

    try:
        rel = str(path.relative_to(project_root))
    except ValueError:
        rel = str(path)

    lines = text.splitlines()

    # Check vulnerable dependencies in requirements.txt / package.json
    if path.name in ("requirements.txt", "package.json"):
        low = text.lower()
        for pkg, (bad_ver, cve, fix) in VULN_DEP_PATTERNS.items():
            if pkg in low and bad_ver in low:
                findings.append(Finding(
                    rule_id="SEC-DEP-001",
                    category="dependency",
                    severity="high",
                    file=rel,
                    line=1,
                    message=f"Potentially vulnerable dependency {pkg} ({bad_ver}) - {cve}",
                    recommendation=fix,
                    confidence="high",
                ))

    # Route-level IDOR heuristic (check if ownership/auth check appears nearby)
    for idx, line in enumerate(lines, start=1):
        # Secrets
        for rid, sev, pat, msg, rec in SECRET_RULES:
            if pat.search(line):
                findings.append(Finding(rid, "secret", sev, rel, idx, msg, rec, "high", "[REDACTED]"))
        # SQLi
        for rid, sev, pat, msg, rec in SQLI_RULES:
            if pat.search(line):
                findings.append(Finding(rid, "sqli", sev, rel, idx, msg, rec, "high", line.strip()[:100]))
        # Auth/TLS
        for rid, sev, pat, msg, rec in AUTH_RULES:
            if pat.search(line):
                window = "\n".join(lines[idx - 1: min(len(lines), idx + 15)]).lower()
                if rid == "SEC-IDOR-001":
                    if not any(tok in window for tok in ("current_user", "owner_id", "authorize", "check_permission", "req.user")):
                        findings.append(Finding(rid, "idor", sev, rel, idx, msg, rec, "medium", line.strip()[:100]))
                else:
                    findings.append(Finding(rid, "auth", sev, rel, idx, msg, rec, "high", line.strip()[:100]))
        # Dangerous code
        for rid, sev, pat, msg, rec in DANGEROUS_CODE_RULES:
            if pat.search(line):
                findings.append(Finding(rid, "security", sev, rel, idx, msg, rec, "high", line.strip()[:100]))
        # Race condition
        for rid, sev, pat, msg, rec in CONCURRENCY_RULES:
            if rid == "REL-RACE-001" and pat.search(line):
                window = "\n".join(lines[max(0, idx - 5): min(len(lines), idx + 5)]).lower()
                if not any(tok in window for tok in ("lock", "mutex", "for update", "atomic", "with_lock")):
                    findings.append(Finding(rid, "concurrency", sev, rel, idx, msg, rec, "medium", line.strip()[:100]))
            elif rid == "REL-TX-001" and pat.search(line):
                full_low = text.lower()
                if "with conn" not in full_low and "conn.rollback()" not in full_low:
                    findings.append(Finding(rid, "transaction", sev, rel, idx, msg, rec, "medium", line.strip()[:100]))
        # Performance
        for rid, sev, pat, msg, rec in PERF_RULES:
            if rid == "PERF-SQL-001" and pat.search(line):
                if "limit" not in line.lower():
                    findings.append(Finding(rid, "performance", sev, rel, idx, msg, rec, "medium", line.strip()[:100]))
            elif rid == "PERF-N1-001" and pat.search(line):
                body = "\n".join(lines[idx: min(len(lines), idx + 6)]).lower()
                if ".execute(" in body or ".query(" in body:
                    findings.append(Finding(rid, "performance", sev, rel, idx, "Potential N+1 database query inside loop", "Batch fetch with IN (...) or JOIN outside the loop.", "high", line.strip()[:100]))

    # Duplicate code block detection (3+ identical non-trivial lines repeated in same file)
    seen_blocks = {}
    for i in range(len(lines) - 3):
        block = tuple(l.strip() for l in lines[i:i + 4] if l.strip() and not l.strip().startswith("#"))
        if len(block) >= 3 and sum(len(x) for x in block) >= 60:
            if block in seen_blocks:
                findings.append(Finding(
                    rule_id="QUAL-DUP-001",
                    category="duplication",
                    severity="low",
                    file=rel,
                    line=i + 1,
                    message=f"Duplicate code block detected (first seen at line {seen_blocks[block]})",
                    recommendation="Extract duplicated logic into a reusable helper function.",
                    confidence="medium",
                ))
                break
            seen_blocks[block] = i + 1

    return findings


def scan_paths(paths: List[Path], project_root: Path) -> List[Finding]:
    all_findings: List[Finding] = []
    seen: Set[str] = set()
    for p in paths:
        if p.is_file():
            for f in scan_file(p, project_root):
                key = f"{f.rule_id}:{f.file}:{f.line}"
                if key not in seen:
                    seen.add(key)
                    all_findings.append(f)
    return all_findings
