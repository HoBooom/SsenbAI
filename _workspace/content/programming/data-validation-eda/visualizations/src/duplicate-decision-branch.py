#!/usr/bin/env python3
"""duplicate-decision-branch — 닮은 두 행의 세 가지 판정 (9.2).

상태: delivery-copy(완전 중복) → repeated-measure(개체 반복 측정) → different-penguins(다른 개체).
왼쪽 두 행 격자 + 오른쪽 판정 박스. 삭제 화살표는 첫 상태에만 점선으로 붙는다.
행 값은 penguins.csv 실제 관측(첫 두 행, Torgersen Adelie)에서 가져왔다.
"""
from pathlib import Path

from matplotlib.patches import Rectangle, FancyArrowPatch

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "duplicate-decision-branch"

HEAD_A = ["species", "island", "bill_len", "mass_g", "sex", "year"]
HEAD_B = ["penguin_id", "species", "bill_len", "mass_g", "measured_on"]

STATES = {
    "delivery-copy": {
        "head": HEAD_A,
        "rows": [["Adelie", "Torgersen", "39.1", "3750", "male", "2007"],
                 ["Adelie", "Torgersen", "39.1", "3750", "male", "2007"]],
        "diff": [],
        "verdict": "DELIVERY COPY",
        "why": "every column matches",
        "action": "drop after checking the load log",
        "arrow": True,
        "color": ORANGE,
        "fill": ORANGE_FILL,
        "foot": "exact duplicates in the raw file: 0   |   in the delivered batch: 2",
    },
    "repeated-measure": {
        "head": HEAD_B,
        "rows": [["N1A1", "Adelie", "39.1", "3750", "2007-11-11"],
                 ["N1A1", "Adelie", "39.4", "3800", "2008-11-09"]],
        "diff": [2, 3, 4],
        "verdict": "REPEATED MEASURE",
        "why": "same individual, different survey date",
        "action": "keep or collapse — the study design decides",
        "arrow": False,
        "color": PRIMARY,
        "fill": PRIMARY_FILL,
        "foot": "penguins.csv has no individual id column, so this case cannot be told apart",
    },
    "different-penguins": {
        "head": HEAD_A,
        "rows": [["Adelie", "Torgersen", "39.1", "3750", "male", "2007"],
                 ["Adelie", "Torgersen", "36.7", "3450", "female", "2007"]],
        "diff": [2, 3, 4],
        "verdict": "DIFFERENT PENGUINS",
        "why": "same group keys, different measurements",
        "action": "keep — dropping these removes real observations",
        "arrow": False,
        "color": PRIMARY,
        "fill": PRIMARY_FILL,
        "foot": "rows sharing species + island + year, after the first: 329",
    },
}

X0, CW = 5.0, 9.6
Y_HEAD, Y_R1, Y_R2, RH = 78.0, 69.0, 60.0, 7.6


def draw(state):
    cfg = STATES[state]
    fig, ax = canvas()
    ax.text(50, 92, "Two rows that look alike", ha="center", va="center",
            fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")

    head = cfg["head"]
    n = len(head)
    for j, h in enumerate(head):
        ax.text(X0 + j * CW + CW / 2, Y_HEAD, h, ha="center", va="center",
                fontsize=12.5, color=MUTED, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.plot([X0, X0 + n * CW], [Y_HEAD - 4.0, Y_HEAD - 4.0],
            color=FAINT, linewidth=2, zorder=1)

    for r, y in ((0, Y_R1), (1, Y_R2)):
        for j in range(n):
            differs = j in cfg["diff"] and r == 1
            ax.add_patch(Rectangle((X0 + j * CW, y - RH / 2), CW, RH,
                                   facecolor=ORANGE_FILL if differs else "#ffffff",
                                   edgecolor=ORANGE if differs else INK,
                                   linewidth=2.6 if differs else 2.4,
                                   zorder=2, joinstyle="miter"))
            ax.text(X0 + j * CW + CW / 2, y, cfg["rows"][r][j], ha="center", va="center",
                    fontsize=13, color=INK, fontfamily=MONO,
                    fontweight="bold" if differs else "normal", zorder=3)

    bx = X0 + n * CW + 4.0
    bw = 96.0 - bx
    ax.add_patch(Rectangle((bx, 52.0), bw, 27.0, facecolor=cfg["fill"],
                           edgecolor=cfg["color"], linewidth=2.8, zorder=2,
                           joinstyle="miter"))
    ax.text(bx + bw / 2, 74.0, cfg["verdict"], ha="center", va="center", fontsize=15,
            color=cfg["color"], fontfamily=SANS, fontweight="bold", zorder=4)
    ax.text(bx + bw / 2, 66.5, cfg["why"], ha="center", va="center", fontsize=12.5,
            color=INK, fontfamily=MONO, zorder=4)
    ax.plot([bx + 3, bx + bw - 3], [61.5, 61.5], color=cfg["color"], linewidth=1.6, zorder=3)
    ax.text(bx + bw / 2, 56.5, cfg["action"], ha="center", va="center", fontsize=12.5,
            color=INK, fontfamily=MONO, fontweight="bold", zorder=4)

    ax.add_patch(Rectangle((X0, 30.0), 34.0, 11.0, facecolor="#ffffff",
                           edgecolor=INK if cfg["arrow"] else FAINT, linewidth=2.4,
                           zorder=2, joinstyle="miter"))
    ax.text(X0 + 17.0, 35.5, "drop_duplicates()",
            ha="center", va="center", fontsize=14,
            color=ORANGE if cfg["arrow"] else FAINT, fontfamily=MONO,
            fontweight="bold", zorder=3)
    if cfg["arrow"]:
        ax.add_patch(FancyArrowPatch((X0 + 17.0, 54.0), (X0 + 17.0, 42.5),
                                     arrowstyle="-|>", mutation_scale=22,
                                     linewidth=2.6, linestyle=(0, (4, 3)),
                                     color=ORANGE, zorder=4))
        ax.text(X0 + 21.0, 48.0, "only after the load log is checked", ha="left",
                va="center", fontsize=12, color=ORANGE, fontfamily=MONO, zorder=4)
    else:
        ax.text(X0 + 37.0, 35.5, "not a deletion target", ha="left", va="center",
                fontsize=12.5, color=MUTED, fontfamily=MONO, zorder=4)

    ax.add_patch(Rectangle((X0, 12.0), 91.0, 9.0, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.6, zorder=3, joinstyle="miter"))
    ax.text(X0 + 3.0, 16.5, cfg["foot"], ha="left", va="center", fontsize=13,
            color=INK, fontfamily=MONO, zorder=4)
    save(fig, OUT, state)


if __name__ == "__main__":
    for s in STATES:
        draw(s)
