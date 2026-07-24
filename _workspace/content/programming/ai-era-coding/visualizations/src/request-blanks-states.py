#!/usr/bin/env python3
"""1.2 요청의 네 조각이 채워지는 과정 — 목표만 / AI가 추측으로 채움 / 사람이 사실로 채움.

md 메모(1.2): 첫 상태는 목표만 채워지고 나머지 세 칸이 빈칸, 두 번째 상태는 AI가
빈칸을 임의의 가정으로 채우고, 마지막 상태는 확인한 사실과 정책으로 네 칸을 채우며
검증 기준이 아래 테스트 코드로 연결된다.
"""
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, canvas, note, save, title)
from matplotlib.patches import FancyArrowPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "request-blanks-states"

SLOTS = ["GOAL", "CURRENT STATE", "CONSTRAINTS", "CHECK"]

VALUES = {
    "goal-only": [
        "monthly sales, somehow",
        "?",
        "?",
        "?",
    ],
    "ai-guess": [
        "monthly sales, somehow",
        "date column is 'date'",
        "refunds added as plus",
        "none",
    ],
    "human-filled": [
        "month, net_sales table",
        "ordered_at / amount are str",
        "keep raw, refund = minus",
        "row count, total, unique id",
    ],
}

ASSERTS = [
    'assert len(monthly) == usable["month"].nunique()',
    'assert monthly["net_sales"].sum() == expected_total',
    'assert clean["order_id"].is_unique',
]


def slot(ax, y, label, value, edge, face, tcolor, vcolor, dashed=False):
    x, w, h = 48.0, 48.0, 11.0
    rect = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=2.6,
                     zorder=2, joinstyle="miter")
    if dashed:
        rect.set_linestyle((0, (5, 3)))
    ax.add_patch(rect)
    ax.text(x + 2.2, y + h - 3.4, label, ha="left", va="center", fontsize=12.0,
            color=tcolor, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)
    ax.text(x + 2.2, y + 3.4, value, ha="left", va="center", fontsize=11.5,
            color=vcolor, fontfamily=MONO, fontweight="bold", zorder=3)
    return x, y, w, h


def draw(state):
    fig, ax = canvas()

    titles = {
        "goal-only": "One line:  only the goal is filled in",
        "ai-guess": "AI never stops at a blank -- it guesses",
        "human-filled": "Facts and policy fill the blanks, not adjectives",
    }
    title(ax, titles[state], y=93.0)

    # 왼쪽 — 사람이 보낸 요청 문장
    note(ax, 4.0, 82.0, "YOUR REQUEST", color=INK, size=13.5)
    req = {
        "goal-only": ['"pull monthly sales', ' from the order data"'],
        "ai-guess": ['"pull monthly sales', ' from the order data"'],
        "human-filled": ['"build month / net_sales,', ' drop cancelled,',
                         ' refunded counts negative,', ' report excluded rows"'],
    }[state]
    for i, line in enumerate(req):
        ax.text(4.0, 74.0 - i * 5.2, line, ha="left", va="center", fontsize=13.0,
                color=INK if state == "human-filled" else MUTED,
                fontfamily=MONO, fontweight="bold", zorder=3)

    ys = [66.0, 52.0, 38.0, 24.0]
    values = VALUES[state]

    for i, (label, value) in enumerate(zip(SLOTS, values)):
        y = ys[i]
        if state == "goal-only":
            filled = i == 0
            edge = PRIMARY if filled else FAINT
            face = PRIMARY_FILL if filled else CANVAS
            tcol = PRIMARY if filled else FAINT
            vcol = PRIMARY if filled else FAINT
            slot(ax, y, label, value, edge, face, tcol, vcol, dashed=not filled)
        elif state == "ai-guess":
            guessed = i > 0
            edge = ORANGE if guessed else PRIMARY
            face = ORANGE_FILL if guessed else PRIMARY_FILL
            tcol = ORANGE if guessed else PRIMARY
            slot(ax, y, label, value, edge, face, tcol, tcol)
            if guessed:
                ax.text(93.8, y + 3.4, "<- guessed by AI", ha="right", va="center",
                        fontsize=11.0, color=ORANGE, fontfamily="DejaVu Sans",
                        fontweight="bold", zorder=4)
        else:
            slot(ax, y, label, value, PRIMARY, PRIMARY_FILL, PRIMARY, INK)

    if state == "human-filled":
        # CHECK 칸 -> 아래 테스트 코드로 연결
        ax.add_patch(FancyArrowPatch((72.0, 24.0), (72.0, 19.0), arrowstyle="-|>",
                                     mutation_scale=15, linewidth=2.4,
                                     color=PRIMARY, zorder=4))
        for i, line in enumerate(ASSERTS):
            ax.text(4.0, 15.0 - i * 4.6, line, ha="left", va="center", fontsize=11.0,
                    color=INK, fontfamily=MONO, fontweight="bold", zorder=3)
        note(ax, 97.0, 15.0, "the check becomes the test", color=PRIMARY,
             size=12.0, ha="right")
    else:
        tail = {
            "goal-only": "three blanks left  ->  someone will fill them",
            "ai-guess": "the code runs, the meaning of 'sales' changed",
        }[state]
        note(ax, 50.0, 13.0, tail, color=MUTED, size=13.5, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("goal-only", "ai-guess", "human-filled"):
    draw(s)
