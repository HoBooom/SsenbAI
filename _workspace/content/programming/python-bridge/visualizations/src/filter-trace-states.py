#!/usr/bin/env python3
"""filter-trace-states — 주문 한 행이 세 판단 지점을 지나 통과하거나 제외되는 흐름.

절: loops-and-conditionals
상태: gates(판단 지점) / pass(통과) / excluded(제외 경로)
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, SANS, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "filter-trace-states"

GATES = [
    ('status == "paid"', "not_paid", 2),
    ("is_test == False", "test", 1),
    ("quantity > 0", "non_positive", 1),
]
GX = [18.0, 41.0, 64.0]      # 관문 박스 왼쪽 x
GW, GY, GH = 20.0, 56.0, 11.0
DROP_Y = 30.0


def box(ax, x, y, w, h, text, sub, edge, face, tcol, size=15, scol=MUTED):
    band(ax, x, y, w, h, face, edge, 2.6)
    ax.text(x + w / 2, y + h / 2 + h * 0.20, text, ha="center", va="center",
            fontsize=size, color=tcol, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.text(x + w / 2, y + h / 2 - h * 0.26, sub, ha="center", va="center",
            fontsize=12, color=scol, fontfamily=SANS, fontweight="bold", zorder=4)


def arrow(ax, x0, y0, x1, y1, color, lw=2.8, rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=17, linewidth=lw, color=color, zorder=5,
                                 connectionstyle=f"arc3,rad={rad}"))


def frame(state):
    fig, ax = canvas()
    keep = state == "pass"
    drop = state == "excluded"
    title(ax, "one row, three gates - kept once or dropped once")

    main = PRIMARY if keep else (FAINT if drop else INK)
    side = ORANGE if drop else (FAINT if keep else INK)
    sidefill = ORANGE_FILL if drop else "#ffffff"

    # 입력 행
    box(ax, 2.0, GY, 14.0, GH, "one order", "row from orders",
        PRIMARY if keep else INK, PRIMARY_FILL if keep else "#ffffff",
        PRIMARY if keep else INK, size=14)

    prev_x = 16.0
    for i, (cond, reason, count) in enumerate(GATES):
        gcol = PRIMARY if keep else (ORANGE if drop else INK)
        gfill = PRIMARY_FILL if keep else "#ffffff"
        arrow(ax, prev_x, GY + GH / 2, GX[i] - 0.6, GY + GH / 2, main)
        box(ax, GX[i], GY, GW, GH, cond, f"gate {i + 1}", gcol, gfill, gcol, size=14)
        prev_x = GX[i] + GW
        # 제외 경로
        cx = GX[i] + GW / 2
        arrow(ax, cx, GY - 0.6, cx, DROP_Y + GH + 0.6, side)
        box(ax, GX[i] + 1.0, DROP_Y, GW - 2.0, GH, reason,
            f'excluded: {count}', side, sidefill, side, size=13,
            scol=MUTED if drop else FAINT)

    # 통과 출구
    arrow(ax, prev_x, GY + GH / 2, 85.4, GY + GH / 2, main)
    box(ax, 86.0, GY, 10.0, GH, "+", "paid_total",
        PRIMARY if keep else INK, PRIMARY_FILL if keep else "#ffffff",
        PRIMARY if keep else INK, size=20)

    if state == "gates":
        note(ax, 50, 16, "the row meets the gates in this order, top line first",
             color=INK, size=17, ha="center")
    elif state == "pass":
        note(ax, 50, 16, "all three gates open  ->  the amount joins paid_total",
             color=INK, size=17, ha="center")
        note(ax, 50, 9, "O-1001 and O-1003 take this road", color=MUTED, size=14, ha="center")
    else:
        note(ax, 50, 16, "the first closed gate wins - one row, one reason",
             color=INK, size=17, ha="center")
        note(ax, 50, 9, "2 + 1 + 1 dropped, 2 kept, 6 rows accounted for",
             color=MUTED, size=14, ha="center")
    save(fig, OUT, state)


for s in ("gates", "pass", "excluded"):
    frame(s)
