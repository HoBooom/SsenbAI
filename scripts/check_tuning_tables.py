#!/usr/bin/env python3
"""Verify that every number in a `-tuning` cell's comparison table was actually measured.

Each `-tuning` markdown cell must be backed by `outputs/tuning/<section-id>.py`.
This re-runs that script and checks every numeric literal appearing in the cell's
table rows against the script's stdout. Invented tuning numbers are the worst
failure available in that part -- the learner is being taught to trust measured
comparison -- so this check exists to make them impossible to ship.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_workspace" / "content" / "ml"
PY_BIN = ROOT / "tools" / "viz" / ".venv" / "bin" / "python"
NUM = re.compile(r"-?\d+\.\d+|-?\d+")


def numbers(text):
    return [m.group(0) for m in NUM.finditer(text)]


def table_numbers(source):
    """Numeric literals inside markdown table rows only."""
    out = []
    for line in source.split("\n"):
        s = line.strip()
        if s.startswith("|") and s.count("|") >= 3 and not set(s) <= set("|-: "):
            out.extend(numbers(s))
    return out


def resolved(token, haystack):
    if token in haystack:
        return True
    # a trailing-zero-trimmed form printed by python (0.810 -> 0.81)
    if "." in token:
        trimmed = token.rstrip("0").rstrip(".")
        if trimmed and trimmed in haystack:
            return True
    return False


def main():
    slugs = sys.argv[1:] or sorted(p.name for p in CONTENT.iterdir() if p.is_dir())
    total_cells = failures = missing = 0
    for slug in slugs:
        nb_path = CONTENT / slug / "notebook.json"
        if not nb_path.exists():
            continue
        nb = json.loads(nb_path.read_text())
        for cell in nb["cells"]:
            if not cell["id"].endswith("-tuning"):
                continue
            total_cells += 1
            section = cell["id"][len("nb-"):-len("-tuning")]
            script = CONTENT / slug / "outputs" / "tuning" / f"{section}.py"
            if not script.exists():
                print(f"MISSING  {slug}/{cell['id']} -> {script.relative_to(ROOT)}")
                missing += 1
                continue
            run = subprocess.run([str(PY_BIN), str(script)], capture_output=True, text=True)
            if run.returncode != 0:
                print(f"ERROR    {slug}/{cell['id']} script exited {run.returncode}")
                print("         " + run.stderr.strip().split("\n")[-1][:160])
                failures += 1
                continue
            haystack = run.stdout
            unresolved = [t for t in table_numbers(cell["source"]) if not resolved(t, haystack)]
            if unresolved:
                print(f"UNMEASURED {slug}/{cell['id']}: {sorted(set(unresolved))}")
                failures += 1
            else:
                print(f"ok       {slug}/{cell['id']} ({len(table_numbers(cell['source']))} values)")
    print(f"\ntuning cells: {total_cells} · unmeasured/error: {failures} · missing script: {missing}")
    return 1 if (failures or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
