#!/usr/bin/env python3
"""V11-17 · stratification과 group 경계의 직교성.

난점: class 비율이 예쁘게 맞아도 같은 고객이 두 fold에 걸칠 수 있음을 못 본다.
표현: 12행(4고객x3행)을 두 fold 열에 배치 — 채움=class, 태그=customer.
      stratified는 c1이 두 fold에 걸침(ORANGE), grouped는 고객 단위로 격리.
출처: scikit-learn StratifiedKFold / GroupKFold APIs.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.
실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python stratify-vs-group.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save, Rectangle, L,
    CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, MONO, SANS,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "stratify-vs-group"
STATES = ["stratified", "grouped"]

# 상태 버튼 라벨(index.json)과 같은 어휘를 프레임 안에서도 쓴다.
STATE_LABEL = {"stratified": L("층화", "stratified"), "grouped": L("그룹", "grouped")}

CLASSES = [1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 1]  # per row
CUST = [r // 3 for r in range(12)]              # 0..3 => c1..c4

ASSIGN = {
    "stratified": {0: "A", 1: "A", 3: "A", 4: "A", 6: "A", 8: "A",
                   2: "B", 5: "B", 7: "B", 9: "B", 10: "B", 11: "B"},
    "grouped": {0: "A", 1: "A", 2: "A", 3: "A", 4: "A", 5: "A",
                6: "B", 7: "B", 8: "B", 9: "B", 10: "B", 11: "B"},
}
HILITE_CUST = 0  # c1 splits under stratified


def draw(state):
    fig, ax = canvas()
    title(ax, L("층화 분리와 그룹 분리: 클래스 비율과 대상 격리 (%s)",
                "Stratify vs group split: class ratio and entity isolation (%s)")
          % STATE_LABEL[state], size=17)

    assign = ASSIGN[state]
    cols = {"A": [r for r in range(12) if assign[r] == "A"],
            "B": [r for r in range(12) if assign[r] == "B"]}

    fold_x = {"A": 9.0, "B": 40.0}
    cw, ch = 7.6, 7.6
    cgx, cgy = 1.2, 1.4
    top = 74.0
    for fold, rows in cols.items():
        note(ax, fold_x[fold] + 1.5 * (cw + cgx) - cgx / 2, top + 5.0, f"Fold {fold}",
             color=INK, size=15, ha="center")
        for i, r in enumerate(rows):
            gc, gr = i % 3, i // 3
            x = fold_x[fold] + gc * (cw + cgx)
            y = top - gr * (ch + cgy) - ch
            face = PRIMARY_FILL if CLASSES[r] == 1 else CANVAS
            split_hi = (state == "stratified" and CUST[r] == HILITE_CUST)
            edge = ORANGE if split_hi else INK
            lw = 3.4 if split_hi else 2.2
            ax.add_patch(Rectangle((x, y), cw, ch, facecolor=face, edgecolor=edge,
                         linewidth=lw, joinstyle="miter", zorder=2))
            tcol = ORANGE if split_hi else INK
            ax.text(x + cw / 2, y + ch / 2 + 1.2, f"c{CUST[r] + 1}", ha="center",
                    va="center", fontsize=12, color=tcol, fontfamily=MONO,
                    fontweight="bold", zorder=3)
            ax.text(x + cw / 2, y + ch / 2 - 2.0, f"y={CLASSES[r]}", ha="center",
                    va="center", fontsize=9.0, color=MUTED, fontfamily=MONO, zorder=3)

    # legend / split note (right of the two columns)
    note(ax, 70.0, 66.0, L("채움: y=1 파랑 / y=0 흰색", "fill: y=1 blue / y=0 white"),
         color=MUTED, size=12, ha="left")
    note(ax, 70.0, 60.5, L("테두리: 고객 id", "border: customer id"), color=MUTED,
         size=12, ha="left")
    if state == "stratified":
        note(ax, 70.0, 52.0, L("c1이 Fold A와 Fold B에", "c1 crosses Fold A"),
             color=ORANGE, size=12.5, ha="left")
        note(ax, 70.0, 47.0, L("걸칩니다(대상 누수)", "and Fold B (entity leak)"),
             color=ORANGE, size=12.5, ha="left")
    else:
        note(ax, 70.0, 52.0, L("각 고객이 한 fold 안에", "each customer stays"),
             color=PRIMARY, size=12.5, ha="left")
        note(ax, 70.0, 47.0, L("온전히 머무릅니다(격리)", "inside one fold (isolated)"),
             color=PRIMARY, size=12.5, ha="left")

    # table (below the columns, full width available)
    header = ["fold", "y=0", "y=1", L("고객", "customers")]
    trows, style = [], {}
    for fi, fold in enumerate(["A", "B"]):
        rws = cols[fold]
        c0 = sum(1 for r in rws if CLASSES[r] == 0)
        c1 = sum(1 for r in rws if CLASSES[r] == 1)
        custs = " ".join(f"c{c + 1}" for c in sorted({CUST[r] for r in rws}))
        trows.append([f"F{fold}", str(c0), str(c1), custs])
    table(ax, 9.0, 34.0, header, trows, col_w=[9, 8, 8, 24], row_h=6.4, fs=12.5,
          cell_style=style, label=L("fold별 구성", "per-fold composition"))

    note(ax, 62.0, 24.0, L("클래스 균형 == 대상 격리 ?  아니오",
                           "class balance == entity isolation ?  NO"),
         color=INK, size=12.5, ha="left")
    note(ax, 9.0, 8.0, L("클래스 균형과 대상 격리는 서로 다른 축입니다",
                         "class balance and entity isolation are different axes"),
         color=INK, size=13.5, ha="left")
    save(fig, OUT, state)


for s in STATES:
    draw(s)
