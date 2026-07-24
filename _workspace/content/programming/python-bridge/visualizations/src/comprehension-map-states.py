#!/usr/bin/env python3
"""comprehension-map-states — for문 세 줄의 조각이 컴프리헨션 한 줄의 어디로 가는가.

절: comprehensions
상태: loop(for문) / comprehension(한 줄) / mapping(조각 대응)
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, SANS, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "comprehension-map-states"

CW = 0.996  # mono char width at fontsize 16 in 0..100 coords


def segs(ax, x, y, parts, size=16):
    """parts: [(text, color)] — 이어 붙여 그리고 각 조각의 (x0, x1)을 돌려준다."""
    spans, cur = [], x
    for text, color in parts:
        w = len(text) * CW
        ax.text(cur, y, text, ha="left", va="center", fontsize=size, color=color,
                fontfamily=MONO, fontweight="bold", zorder=4)
        spans.append((cur, cur + w))
        cur += w
    return spans


def band(ax, x0, x1, y, color, fill):
    ax.add_patch(Rectangle((x0 - 0.6, y - 3.0), x1 - x0 + 1.2, 6.0, facecolor=fill,
                           edgecolor=color, linewidth=2.2, zorder=1, joinstyle="miter"))


def frame(state):
    fig, ax = canvas()
    loop_on = state in ("loop", "mapping")
    comp_on = state in ("comprehension", "mapping")
    map_on = state == "mapping"

    title(ax, "three lines, one line - the same work")

    lc = INK if loop_on else FAINT
    body_col = PRIMARY if map_on else lc
    iter_col = ORANGE if map_on else lc

    ax.text(8.0, 78.0, "loop", ha="left", va="center", fontsize=15, color=MUTED,
            fontfamily=SANS, fontweight="bold", zorder=4)
    segs(ax, 8.0, 70.0, [("with_tax = []", lc)])
    l2 = segs(ax, 8.0, 62.0, [("for ", lc), ("price in prices", iter_col), (":", lc)])
    l3 = segs(ax, 8.0, 54.0, [("    with_tax.append(", lc), ("int(price * 1.1)", body_col),
                              (")", lc)])

    ax.text(8.0, 34.0, "comprehension", ha="left", va="center", fontsize=15,
            color=MUTED, fontfamily=SANS, fontweight="bold", zorder=4)
    cc = INK if comp_on else FAINT
    c_body = PRIMARY if map_on else cc
    c_iter = ORANGE if map_on else cc
    cs = segs(ax, 8.0, 26.0, [("with_tax = [", cc), ("int(price * 1.1)", c_body),
                              (" for price in prices", c_iter), ("]", cc)])

    if map_on:
        band(ax, *l3[1], 54.0, PRIMARY, PRIMARY_FILL)
        band(ax, *l2[1], 62.0, ORANGE, ORANGE_FILL)
        band(ax, *cs[1], 26.0, PRIMARY, PRIMARY_FILL)
        band(ax, *cs[2], 26.0, ORANGE, ORANGE_FILL)
        ax.add_patch(FancyArrowPatch(((l3[1][0] + l3[1][1]) / 2, 51.0),
                                     ((cs[1][0] + cs[1][1]) / 2, 29.0),
                                     arrowstyle="-|>", mutation_scale=20,
                                     linewidth=2.8, color=PRIMARY, zorder=5,
                                     connectionstyle="arc3,rad=-0.25"))
        ax.add_patch(FancyArrowPatch(((l2[1][0] + l2[1][1]) / 2, 65.0),
                                     ((cs[2][0] + cs[2][1]) / 2, 29.0),
                                     arrowstyle="-|>", mutation_scale=20,
                                     linewidth=2.8, color=ORANGE, zorder=5,
                                     connectionstyle="arc3,rad=0.3"))
        note(ax, 66.0, 70.0, "what to build  ->  front", color=PRIMARY, size=15)
        note(ax, 66.0, 62.0, "what to walk over  ->  back", color=ORANGE, size=15)
        note(ax, 50.0, 12.0, "read the back first, then the front",
             color=INK, size=17, ha="center")
    elif state == "loop":
        note(ax, 50.0, 12.0, "make an empty list, walk, append one by one",
             color=INK, size=17, ha="center")
    else:
        note(ax, 50.0, 12.0, "same result: [13200, 8800, 1650]",
             color=INK, size=17, ha="center")
    save(fig, OUT, state)


for s in ("loop", "comprehension", "mapping"):
    frame(s)
