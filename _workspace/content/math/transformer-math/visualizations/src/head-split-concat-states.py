#!/usr/bin/env python3
"""Regenerate head-split-concat-states.html (DESIGN v3.1 Route A)."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
runpy.run_path(str(HERE / "multi-head-route-a-v3.py"), run_name="__main__")
target = HERE.parent / "head-split-concat-states.html"
if not target.is_file():
    raise SystemExit(f"missing generated asset: {target}")
print("verified", target)
