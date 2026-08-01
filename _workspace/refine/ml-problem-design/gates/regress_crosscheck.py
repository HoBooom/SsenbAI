# -*- coding: utf-8 -*-
"""crosscheck.py 회귀 검사 — 게이트가 자기 표적에서 실제로 발화하는지 증명한다.

**exit 코드만 읽으면 안 된다.** 이 하네스의 첫 판은 경로 오류로 exit 1이 나는 것을
"돌연변이 탐지 성공"으로 오판했다(2026-07-30). 그래서 각 케이스는 **판정 이유 문자열**을
확인하고, 반려가 0건이거나 Traceback이 있으면 실패로 본다.

usage: python3 regress_crosscheck.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sections")
GATE = os.path.join(HERE, "crosscheck.py")
ORDER = ["what-is-machine-learning", "when-ml-is-needed", "prediction-unit-target-cost",
         "regression-classification-ranking", "same-data-different-outputs",
         "learning-without-labels", "baselines-and-success-criteria"]
CELLW = ["실습 셀", "오른쪽 셀", "오른쪽 실습", "번째 셀", "번째 실습", "셀 출력", "셀(`ml-"]


def walk(flow, fn):
    for b in flow:
        if b["type"] == "collapse":
            walk(b["blocks"], fn)
        fn(b)


# 베이스라인은 ③-3·③-4 도입 전 원고이므로 한자 지시어와 코드 칩 수식을 그대로 갖고 있다
# (실측: 4·5·6·7절 起 12건 + 7절 칩 수식 4건). 그 자체가 "첫 검수에 걸렸어야 했다"는 증거지만,
# A-clean은 **오탐이 없는지**만 재는 케이스이므로 이번 라운드가 실제로 적용한 정규화를
# 기준선에 함께 반영한다. 결함이 잡히는지는 아래 E·F·G 케이스가 따로 증명한다.
NORMALIZE = [("起 화면", "이 절 앞 화면"), ("起에서", "이 절 앞부분에서"), ("起의", "이 절 앞부분의"),
             ("起에", "이 절 앞부분에"), ("起", "이 절 앞부분"),
             ("`1 / 4 = 0.25`", "$1 / 4 = 0.25$"),
             ("`−2 − 2 − 2 + 8 = +2`", "$−2 − 2 − 2 + 8 = +2$"),
             ("`10 → 12`", "$10 → 12$"), ("`2 / 3`", "$2 / 3$"),
             ("`precision@3 = 2 / 3 = 0.667`", r"$\text{precision@3} = 2 / 3 = 0.667$")]


def strip_cells(i, s):
    """실습 셀 언급을 걷어내고 이번 라운드 정규화를 반영한 정상본 — 앵커는 손대지 않는다."""
    def f(b):
        for k in ("body_md", "explanation_md", "note", "caption"):
            if b.get(k):
                t = b[k]
                for w in CELLW:
                    t = t.replace(w, "◇")
                for a, bb in NORMALIZE:
                    t = t.replace(a, bb)
                b[k] = t
    walk(s["body"]["flow"], f)


def mut_cjk(i, s):
    """5절 지시어를 한자로 되돌린다 — 2026-07-30 사용자가 화면에서 발견한 결함."""
    strip_cells(i, s)
    if i != 5:
        return

    def f(b):
        for k in ("body_md", "note", "caption"):
            if b.get(k):
                b[k] = b[k].replace("이 절 앞부분에서", "起에서")
    walk(s["body"]["flow"], f)


def mut_chipmath(i, s):
    """7절 계산식을 코드 칩으로 되돌린다 — 화면에 없는 리터럴이므로 수식이어야 한다."""
    strip_cells(i, s)
    if i != 7:
        return

    def f(b):
        for k in ("body_md", "note", "caption"):
            if b.get(k):
                b[k] = b[k].replace(r"$\text{precision@3} = 2 / 3 = 0.667$",
                                    "`precision@3 = 2 / 3 = 0.667`")
    walk(s["body"]["flow"], f)


def mut_katex(i, s):
    """7절 수식에서 `\\text{}`를 벗겨 KaTeX가 던지게 만든다 — 화면에 빨간 에러가 뜨는 사고."""
    strip_cells(i, s)
    if i != 7:
        return

    def f(b):
        for k in ("body_md", "note", "caption"):
            if b.get(k):
                b[k] = b[k].replace(r"$\text{precision@3} = 2 / 3 = 0.667$",
                                    r"$\precision@3 = 2 / 3 = 0.667$")
    walk(s["body"]["flow"], f)


def mut_value(i, s):
    """3절 앵커 값 0.20 전역 치환 — 5·7절이 부르는 값이 사라진다."""
    strip_cells(i, s)
    if i != 3:
        return

    def f(b):
        for k in ("body_md", "note", "caption"):
            if b.get(k):
                b[k] = b[k].replace("0.20", "0.30")
    walk(s["body"]["flow"], f)


def mut_fold(i, s):
    """2절 앵커 문장을 접기 안으로 이동 — 7절의 출발점이 접힌다."""
    strip_cells(i, s)
    if i != 2:
        return
    flow = s["body"]["flow"]
    for k, b in enumerate(flow):
        if b["type"] == "text" and "행동에는" in (b.get("body_md") or ""):
            flow[k] = {"type": "collapse",
                       "title": "더 깊이 — 행동에는 용량이 있다는 사실",
                       "default_open": False,
                       "blocks": [{"type": "text", "body_md": b["body_md"]}]}
            return


def mut_caption(i, s):
    """6절 캡션 1건 삭제 — 이 절에서 실제로 FAIL이 났던 유형."""
    strip_cells(i, s)
    if i != 6:
        return
    done = [False]

    def f(b):
        if not done[0] and b["type"] == "visual" and b.get("caption"):
            del b["caption"]
            done[0] = True
    walk(s["body"]["flow"], f)


CASES = [
    ("A-clean", "clean (cell mentions stripped)", strip_cells, 0, None),
    ("B-value", "value mutation s3 0.20 -> 0.30", mut_value, 1, "0.20"),
    ("C-fold", "anchor folded into collapse s2", mut_fold, 1, "용량"),
    ("D-caption", "one caption deleted s6", mut_caption, 1, "캡션 소실"),
    ("E-cjk", "CJK 起 restored in s5", mut_cjk, 1, "한자"),
    ("F-chipmath", "s7 computation back in code chip", mut_chipmath, 1, "코드 칩 안 수식"),
    ("G-katex", "s7 KaTeX made uncompilable", mut_katex, 1, "KaTeX 컴파일 실패"),
]


def build(root, tag, mutate):
    base = os.path.join(root, tag)
    os.makedirs(os.path.join(base, "sections"), exist_ok=True)
    os.makedirs(os.path.join(base, "gates"), exist_ok=True)
    for i, sid in enumerate(ORDER, 1):
        p = os.path.join(SRC, f"{i:02d}-{sid}.baseline.json")
        s = json.load(open(p, encoding="utf-8"))
        mutate(i, s)
        open(os.path.join(base, "sections", f"{i:02d}-{sid}.json"), "w",
             encoding="utf-8").write(json.dumps(s, ensure_ascii=False, indent=2))
    g = os.path.join(base, "gates", "crosscheck.py")
    shutil.copy(GATE, g)
    return g


def main():
    root = tempfile.mkdtemp(prefix="regress-crosscheck-")
    print("regression — crosscheck.py (exit 코드가 아니라 판정 이유를 확인)\n")
    ok = True
    for tag, desc, mut, exp_rc, need in CASES:
        g = build(root, tag, mut)
        r = subprocess.run(["python3", g], capture_output=True, text=True)
        out = r.stdout + r.stderr
        fails = [l.strip()[2:] for l in out.splitlines() if l.strip().startswith("✗")]
        tb = "Traceback" in out
        hit = (need is None) or any(need in f for f in fails)
        good = (r.returncode == exp_rc) and hit and not tb
        ok &= good
        print(f"{'PASS' if good else 'FAIL'} {tag:10s} {desc:28s} "
              f"exit={r.returncode}(exp {exp_rc}) fails={len(fails)}"
              + ("  !TRACEBACK" if tb else ""))
        for f in fails:
            if need and need in f:
                print(f"        -> {f}")
    shutil.rmtree(root, ignore_errors=True)
    print("\n" + ("all cases pass — gate fires on its own targets"
                 if ok else "FAILED — gate cannot be trusted"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
