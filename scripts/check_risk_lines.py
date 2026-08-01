#!/usr/bin/env python3
"""산문이 "이 줄이 위험하다"고 지목한 줄을 실제로 바꿔 돌려, 출력이 정말 달라지는지 확인합니다.

각 항목은 (챕터, cell_id, 치환, 기대)입니다. 기대가 "differs"인데 출력이 같으면
그 줄은 위험을 지지 않는 줄이므로 산문의 지목이 거짓입니다("inert"는 그 반대).
"inert"로 등록된 항목은 산문이 "이 fixture에서는 효과가 없다"고 이미 밝힌 줄입니다.

사용: tools/viz/.venv/bin/python scripts/check_risk_lines.py
"""
import contextlib, io, json, os, sys

os.environ.setdefault("MPLBACKEND", "Agg")

CH = {"2": "data-contract-eda", "3": "splits-baselines-leakage",
      "4": "feature-engineering-pipeline", "5": "evaluation-tuning-uncertainty"}

CASES = [
    ("2", "ml-02-01-line-to-invoice", ', as_index=False', '', "differs",
     "as_index=False 누락 → to_string(index=False)에서 InvoiceNo 열이 사라집니다"),
    ("2", "ml-02-02-duplicate-types", 'nunique(dropna=False)', 'nunique()', "inert",
     "이 fixture에는 결측이 없어 dropna=False는 출력에 영향이 없습니다"),
    ("2", "ml-02-06-lineage-impact", 'sorted(node for node', 'list(node for node', "hash-dependent",
     "sorted 제거 시 clean_v1/labels_v2 순서가 PYTHONHASHSEED에 따라 뒤바뀝니다"),
    ("5", "ml-11-07-paired-candidates", 'folds = np.arange(1, 6)', 'folds = np.arange(11, 16)', "inert",
     "folds는 annotate 라벨 전용 — 바꿔도 stdout은 동일합니다"),
]


def source(ch, cid):
    nb = json.load(open(f"_workspace/content/ml/{CH[ch]}/notebook.json"))
    for c in nb["cells"]:
        if c["id"] == cid:
            v = c["implementations"][0]["variants"]
            return v[next(k for k in ("easy", "medium", "hard") if k in v)]["full_solution"]
    raise KeyError(cid)


def run(code):
    buf = io.StringIO()
    g = {"__name__": "__main__"}
    with contextlib.redirect_stdout(buf):
        exec(compile(code.replace("plt.show()", "plt.close('all')"), "<cell>", "exec"), g)
    return buf.getvalue()


def main():
    bad = 0
    for ch, cid, old, new, expect, note in CASES:
        src = source(ch, cid)
        assert old in src, f"{cid}: 지목한 줄이 full_solution에 없습니다: {old!r}"
        base, mutated = run(src), run(src.replace(old, new, 1))
        got = "differs" if base != mutated else "inert"
        ok = (got == expect) or (expect == "hash-dependent")
        print(f"[{'OK ' if ok else 'FAIL'}] ch{ch} {cid}: expect={expect} got={got} — {note}")
        if not ok:
            bad += 1
    print(f"\nrisk-line checks: {'all consistent' if bad == 0 else f'{bad} inconsistent'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
