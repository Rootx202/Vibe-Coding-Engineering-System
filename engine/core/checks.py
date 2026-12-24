"""Multi-tier validation engine: Fast, Targeted, Full, Security Gate, Release Gate."""
import ast
import os
import subprocess
import time
import tokenize
from pathlib import Path
from typing import List
from .cache import ValidationCache
from .security_scanner import scan_paths
from .status import CheckResult, CheckStatus

IGNORED_DIRS = {".git", ".vibe", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", ".next"}


def _is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


def get_changed_files(project_root: Path) -> List[Path]:
    project_root = project_root.resolve()
    files = set()
    try:
        diff = subprocess.run(
            ["git", "diff", "--name-only", "-z", "HEAD", "--"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if diff.returncode == 0:
            files.update(project_root / name for name in diff.stdout.split("\0") if name)
    except Exception:
        pass

    try:
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard", "-z"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if untracked.returncode == 0:
            files.update(project_root / name for name in untracked.stdout.split("\0") if name)
    except Exception:
        pass

    return sorted(p for p in files if p.is_file() and _is_inside(p, project_root))


def run_tier(project_root: Path, tier: str = "fast", files: List[Path] = None, use_cache: bool = True) -> CheckResult:
    """Execute validation tier with incremental caching and strict status reporting."""
    project_root = project_root.resolve()
    t0 = time.perf_counter()
    cache = ValidationCache(project_root)

    if files is None:
        if tier in ("fast", "targeted"):
            files = get_changed_files(project_root)
        else:
            files = []
            for dirpath, dirnames, filenames in os.walk(project_root):
                dirnames[:] = sorted(name for name in dirnames if name not in IGNORED_DIRS)
                files.extend(Path(dirpath) / name for name in filenames if not name.endswith(".pyc"))

    normalized_files = []
    for path in files:
        candidate = path if path.is_absolute() else project_root / path
        if candidate.is_file() and _is_inside(candidate, project_root):
            normalized_files.append(candidate.resolve())
    files = sorted(set(normalized_files))

    if not files:
        return CheckResult(
            name=f"{tier}_checks",
            tier=tier,
            status=CheckStatus.NOT_APPLICABLE.value,
            duration_ms=round((time.perf_counter() - t0) * 1000, 2),
            summary="No target files detected for this validation tier.",
        )

    cache_key = cache.key_for(tier, files)
    if use_cache:
        hit = cache.get(cache_key)
        if hit:
            return CheckResult(
                name=f"{tier}_checks",
                tier=tier,
                status=hit["status"],
                duration_ms=round((time.perf_counter() - t0) * 1000, 2),
                summary=hit["summary"] + " (cached)",
                cached=True,
                findings=hit.get("findings", []),
            )

    errors: List[str] = []
    # Fast syntax verification for Python files
    for f in files:
        if f.suffix == ".py":
            try:
                with tokenize.open(str(f)) as source:
                    ast.parse(source.read(), filename=str(f))
            except (SyntaxError, UnicodeError, OSError) as exc:
                message = exc.msg if isinstance(exc, SyntaxError) else str(exc)
                errors.append(f"Syntax error in {f.name}: {message}")

    findings = scan_paths(files, project_root)
    critical_or_high = [f for f in findings if f.severity in ("critical", "high")]

    if errors or (tier in ("security", "release") and critical_or_high):
        status = CheckStatus.FAILED.value
    elif findings:
        status = CheckStatus.NEEDS_REVIEW.value
    else:
        status = CheckStatus.PASSED.value

    summary = (
        f"Static checks only: scanned {len(files)} file(s), found {len(errors)} syntax error(s) "
        f"and {len(findings)} finding(s) ({len(critical_or_high)} critical/high); "
        "project tests and builds were not run."
    )
    result = CheckResult(
        name=f"{tier}_checks",
        tier=tier,
        status=status,
        duration_ms=round((time.perf_counter() - t0) * 1000, 2),
        summary=summary,
        cached=False,
        findings=findings,
        errors=errors,
    )

    if use_cache and status == CheckStatus.PASSED.value:
        cache.set(cache_key, {
            "status": status,
            "summary": summary,
            "findings": [],
        })
    return result
