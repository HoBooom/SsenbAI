#!/usr/bin/env python3
"""work-split-states — 맡길 것과 쥘 것의 경계 3상태 (섹션 what-ai-does-well).

난점: "AI가 잘하는 것 / 사람이 쥐는 것"이 목록 두 개로만 제시되면 병렬 나열로 읽혀
      둘이 어떻게 맞물려 돌아가는지가 안 보인다.
표현: 박스-화살표 다이어그램(programming-data-track §6 — 구조·흐름 유형).
      두 칸을 각각 강조한 뒤, 세 번째 상태에서 draft / next request 화살표로 이어 붙인다.

상태: ai(AI 강한 칸) / human(사람이 쥐는 칸) / handoff(두 칸을 잇는 왕복 루프).

실행: tools/viz/.venv/bin/python work-split-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "work-split-states"

LEFT_X, RIGHT_X, BOX_W, BOX_H = 5.0, 57.0, 38.0, 10.5
TOP_Y, STEP = 64.0, 13.5

LEFT_ITEMS = ["BOILERPLATE CODE", "SYNTAX TRANSLATION",
              "API / SYNTAX RECALL", "FIRST DRAFT"]
RIGHT_ITEMS = ["GOAL DEFINITION", "DATA REALITY",
               "VERIFICATION", "RESPONSIBILITY"]


def box(ax, x, y, w, h, label, edge=INK, face="#ffffff", tcol=INK, lw=2.6, fs=15):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6, style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=17,
                                 linewidth=lw, color=color, zorder=4,
                                 shrinkA=0, shrinkB=0))


def draw(state):
    fig, ax = canvas()

    if state == "ai":
        title(ax, "Strong where the answer lives inside the code")
    elif state == "human":
        title(ax, "Yours where the answer lives outside the code")
    else:
        title(ax, "One loop:  draft from the left, decision from the right")

    left_on = state in ("ai", "handoff")
    right_on = state in ("human", "handoff")

    note(ax, LEFT_X + BOX_W / 2, 78.0, "AI CODING AGENT",
         color=PRIMARY if left_on else FAINT, size=17, ha="center")
    note(ax, RIGHT_X + BOX_W / 2, 78.0, "YOU",
         color=ORANGE if right_on else FAINT, size=17, ha="center")

    for i, label in enumerate(LEFT_ITEMS):
        y = TOP_Y - i * STEP
        if left_on:
            box(ax, LEFT_X, y, BOX_W, BOX_H, label, edge=PRIMARY,
                face=PRIMARY_FILL, tcol=PRIMARY)
        else:
            box(ax, LEFT_X, y, BOX_W, BOX_H, label, edge=FAINT, tcol=FAINT, lw=2.0)

    for i, label in enumerate(RIGHT_ITEMS):
        y = TOP_Y - i * STEP
        if right_on:
            box(ax, RIGHT_X, y, BOX_W, BOX_H, label, edge=ORANGE,
                face=ORANGE_FILL, tcol=ORANGE)
        else:
            box(ax, RIGHT_X, y, BOX_W, BOX_H, label, edge=FAINT, tcol=FAINT, lw=2.0)

    if state == "handoff":
        y_top = TOP_Y - STEP + BOX_H / 2
        y_bot = TOP_Y - 2 * STEP + BOX_H / 2
        arrow(ax, (LEFT_X + BOX_W, y_top), (RIGHT_X, y_top), color=INK)
        arrow(ax, (RIGHT_X, y_bot), (LEFT_X + BOX_W, y_bot), color=INK)
        note(ax, 50.0, y_top + 4.2, "draft", color=INK, size=14, ha="center")
        note(ax, 50.0, y_bot - 4.2, "next ask", color=INK, size=14, ha="center")
        note(ax, 50.0, 12.0, "you decide  ->  it writes  ->  you verify",
             color=INK, size=16, ha="center")
    elif state == "ai":
        note(ax, 50.0, 12.0, "patterns that were written many times before",
             color=MUTED, size=15, ha="center", weight="normal")
    else:
        note(ax, 50.0, 12.0, "grounds it cannot see:  your data, your goal",
             color=MUTED, size=15, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 5.0), 96.0, 79.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("ai", "human", "handoff"):
    draw(s)
