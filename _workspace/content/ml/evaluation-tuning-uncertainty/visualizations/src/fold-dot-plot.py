#!/usr/bin/env python3
"""V11-20 · 평균 막대 대신 fold dot plot.

난점: 평균 하나만 보면 크게 무너진 최악 fold(0.778)를 놓친다.
표현: mean-bar는 0.861 막대 하나(분포 은폐), dot-plot은 5개 fold 점 + 평균선 + 최악 fold(ORANGE).
출처: scikit-learn cross-validation model evaluation guide. 수치는 레슨 측정 결과.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.
실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python fold-dot-plot.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save, Rectangle,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, MONO, L,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "fold-dot-plot"
STATES = ["dot-plot", "mean-bar"]

SCORES = [0.807, 0.896, 0.979, 0.778, 0.844]
MEAN, STD, MIN = 0.861, 0.080, 0.778

XL, XR = 32.0, 93.0    # axis x for score 0.70 .. 1.00
SLO, SHI = 0.70, 1.00


def xof(s):
    return XL + (s - SLO) / (SHI - SLO) * (XR - XL)


def axis(ax, y):
    ax.plot([XL, XR], [y, y], color=INK, lw=2.2, zorder=2)
    for t in [0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00]:
        ax.plot([xof(t), xof(t)], [y - 1.0, y + 1.0], color=INK, lw=1.6, zorder=2)
        ax.text(xof(t), y - 4.5, f"{t:.2f}", ha="center", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, zorder=2)
    ax.text((XL + XR) / 2, y - 9.5, "ROC-AUC", ha="center", va="center", fontsize=12,
            color=MUTED, fontfamily=MONO, zorder=2)


def draw(state):
    fig, ax = canvas()

    if state == "mean-bar":
        title(ax, L("평균 막대만 볼 때: fold의 퍼짐이 가려집니다",
                    "Mean bar only: the fold spread is hidden"))
        ybase = 46.0
        axis(ax, ybase)
        ax.add_patch(Rectangle((xof(SLO), ybase + 3.0), xof(MEAN) - xof(SLO), 11.0,
                     facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.8,
                     joinstyle="miter", zorder=3))
        ax.plot([xof(MEAN), xof(MEAN)], [ybase + 3.0, ybase + 14.0], color=PRIMARY,
                lw=2.8, zorder=4)
        note(ax, xof(MEAN), ybase + 18.0, L("평균 %.3f", "mean %.3f") % MEAN,
             color=PRIMARY, size=13,
             ha="center")
        note(ax, (XL + XR) / 2, ybase + 26.0,
             L("퍼짐이 가려짐: 개별 fold가 보이지 않습니다",
               "spread hidden: individual folds not shown"),
             color=MUTED, size=13, ha="center")
    else:
        title(ax, L("점 그래프: fold 5개 · 평균선 · 최악 fold 강조",
                    "Dot plot: 5 folds, mean line, worst fold highlighted"))
        ybase = 30.0
        axis(ax, ybase)
        ax.plot([xof(MEAN), xof(MEAN)], [ybase, ybase + 45.0], color=PRIMARY,
                lw=2.2, ls=(0, (5, 3)), zorder=3)
        note(ax, xof(MEAN), ybase + 48.0, L("평균 %.3f", "mean %.3f") % MEAN,
             color=PRIMARY, size=12.5,
             ha="center")
        for i, s in enumerate(SCORES):
            yy = ybase + 9.0 + i * 6.6
            worst = (s == MIN)
            col = ORANGE if worst else PRIMARY
            ax.plot([XL, xof(s)], [yy, yy], color=FAINT, lw=1.4, zorder=2)
            ax.scatter([xof(s)], [yy], marker="s", s=150, color=col,
                       edgecolors=INK, linewidths=1.4, zorder=5)
            note(ax, XL - 2.5, yy, f"f{i + 1}", color=INK, size=11.5, ha="right")
            lab_x = xof(s) + (-2.5 if worst else 2.5)
            lab_ha = "right" if worst else "left"
            note(ax, lab_x, yy, f"{s:.3f}", color=col, size=11.5, ha=lab_ha)
        note(ax, xof(MIN), ybase + 4.0, L("최악 fold", "worst fold"), color=ORANGE, size=11,
             ha="center")

    # summary table (top-left, clear of the plot which starts at XL=32)
    header = ["fold", "score"]
    trows = [[f"f{i + 1}", f"{s:.3f}"] for i, s in enumerate(SCORES)]
    style = {}
    for i, s in enumerate(SCORES):
        if s == MIN:
            style[(i, 0)] = (ORANGE_FILL, ORANGE, INK, "bold")
            style[(i, 1)] = (ORANGE_FILL, ORANGE, INK, "bold")
    nrow = len(trows)
    trows += [[L("평균", "mean"), f"{MEAN:.3f}"], [L("표준편차", "std"), f"{STD:.3f}"],
              [L("최소", "min"), f"{MIN:.3f}"]]
    style[(nrow, 0)] = (PRIMARY_FILL, PRIMARY, INK, "bold")
    style[(nrow, 1)] = (PRIMARY_FILL, PRIMARY, INK, "bold")
    style[(nrow + 2, 0)] = (ORANGE_FILL, ORANGE, INK, "bold")
    style[(nrow + 2, 1)] = (ORANGE_FILL, ORANGE, INK, "bold")
    table(ax, 5.0, 78.0, header, trows, col_w=[9, 11], row_h=5.0, fs=11.5,
          cell_style=style, label=L("fold별 점수", "fold scores"))

    note(ax, (XL + XR) / 2, 7.0, L("평균은 최악 fold(0.778)를 가립니다",
                                    "the mean hides the worst fold (0.778)"), color=INK,
         size=13.5, ha="center")
    save(fig, OUT, state)


for s in STATES:
    draw(s)
