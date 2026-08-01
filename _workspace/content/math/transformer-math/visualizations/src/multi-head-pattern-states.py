#!/usr/bin/env python3
"""Regenerate multi-head-pattern-states.html (DESIGN v3.1 Route C)."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
runpy.run_path(str(HERE / "multi-head-heatmaps-v3.py"), run_name="__main__")
target = HERE.parent / "multi-head-pattern-states.html"
if not target.is_file():
    raise SystemExit(f"missing generated asset: {target}")
print("verified", target)
