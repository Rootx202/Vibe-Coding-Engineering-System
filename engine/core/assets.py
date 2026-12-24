"""Locate packaged Vibe assets across active and per-user install schemes."""
import sysconfig
from pathlib import Path
from typing import List


def installed_asset_roots() -> List[Path]:
    roots = []
    schemes = [None] + [name for name in sysconfig.get_scheme_names() if "user" in name]
    for scheme in schemes:
        try:
            data_dir = sysconfig.get_path("data", scheme) if scheme else sysconfig.get_path("data")
        except (KeyError, AttributeError, ValueError):
            continue
        candidate = Path(data_dir) / "share" / "vibe-coding-engineering-system"
        if candidate not in roots:
            roots.append(candidate)
    return roots
