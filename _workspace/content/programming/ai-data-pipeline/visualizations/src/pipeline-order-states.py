#!/usr/bin/env python3
"""pipeline-order-states — 결측 대치와 분리의 순서 2상태 (섹션 reviewing-ai-pipeline).

난점: AI가 제안한 파이프라인에서 "코드는 맞는데 순서가 틀렸다"는 지적이
      글로는 잘 와닿지 않는다. 어느 화살표가 문제인지 눈으로 봐야 한다.
표현: 박스-화살표 다이어그램(programming-data-track §6 — 파이프라인 유형).

상태: wrong(전체 데이터로 통계를 만든 뒤 분리) / right(분리 후 학습셋으로만 통계).

실행: tools/viz/.venv/bin/python pipeline-order-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "pipeline-order-states"

BOX_H = 13.0
TOP_Y = 52.0


def box(ax, x, y, w, h, label, edge=INK, face="#ffffff", tcol=INK, fs=16, lw=2.8):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=18,
                                 linewidth=lw, color=color, zorder=2,
                                 shrinkA=0, shrinkB=0))


def draw(state):
    fig, ax = canvas()
    mid = TOP_Y + BOX_H / 2

    if state == "wrong":
        title(ax, "Fill first, split later  -  the test set is already inside")
        xs = [5.0, 29.0, 53.0, 77.0]
        labels = ["ALL DATA", "FILL MEAN", "SPLIT", "TRAIN"]
        for i, (x, label) in enumerate(zip(xs, labels)):
            edge = ORANGE if i in (1, 2) else INK
            face = ORANGE_FILL if i in (1, 2) else "#ffffff"
            tcol = ORANGE if i in (1, 2) else INK
            box(ax, x, TOP_Y, 18.0, BOX_H, label, edge=edge, face=face, tcol=tcol)
        for i in range(3):
            arrow(ax, (xs[i] + 18.0, mid), (xs[i + 1], mid),
                  color=ORANGE if i == 0 else INK)
        note(ax, 38.0, TOP_Y - 7.0, "mean of every row, test rows included",
             color=ORANGE, size=15, ha="center")
        note(ax, 50, 28.0, "the filled value carries test-set information",
             color=ORANGE, size=18, ha="center")
        note(ax, 50, 20.0,
             "validation score looks better than production ever will",
             color=MUTED, size=15, ha="center", weight="normal")
    else:
        title(ax, "Split first, then learn the fill value from train only")
        box(ax, 5.0, TOP_Y, 18.0, BOX_H, "ALL DATA")
        box(ax, 29.0, TOP_Y, 18.0, BOX_H, "SPLIT", edge=PRIMARY,
            face=PRIMARY_FILL, tcol=PRIMARY)
        box(ax, 55.0, TOP_Y + 8.0, 18.0, BOX_H, "FIT ON TRAIN", edge=PRIMARY,
            face=PRIMARY_FILL, tcol=PRIMARY, fs=14)
        box(ax, 55.0, TOP_Y - 16.0, 18.0, BOX_H, "APPLY TO TEST", edge=PRIMARY,
            face="#ffffff", tcol=PRIMARY, fs=14)
        box(ax, 79.0, TOP_Y, 16.0, BOX_H, "TRAIN")
        arrow(ax, (23.0, mid), (29.0, mid))
        arrow(ax, (47.0, mid), (55.0, TOP_Y + 8.0 + BOX_H / 2), color=PRIMARY)
        arrow(ax, (47.0, mid), (55.0, TOP_Y - 16.0 + BOX_H / 2), color=PRIMARY)
        arrow(ax, (73.0, TOP_Y + 8.0 + BOX_H / 2), (79.0, mid), color=PRIMARY)
        arrow(ax, (64.0, TOP_Y + 8.0), (64.0, TOP_Y - 3.0), color=PRIMARY)
        note(ax, 66.0, TOP_Y + 2.5, "fill value", color=MUTED, size=13,
             ha="left", weight="normal")
        note(ax, 50, 24.0, "the test rows never touch the statistic", color=PRIMARY,
             size=18, ha="center")
        note(ax, 50, 16.0,
             "the same order the model will meet in production",
             color=MUTED, size=15, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 6.0), 96.0, 78.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("wrong", "right"):
    draw(s)
