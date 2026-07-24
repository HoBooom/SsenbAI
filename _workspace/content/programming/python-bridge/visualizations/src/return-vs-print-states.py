#!/usr/bin/env python3
"""return-vs-print-states — 값이 화면으로만 나가는 길과 호출자에게 돌아오는 길.

절: functions-and-return
상태: print(print만 한 함수) / return(return이 있는 함수)
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, SANS, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "return-vs-print-states"


def box(ax, x, y, w, h, text, sub, edge, face, tcol, size=16, scol=MUTED):
    band(ax, x, y, w, h, face, edge, 2.6)
    ax.text(x + w / 2, y + h / 2 + h * 0.20, text, ha="center", va="center",
            fontsize=size, color=tcol, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.text(x + w / 2, y + h / 2 - h * 0.26, sub, ha="center", va="center",
            fontsize=12, color=scol, fontfamily=SANS, fontweight="bold", zorder=4)


def arrow(ax, x0, y0, x1, y1, color, rad=0.0, lw=2.8):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=17, linewidth=lw, color=color,
                                 zorder=5, connectionstyle=f"arc3,rad={rad}"))


def line(ax, x0, y0, x1, y1, color, lw=2.8):
    ax.plot([x0, x1], [y0, y1], color=color, linewidth=lw, zorder=5,
            solid_capstyle="butt")


def frame(state):
    fig, ax = canvas()
    is_ret = state == "return"
    accent = PRIMARY if is_ret else ORANGE
    fill = PRIMARY_FILL if is_ret else ORANGE_FILL

    if is_ret:
        title(ax, "get_amount(2, 12000)  ->  the value comes back")
    else:
        title(ax, "show_amount(2, 12000)  ->  only None comes back")

    # 호출자
    caller = "returned = get_amount(...)" if is_ret else "shown = show_amount(...)"
    box(ax, 4.0, 60.0, 34.0, 12.0, caller, "caller", INK, "#ffffff", INK, size=14)
    # 함수 본문
    body = "return quantity * unit_price" if is_ret else "print(quantity * unit_price)"
    box(ax, 48.0, 60.0, 40.0, 12.0, body, "function body", INK, "#ffffff", INK, size=14)
    arrow(ax, 38.4, 66.0, 47.4, 66.0, INK)
    ax.text(43.0, 69.5, "2, 12000", ha="center", va="center", fontsize=12,
            color=MUTED, fontfamily=MONO, fontweight="bold", zorder=5)

    # 화면 경로 (print 함수에만 실제로 존재)
    screen_col = ORANGE if not is_ret else FAINT
    line(ax, 88.4, 66.0, 93.0, 66.0, screen_col)
    band(ax, 74.0, 78.0, 24.0, 10.0, ORANGE_FILL if not is_ret else "#ffffff",
         screen_col, 2.6)
    ax.text(86.0, 84.4, "24000", ha="center", va="center", fontsize=19,
            color=screen_col, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.text(86.0, 80.4, "screen", ha="center", va="center", fontsize=12,
            color=MUTED if not is_ret else FAINT, fontfamily=SANS,
            fontweight="bold", zorder=4)
    arrow(ax, 93.0, 66.0, 93.0, 77.4, screen_col)

    # 되돌아오는 값
    back_text = "24000" if is_ret else "None"
    box(ax, 48.0, 38.0, 40.0, 11.0, back_text,
        "handed back to the caller" if is_ret else "nothing was handed back",
        accent, fill, accent, size=20)
    arrow(ax, 68.0, 59.4, 68.0, 49.4, accent)
    line(ax, 47.4, 43.5, 16.0, 43.5, accent)
    arrow(ax, 16.0, 43.5, 16.0, 59.4, accent)

    # 다음 계산
    nxt = "returned + 3000  ->  27000" if is_ret else "shown + 3000  ->  TypeError"
    box(ax, 4.0, 20.0, 44.0, 11.0, nxt,
        "usable in the next step" if is_ret else "not usable",
        accent, fill, accent, size=14)
    arrow(ax, 30.0, 59.4, 30.0, 31.4, accent, lw=2.4)

    if is_ret:
        note(ax, 50, 11, "return hands the value to the caller - print does not",
             color=INK, size=17, ha="center")
    else:
        note(ax, 50, 11, "a function with no return hands back None",
             color=INK, size=17, ha="center")
    save(fig, OUT, state)


for s in ("print", "return"):
    frame(s)
