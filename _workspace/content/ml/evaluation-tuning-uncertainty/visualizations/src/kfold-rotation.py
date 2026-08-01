#!/usr/bin/env python3
"""V11-16 · K-fold 회전판.

난점: 각 행이 언제 validation이 되는지, 그리고 그 회차 train에서 왜 빠지는지 헷갈린다.
표현: 20행을 5fold(각 4행)로 묶어 현재 fold를 ORANGE(validation), 나머지를 PRIMARY(train)로.
출처: scikit-learn cross-validation user guide.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.
실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python kfold-rotation.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save, Rectangle,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, MONO, L,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "kfold-rotation"
STATES = ["fold-1", "fold-2", "fold-3", "fold-4", "fold-5"]


def draw(state):
    fidx = int(state.split("-")[1]) - 1  # 0..4
    fig, ax = canvas()
    title(ax, L("K-fold 회전판: 각 행은 정확히 한 번만 validation이 됩니다",
                "K-fold rotation: each row is validation exactly once"))

    gx, gy_top = 8.0, 80.0
    row_h, gap = 11.0, 2.0
    cell_w, cell_gap = 8.6, 1.1
    for f in range(5):
        y = gy_top - f * (row_h + gap) - row_h
        is_val = (f == fidx)
        face = ORANGE_FILL if is_val else PRIMARY_FILL
        edge = ORANGE if is_val else PRIMARY
        note(ax, gx - 0.8, y + row_h / 2, f"fold {f + 1}", color=INK, size=12, ha="right")
        for c in range(4):
            cx = gx + c * (cell_w + cell_gap)
            rownum = f * 4 + c + 1
            ax.add_patch(Rectangle((cx, y), cell_w, row_h, facecolor=face,
                         edgecolor=edge, linewidth=2.6, joinstyle="miter", zorder=2))
            ax.text(cx + cell_w / 2, y + row_h / 2, f"r{rownum:02d}", ha="center",
                    va="center", fontsize=12, color=INK, fontfamily=MONO,
                    fontweight="bold", zorder=3)
        role = L("VALIDATION(검증)", "VALIDATION") if is_val else "train"
        rcol = ORANGE if is_val else MUTED
        note(ax, gx + 4 * (cell_w + cell_gap) + 0.6, y + row_h / 2, role,
             color=rcol, size=11.5, ha="left")

    # accessibility table (right)
    header = ["fold", L("행", "rows"), L("역할", "role")]
    rows, style = [], {}
    for f in range(5):
        role = L("검증", "VALID") if f == fidx else "train"
        rows.append([f"f{f + 1}", f"r{4 * f + 1:02d}-r{4 * f + 4:02d}", role])
        if f == fidx:
            style[(f, 2)] = (ORANGE_FILL, ORANGE, INK, "bold")
            style[(f, 0)] = (ORANGE_FILL, ORANGE, INK, "bold")
    table(ax, 62.0, 78.0, header, rows, col_w=[9, 17, 11], row_h=6.2, fs=12,
          cell_style=style, label=L("행 배정", "row assignment"))

    note(ax, 8.0, 12.5, L("validation = fold %d · train = 나머지 4개 fold",
                          "validation = fold %d, train = other 4 folds") % (fidx + 1),
         color=INK, size=13.5, ha="left")
    note(ax, 8.0, 6.5, L("validation 행은 그 회차의 train에서 빠집니다",
                         "each validation row is excluded from that round's train"),
         color=MUTED, size=12, ha="left")
    save(fig, OUT, state)


for s in STATES:
    draw(s)
