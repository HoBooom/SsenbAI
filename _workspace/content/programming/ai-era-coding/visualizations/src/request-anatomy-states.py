#!/usr/bin/env python3
"""request-anatomy-states — 요청의 네 조각 3상태 (섹션 anatomy-of-a-good-request).

난점: "좋은 요청"이 문장력 문제로 읽혀, 무엇이 비어 있어서 결과가 갈리는지 안 보인다.
표현: 왼쪽 고정폭 요청 텍스트 + 오른쪽 네 조각 슬롯(박스). 빈칸이 메워지는 과정을 상태로.

상태: vague(한 줄 요청 — 네 칸 비어 AI가 추측) / parts(네 칸이 무엇을 담는 자리인지)
      / filled(요청 네 줄이 각 칸에 연결됨).

실행: tools/viz/.venv/bin/python request-anatomy-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, PRIMARY, PRIMARY_FILL,
                       canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "request-anatomy-states"

SLOT_X, SLOT_W, SLOT_H = 55.0, 42.0, 12.0
SLOT_Y = [64.0, 49.0, 34.0, 19.0]
SLOT_NAMES = ["GOAL", "CURRENT STATE", "CONSTRAINTS", "CHECK"]
SLOT_DESC = ["what result you want",
             "facts you have verified",
             "rules it must obey",
             "how you will know it worked"]

REQ_X = 4.0
FILLED = ["goal  : monthly revenue table",
          "state : orders.csv, 12480 rows",
          "limit : pandas only, keep raw",
          "check : total == paid - refund"]


def slot(ax, i, edge, face, tcol, label, desc=None, lw=2.6):
    y = SLOT_Y[i]
    ax.add_patch(Rectangle((SLOT_X, y), SLOT_W, SLOT_H, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=2,
                           joinstyle="miter"))
    ty = y + SLOT_H / 2 + (2.4 if desc else 0.0)
    ax.text(SLOT_X + 2.5, ty, label, ha="left", va="center", fontsize=15,
            color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)
    if desc:
        ax.text(SLOT_X + 2.5, y + SLOT_H / 2 - 3.2, desc, ha="left", va="center",
                fontsize=13, color=MUTED, fontfamily="DejaVu Sans", zorder=3)


def draw(state):
    fig, ax = canvas()

    if state == "vague":
        title(ax, "One line in  ->  four blanks it must guess")
    elif state == "parts":
        title(ax, "Every request has the same four slots")
    else:
        title(ax, "Not longer  —  the blanks are filled")

    if state == "filled":
        note(ax, REQ_X, 76.0, "YOUR REQUEST", color=PRIMARY, size=15)
        for i, line in enumerate(FILLED):
            y = SLOT_Y[i] + SLOT_H / 2
            ax.text(REQ_X, y, line, ha="left", va="center", fontsize=13.5,
                    color=INK, fontfamily=MONO, fontweight="bold", zorder=3)
            ax.add_patch(FancyArrowPatch((REQ_X + 41.0, y), (SLOT_X, y),
                                         arrowstyle="-|>", mutation_scale=14,
                                         linewidth=2.0, color=PRIMARY, zorder=4,
                                         shrinkA=0, shrinkB=0))
            slot(ax, i, PRIMARY, PRIMARY_FILL, PRIMARY, SLOT_NAMES[i])
        note(ax, 50.0, 9.0, "four facts, not four adjectives",
             color=INK, size=15, ha="center")
    elif state == "parts":
        note(ax, REQ_X, 76.0, "YOUR REQUEST", color=FAINT, size=15)
        ax.text(REQ_X, SLOT_Y[0] + SLOT_H / 2, "make this data code better",
                ha="left", va="center", fontsize=14, color=FAINT,
                fontfamily=MONO, fontweight="bold", zorder=3)
        for i in range(4):
            slot(ax, i, INK, "#ffffff", INK, SLOT_NAMES[i], SLOT_DESC[i])
        note(ax, 50.0, 9.0, "check the slots, not the wording",
             color=MUTED, size=15, ha="center", weight="normal")
    else:
        note(ax, REQ_X, 76.0, "YOUR REQUEST", color=INK, size=15)
        ax.text(REQ_X, SLOT_Y[0] + SLOT_H / 2, "make this data code better",
                ha="left", va="center", fontsize=14, color=INK,
                fontfamily=MONO, fontweight="bold", zorder=3)
        for i in range(4):
            slot(ax, i, FAINT, "#ffffff", FAINT, SLOT_NAMES[i], lw=2.0)
            ax.text(SLOT_X + SLOT_W - 2.5, SLOT_Y[i] + SLOT_H / 2,
                    "guessed by AI", ha="right", va="center", fontsize=13,
                    color=ORANGE, fontfamily="DejaVu Sans", fontweight="bold",
                    zorder=3)
        note(ax, 50.0, 9.0, "empty slots do not stay empty  —  they get guessed",
             color=ORANGE, size=15, ha="center")

    ax.add_patch(Rectangle((2.0, 5.0), 96.0, 79.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("vague", "parts", "filled"):
    draw(s)
