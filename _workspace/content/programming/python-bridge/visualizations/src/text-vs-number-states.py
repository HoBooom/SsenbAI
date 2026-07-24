#!/usr/bin/env python3
"""text-vs-number-states — 같은 12000이 타입에 따라 다른 연산 경로로 갈라진다.

절: variables-and-types
상태: number(정수 경로) / text(문자열 경로) / compare(나란히 대조)
"""
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, SANS, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "text-vs-number-states"


def box(ax, x, y, w, h, text, sub=None, edge=INK, face="#ffffff", tcol=INK,
        lw=2.4, size=17, mono=True, scol=MUTED):
    band(ax, x, y, w, h, face, edge, lw)
    ax.text(x + w / 2, y + h / 2 + (h * 0.20 if sub else 0), text, ha="center", va="center",
            fontsize=size, color=tcol, fontfamily=MONO if mono else SANS,
            fontweight="bold", zorder=4)
    if sub:
        ax.text(x + w / 2, y + h / 2 - h * 0.26, sub, ha="center", va="center", fontsize=12,
                color=scol, fontfamily=SANS, fontweight="bold", zorder=4)


def arrow(ax, x0, y0, x1, y1, color, lw=2.8):
    from matplotlib.patches import FancyArrowPatch
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=18, linewidth=lw, color=color, zorder=3))


def frame(state):
    fig, ax = canvas()
    num_on = state in ("number", "compare")
    txt_on = state in ("text", "compare")
    title(ax, "same 12000 - the type picks the road")

    # 공통 입력
    box(ax, 36, 74, 28, 10, "12000  3000", sub="values on the screen", edge=INK)

    ncol = PRIMARY if num_on else FAINT
    nfill = PRIMARY_FILL if num_on else "#ffffff"
    tcol = ORANGE if txt_on else FAINT
    tfill = ORANGE_FILL if txt_on else "#ffffff"

    arrow(ax, 44, 73, 26, 62, ncol)
    arrow(ax, 56, 73, 74, 62, tcol)
    ax.text(30, 68.5, "int", ha="center", va="center", fontsize=14, color=ncol,
            fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(70, 68.5, "str", ha="center", va="center", fontsize=14, color=tcol,
            fontfamily=SANS, fontweight="bold", zorder=5)

    # 왼쪽: 숫자 경로
    box(ax, 8, 50, 36, 11, "12000 + 3000", sub="+ means add",
        edge=ncol, face=nfill, tcol=ncol if num_on else FAINT, scol=MUTED if num_on else FAINT)
    arrow(ax, 26, 49, 26, 38, ncol)
    box(ax, 8, 26, 36, 11, "15000", sub="one number",
        edge=ncol, face=nfill, tcol=ncol if num_on else FAINT, size=22, scol=MUTED if num_on else FAINT)

    # 오른쪽: 문자열 경로
    box(ax, 56, 50, 36, 11, '"12000" + "3000"', sub="+ means join",
        edge=tcol, face=tfill, tcol=tcol if txt_on else FAINT, size=16, scol=MUTED if txt_on else FAINT)
    arrow(ax, 74, 49, 74, 38, tcol)
    box(ax, 56, 26, 36, 11, "120003000", sub="one longer text",
        edge=tcol, face=tfill, tcol=tcol if txt_on else FAINT, size=22, scol=MUTED if txt_on else FAINT)

    if state == "number":
        note(ax, 50, 15, "int + int  ->  arithmetic", color=INK, size=17, ha="center")
    elif state == "text":
        note(ax, 50, 15, "str + str  ->  characters glued together", color=INK, size=17, ha="center")
    else:
        note(ax, 50, 17, "same input, two answers - and no error either way",
             color=INK, size=17, ha="center")
        note(ax, 50, 10, "print() hides the quotes, so only type() can tell them apart",
             color=MUTED, size=14, ha="center")
    save(fig, OUT, state)


for s in ("number", "text", "compare"):
    frame(s)
