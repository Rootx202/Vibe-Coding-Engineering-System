#!/usr/bin/env python3
"""Wrapper script invoking the central project intelligence mapper."""
import subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[4]
target = sys.argv[1] if len(sys.argv) > 1 else str(root)
raise SystemExit(subprocess.call([sys.executable, str(root / "engine" / "cli.py"), "map", target]))
