#!/usr/bin/env python3
"""V11-18 · 행 CV 누수와 group CV 현실성.

난점: 같은 고객의 다른 행이 train과 validation에 함께 들어가면 점수가 부풀려진다.
표현: TRAIN/VALIDATION 두 상자. row-cv는 같은 고객이 양쪽에 겹치고(ORANGE, 누수),
      group-cv는 고객 전체가 validation으로 이동(겹침 0). fold score 표 포함.
출처: scikit-learn grouped cross-validation guide. 수치는 레슨 측정 결과.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.
실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python row-vs-group-leakage.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save, box, arrow, Rectangle, L,
    CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, MONO,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "row-vs-group-leakage"
STATES = ["row-cv", "group-cv"]

ROW_SCORES = [1.000, 1.000, 1.000, 1.000, 0.906]
ROW_MEAN = 0.981
GROUP_SCORES = [1.000, 0.500, 0.625, 0.625, 0.500]
GROUP_MEAN = 0.650


def chip(ax, x, y, label, face, edge):
    w, h = 8.6, 8.6
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                 linewidth=2.8, joinstyle="miter", zorder=3))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=12.5,
            color=INK, fontfamily=MONO, fontweight="bold", zorder=4)
    return x + w / 2, y + h / 2


def draw(state):
    fig, ax = canvas()
    leak = (state == "row-cv")
    title(ax, L("행 CV와 group CV: 같은 고객이 양쪽에 나타납니까?",
                "Row CV vs group CV: does the same customer appear on both sides?"),
          size=17)

    # TRAIN box
    box(ax, 7.0, 46.0, 40.0, 30.0, "", face=CANVAS, edge=INK, lw=2.4)
    note(ax, 27.0, 79.0, "TRAIN", color=PRIMARY, size=14, ha="center")
    # VALIDATION box
    box(ax, 55.0, 46.0, 38.0, 30.0, "", face=CANVAS, edge=INK, lw=2.4)
    note(ax, 74.0, 79.0, "VALIDATION", color=INK, size=14, ha="center")

    # train chips: c1 c1 c2 c2 c3 c3
    train_cent = {}
    tlabels = ["c1", "c1", "c2", "c2", "c3", "c3"]
    for i, lab in enumerate(tlabels):
        gc, gr = i % 3, i // 3
        x = 10.5 + gc * 11.5
        y = 62.0 - gr * 11.0
        hi = leak and lab in ("c1", "c2")
        face = ORANGE_FILL if hi else PRIMARY_FILL
        edge = ORANGE if hi else PRIMARY
        cx, cy = chip(ax, x, y, lab, face, edge)
        train_cent.setdefault(lab, (cx, cy))

    # validation chips
    if leak:
        vlabels = ["c1", "c2"]
    else:
        vlabels = ["c4", "c4"]
    for i, lab in enumerate(vlabels):
        x = 63.0
        y = 62.0 - i * 11.0
        hi = leak
        face = ORANGE_FILL if hi else PRIMARY_FILL
        edge = ORANGE if hi else PRIMARY
        cx, cy = chip(ax, x, y, lab, face, edge)
        if leak and lab in train_cent:
            tx, ty = train_cent[lab]
            arrow(ax, (x, cy), (tx + 4.3, ty), color=ORANGE, lw=2.4, style="-|>", ms=13)

    if leak:
        note(ax, 50.0, 40.0,
             L("고객 기억 누수: c1,c2가 TRAIN과 VALIDATION 양쪽에 있습니다",
               "customer memory leaks: c1,c2 seen in TRAIN and VALIDATION"),
             color=ORANGE, size=12.5, ha="center")
    else:
        note(ax, 50.0, 40.0,
             L("고객 c4를 통째로 분리: train/val 겹침 없음",
               "whole customer c4 held out: no train/val overlap"),
             color=PRIMARY, size=12.5, ha="center")

    # score table
    scores = ROW_SCORES if leak else GROUP_SCORES
    mean = ROW_MEAN if leak else GROUP_MEAN
    header = ["fold", "score"]
    trows = [[f"f{i + 1}", f"{s:.3f}"] for i, s in enumerate(scores)]
    trows.append([L("평균", "mean"), f"{mean:.3f}"])
    style = {(5, 0): (PRIMARY_FILL, PRIMARY, INK, "bold"),
             (5, 1): (PRIMARY_FILL, PRIMARY, INK, "bold")}
    label = (L("행 CV 점수", "row CV scores") if leak
             else L("group CV 점수", "group CV scores"))
    table(ax, 12.0, 33.0, header, trows, col_w=[10, 12], row_h=4.0, fs=12,
          cell_style=style, label=label)

    other = (L("group CV 평균 = %.3f", "group CV mean = %.3f") % GROUP_MEAN if leak
             else L("행 CV 평균 = %.3f", "row CV mean = %.3f") % ROW_MEAN)
    note(ax, 44.0, 20.0, L("비교: %s", "compare: %s") % other, color=MUTED,
         size=12.5, ha="left")
    note(ax, 44.0, 13.0, L("행 CV는 대상을 외워서 점수를 부풀립니다",
                           "row CV inflates by memorizing entities"), color=INK,
         size=13.5, ha="left")
    save(fig, OUT, state)


for s in STATES:
    draw(s)
