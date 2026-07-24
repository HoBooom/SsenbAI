#!/usr/bin/env python3
"""duplicate-kinds-states — 같아 보이는 행 세 종류의 처리 판단 (§2).

상태: full(완전 중복) → key(키 충돌) → repeat(정상 반복).
"""
from pathlib import Path

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "duplicate-kinds-states"

HEAD = ("order_id", "user_id", "order_ts", "amount")
XS = (9.0, 27.0, 45.0, 70.0)

STATES = {
    "full": {
        "title": "Same row twice",
        "rows": [("6", "16", "2025-02-15", "34.92"),
                 ("6", "16", "2025-02-15", "34.92"),
                 ("7", "46", "2025-02-09", "12.48"),
                 ("7", "46", "2025-02-09", "12.48")],
        "mark": [0, 1, 2, 3],
        "verdict": "FULL DUPLICATE  ->  drop_duplicates()",
        "why": "every column matches: a load ran twice, nothing is lost by dropping",
        "color": ORANGE,
    },
    "key": {
        "title": "Same key, different content  (constructed example)",
        "rows": [("58", "31", "2025-02-03", "41.10"),
                 ("58", "31", "2025-02-03", "62.40"),
                 ("59", "12", "2025-02-04", "18.75"),
                 ("60", "27", "2025-02-04", "25.30")],
        "mark": [0, 1],
        "verdict": "KEY CONFLICT  ->  do not drop yet",
        "why": "one order_id carries two amounts: which one is the truth?",
        "color": ORANGE,
    },
    "repeat": {
        "title": "Same user, different orders",
        "rows": [("26", "19", "2025-01-18", "63.89"),
                 ("39", "19", "2025-01-08", "13.18"),
                 ("107", "19", "2025-02-17", "28.77"),
                 ("109", "19", "2025-01-25", "23.11")],
        "mark": [0, 1, 2, 3],
        "verdict": "LEGITIMATE REPEAT  ->  keep all rows",
        "why": "a heavy user is a real pattern, not a data defect",
        "color": PRIMARY,
    },
}

Y0, DY = 66.0, 8.0


def draw(state):
    cfg = STATES[state]
    fig, ax = canvas()
    ax.text(50, 92, "Rows that look alike", ha="center", va="center", fontsize=20,
            color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(50, 84, cfg["title"], ha="center", va="center", fontsize=15,
            color=MUTED, fontfamily=SANS, fontweight="bold")

    for x, h in zip(XS, HEAD):
        ax.text(x, 75, h, ha="left", va="center", fontsize=13.5, color=MUTED,
                fontfamily=MONO, fontweight="bold", zorder=4)
    ax.plot([7, 93], [71.5, 71.5], color=FAINT, linewidth=2, zorder=1)

    fill = ORANGE_FILL if cfg["color"] is ORANGE else PRIMARY_FILL
    for i, row in enumerate(cfg["rows"]):
        y = Y0 - i * DY
        hit = i in cfg["mark"]
        if hit:
            ax.add_patch(Rectangle((7, y - 3.2), 86, 6.4, facecolor=fill,
                                   edgecolor=cfg["color"], linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
        for x, cell in zip(XS, row):
            ax.text(x, y, cell, ha="left", va="center", fontsize=15,
                    color=INK, fontfamily=MONO,
                    fontweight="bold" if hit else "normal", zorder=4)

    ax.add_patch(Rectangle((7, 15.5), 86, 11.5, facecolor="#ffffff",
                           edgecolor=cfg["color"], linewidth=3.0, zorder=2,
                           joinstyle="miter"))
    ax.text(10, 23.0, cfg["verdict"], ha="left", va="center", fontsize=16,
            color=cfg["color"], fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(10, 18.5, cfg["why"], ha="left", va="center", fontsize=13.5,
            color=INK, fontfamily=SANS, zorder=5)
    save(fig, OUT, state)


for s in STATES:
    draw(s)
