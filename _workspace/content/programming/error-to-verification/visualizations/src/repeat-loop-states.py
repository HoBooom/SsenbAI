#!/usr/bin/env python3
"""repeat-loop-states — 같은 에러가 반복될 때의 두 가지 루프 2상태 (섹션 when-the-error-repeats).

난점: 학습자는 "왜 세 번째 요청도 같은 결과인가"를 구조로 보지 못하고 요청 문장만 바꾼다.
표현: 박스-화살표 다이어그램(programming-data-track §6 — 흐름·구조 유형)으로
      정보가 늘지 않는 닫힌 루프와, 관찰·재정의를 끼워 넣어 루프를 끊는 경로를 대비한다.

상태: spin(같은 요청을 되풀이하는 닫힌 루프) / break(관찰 -> 재정의로 끊는 루프).

실행: tools/viz/.venv/bin/python repeat-loop-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL,
                       canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "repeat-loop-states"

TOP_Y, TOP_H, BOX_W = 56.0, 13.0, 19.0
TOP_X = [6.0, 30.0, 54.0, 78.0]
TOP_LABELS = ["ASK", "AI CODE", "RUN", "SAME ERROR"]

LOW_Y, LOW_H = 20.0, 13.0
OBSERVE_X, REFRAME_X, LOW_W = 56.0, 26.0, 21.0


def box(ax, x, y, w, h, label, edge=INK, face="#ffffff", tcol=INK, lw=2.6, fs=16):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6, style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=18,
                                 linewidth=lw, color=color, zorder=2,
                                 shrinkA=0, shrinkB=0))


def draw(state):
    fig, ax = canvas()
    accent = ORANGE if state == "spin" else PRIMARY

    if state == "spin":
        title(ax, "Asking the same thing again adds no information")
    else:
        title(ax, "Observe, then reframe  —  the loop opens")

    for x, label in zip(TOP_X, TOP_LABELS):
        edge = ORANGE if (state == "spin" and label == "SAME ERROR") else INK
        tcol = ORANGE if (state == "spin" and label == "SAME ERROR") else INK
        box(ax, x, TOP_Y, BOX_W, TOP_H, label, edge=edge, tcol=tcol)
    for i in range(3):
        arrow(ax, (TOP_X[i] + BOX_W, TOP_Y + TOP_H / 2),
              (TOP_X[i + 1], TOP_Y + TOP_H / 2))

    right_x = TOP_X[3] + BOX_W / 2
    left_x = TOP_X[0] + BOX_W / 2
    mid_y = LOW_Y + LOW_H / 2

    if state == "spin":
        # 닫힌 루프: 실패 -> 그대로 다시 요청
        arrow(ax, (right_x, TOP_Y), (right_x, mid_y), color=ORANGE, style="-")
        arrow(ax, (right_x, mid_y), (left_x, mid_y), color=ORANGE, style="-")
        arrow(ax, (left_x, mid_y), (left_x, TOP_Y), color=ORANGE)
        note(ax, (left_x + right_x) / 2, mid_y + 5.0, "same request, same context",
             color=ORANGE, size=17, ha="center")
        note(ax, 50, 10, "try 1  =  try 2  =  try 3", color=MUTED, size=16, ha="center")
    else:
        box(ax, OBSERVE_X, LOW_Y, LOW_W, LOW_H, "OBSERVE", edge=PRIMARY,
            face=PRIMARY_FILL, tcol=PRIMARY)
        box(ax, REFRAME_X, LOW_Y, LOW_W, LOW_H, "REFRAME", edge=PRIMARY,
            face=PRIMARY_FILL, tcol=PRIMARY)
        arrow(ax, (right_x, TOP_Y), (right_x, mid_y), color=PRIMARY, style="-")
        arrow(ax, (right_x, mid_y), (OBSERVE_X + LOW_W, mid_y), color=PRIMARY)
        arrow(ax, (OBSERVE_X, mid_y), (REFRAME_X + LOW_W, mid_y), color=PRIMARY)
        arrow(ax, (REFRAME_X, mid_y), (left_x, mid_y), color=PRIMARY, style="-")
        arrow(ax, (left_x, mid_y), (left_x, TOP_Y), color=PRIMARY)
        note(ax, OBSERVE_X + LOW_W / 2, LOW_Y - 5.0, "print what is really there",
             color=MUTED, size=14, ha="center", weight="normal")
        note(ax, REFRAME_X + LOW_W / 2, LOW_Y - 5.0, "ask a different question",
             color=MUTED, size=14, ha="center", weight="normal")
        note(ax, 50, 8, "try 3  carries facts that try 1 did not have",
             color=INK, size=16, ha="center")

    ax.add_patch(Rectangle((2.0, 4.0), 96.0, 76.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("spin", "break"):
    draw(s)
