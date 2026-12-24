"""Incremental validation cache invalidated on file/config/dependency changes."""
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

CONFIG_FILES = (
    "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "pyproject.toml", "requirements.txt", "poetry.lock", "Pipfile.lock",
    "Cargo.toml", "Cargo.lock", "go.mod", "go.sum",
    "tsconfig.json", "eslint.config.js", ".eslintrc.json", "opencode.jsonc",
    ".agents/hooks.json",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    try:
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return "MISSING"


def compute_env_fingerprint(project_root: Path) -> str:
    h = hashlib.sha256()
    for rel in sorted(CONFIG_FILES):
        p = project_root / rel
        if p.is_file():
            h.update(rel.encode("utf-8"))
            h.update(sha256_file(p).encode("utf-8"))
    engine_dir = Path(__file__).resolve().parent
    for name in ("cache.py", "checks.py", "security_scanner.py", "status.py"):
        engine_file = engine_dir / name
        h.update(name.encode("utf-8"))
        h.update(sha256_file(engine_file).encode("utf-8"))
    return h.hexdigest()[:16]


class ValidationCache:
    def __init__(self, project_root: Path):
        self.project_root = project_root.resolve()
        self.cache_path = self.project_root / ".vibe" / "cache" / "checks.json"
        self.env_fp = compute_env_fingerprint(project_root)
        self._data: Dict[str, Any] = self._load()

    def _cache_is_inside_project(self) -> bool:
        current = self.project_root
        for component in (".vibe", "cache", "checks.json"):
            current = current / component
            if current.is_symlink():
                return False
        try:
            self.cache_path.resolve().relative_to(self.project_root)
            return True
        except (OSError, ValueError):
            return False

    def _load(self) -> Dict[str, Any]:
        if self._cache_is_inside_project() and self.cache_path.is_file():
            try:
                data = json.loads(self.cache_path.read_text(encoding="utf-8"))
                if data.get("env_fingerprint") == self.env_fp:
                    return data
            except Exception:
                pass
        return {"env_fingerprint": self.env_fp, "entries": {}}

    def key_for(self, check_name: str, files: Iterable[Path]) -> str:
        h = hashlib.sha256()
        h.update(check_name.encode("utf-8"))
        h.update(self.env_fp.encode("utf-8"))
        for f in sorted(set(files)):
            try:
                rel = str(f.relative_to(self.project_root))
            except ValueError:
                rel = str(f)
            h.update(rel.encode("utf-8"))
            h.update(sha256_file(f).encode("utf-8"))
        return h.hexdigest()

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        return self._data.get("entries", {}).get(key)

    def set(self, key: str, value: Dict[str, Any]) -> None:
        if not self._cache_is_inside_project():
            return
        self._data.setdefault("entries", {})[key] = value
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            if not self._cache_is_inside_project():
                return
            self.cache_path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")
        except OSError:
            pass
