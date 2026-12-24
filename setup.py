"""Include Vibe instruction, skill, and plugin assets in wheel installations."""
from pathlib import Path
from setuptools import setup

ROOT = Path(__file__).resolve().parent
ASSET_ROOTS = ("AGENTS.md", "GEMINI.md", "opencode.jsonc", ".agents", ".opencode")


def collect_data_files():
    grouped = {}
    for relative_root in ASSET_ROOTS:
        source = ROOT / relative_root
        if source.is_file() and not source.is_symlink():
            grouped.setdefault("share/vibe-coding-engineering-system", []).append(relative_root)
        elif source.is_dir() and not source.is_symlink():
            for path in sorted(source.rglob("*")):
                if path.is_symlink() or not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                    continue
                relative_parent = path.parent.relative_to(ROOT)
                destination = Path("share/vibe-coding-engineering-system") / relative_parent
                grouped.setdefault(str(destination), []).append(str(path.relative_to(ROOT)))
    return sorted((destination, files) for destination, files in grouped.items())


setup(data_files=collect_data_files())
