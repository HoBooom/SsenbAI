#!/usr/bin/env python3
"""Verify that a decision record (`-prompt` 작업 기록) only cites things that exist.

The record is a `.md` a coding agent reads. A path, key, or number that appears
nowhere else in its section is an invention, and an agent acting on it will do
something the author never decided. This checks every backticked token and every
numeric literal in the record against the rest of that section: code
`full_solution`, `static_output`, and the section's other markdown cells.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_workspace" / "content" / "ml"
FIVE = ["## 상황", "## 실험 과정", "## 후보", "## 고른", "## 고르지"]
TICK = re.compile(r"`([^`\n]{2,80})`")
NUM = re.compile(r"-?\d+\.\d+|\b\d{2,}\b")
# Prose furniture and legitimate forward references, not claims about this section.
# A record may *propose* an artifact that does not exist yet; what it may not do is
# report a value, key, or step as already measured. Section cross-refs (`9.3`) and
# Korean sentence fragments caught by the backtick regex are filtered here.
SKIP = re.compile(
    r"^(https?://"
    r"|\d+\.\d+$"                    # 9.3 — a section number, not a value
    r"|[A-Z][a-z]+ [A-Z]"
    r"|\d{4}-\d{2}-\d{2}$)"
)
HANGUL = re.compile(r"[가-힣]")


def section_haystack(cells, ids, record_id):
    parts = []
    for cid in ids:
        if cid == record_id:
            continue
        c = cells[cid]
        if c["type"] == "markdown":
            parts.append(c["source"])
        else:
            for im in c.get("implementations", []) or []:
                for v in (im.get("variants") or {}).values():
                    parts.append(v.get("full_solution", ""))
                    parts.append(v.get("static_output", ""))
                    parts.append(json.dumps(v.get("outputs") or [], ensure_ascii=False))
    return "\n".join(parts)


def resolved(tok, hay):
    if tok in hay:
        return True
    # a path cited as docs/x/y.md may appear split across tree lines
    if "/" in tok:
        return all(p in hay for p in tok.split("/") if p)
    if "." in tok:  # 0.810 printed as 0.81
        t = tok.rstrip("0").rstrip(".")
        if t and t in hay:
            return True
    return False


def main():
    slugs = sys.argv[1:] or sorted(p.name for p in CONTENT.iterdir() if p.is_dir())
    records = bad = 0
    for slug in slugs:
        nbp, cjp = CONTENT / slug / "notebook.json", CONTENT / slug / "concept.json"
        if not nbp.exists():
            continue
        nb, cj = json.loads(nbp.read_text()), json.loads(cjp.read_text())
        cells = {c["id"]: c for c in nb["cells"]}
        for s in cj["sections"]:
            binds = s.get("binds_cells") or []
            rec = next((x for x in binds if x.endswith("-prompt")), None)
            if not rec or sum(1 for k in FIVE if k in cells[rec]["source"]) < 5:
                continue
            records += 1
            src = cells[rec]["source"]
            body = src[src.find("## 상황"):]
            hay = section_haystack(cells, binds, rec)
            unresolved = []
            for t in {m.group(1).strip() for m in TICK.finditer(body)}:
                if SKIP.match(t) or len(t) < 3 or HANGUL.search(t):
                    continue
                if not resolved(t, hay):
                    unresolved.append(t)
            plain = re.sub(r"`[^`]*`", "", body)
            plain = re.sub(r"\b\d+\.\d+절|\b\d+\.\d+(?=[  ]?(장|절))", "", plain)
            for n in {m.group(0) for m in NUM.finditer(plain)}:
                if len(n) < 3 or not resolved(n, hay):
                    if not resolved(n, hay):
                        unresolved.append(n)
            if unresolved:
                bad += 1
                print(f"UNSOURCED {slug}/{s['id']}: {sorted(unresolved)[:12]}")
    print(f"\nrecords: {records} · with unsourced citations: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
