#!/usr/bin/env python3
"""evidence-claim-action-flow — 근거에서 발견, 의심, 행동으로 (9.5).

상태: finding(출력 → 발견) → blocked(발견 → 원인 직행 금지) → action(의심 → 행동).
카드 숫자는 노트북 `nb-s5-evidence` 출력과 같다.
"""
from pathlib import Path

from matplotlib.patches import Rectangle, FancyArrowPatch

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "evidence-claim-action-flow"

STATES = {
    "finding": ("From output to a finding",
                "a finding restates a number, it adds nothing"),
    "blocked": ("The jump that breaks reports",
                "a finding does not become a cause on its own"),
    "action": ("Suspicion carries the finding forward",
               "name what must be checked, then what to do"),
}

BOX = dict(zorder=3, joinstyle="miter")


def card(ax, x, y, w, h, lines, title_text, edge, face, dim=False, size=13):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#ffffff" if dim else face,
                           edgecolor=FAINT if dim else edge, linewidth=2.8, **BOX))
    ax.text(x + w / 2, y + h - 5.0, title_text, ha="center", va="center", fontsize=13,
            color=FAINT if dim else edge, fontfamily=SANS, fontweight="bold", zorder=4)
    for i, ln in enumerate(lines):
        ax.text(x + w / 2, y + h - 12.0 - i * 5.0, ln, ha="center", va="center",
                fontsize=size, color=FAINT if dim else INK, fontfamily=MONO,
                fontweight="bold", zorder=4)


def arrow(ax, x0, x1, y, color, dashed=False):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>",
                                 mutation_scale=22, linewidth=2.8,
                                 linestyle=(0, (4, 3)) if dashed else "solid",
                                 color=color, zorder=4))


def draw(state):
    title, sub = STATES[state]
    fig, ax = canvas()
    ax.text(50, 92, title, ha="center", va="center", fontsize=20, color=INK,
            fontfamily=SANS, fontweight="bold")
    ax.text(50, 86, sub, ha="center", va="center", fontsize=13.5, color=MUTED,
            fontfamily=MONO)

    # 1. 코드 출력 카드
    card(ax, 4.0, 46.0, 22.0, 26.0,
         ["sex missing = 11", "by year 7 / 1 / 3"],
         "CODE OUTPUT", INK, "#ffffff", size=12.5)

    # 2. 발견 카드
    card(ax, 33.0, 46.0, 26.0, 26.0,
         ["11 of 344 rows", "have no sex value,", "7 of them in 2007"],
         "FINDING", PRIMARY, PRIMARY_FILL)
    arrow(ax, 26.5, 32.0, 59.0, PRIMARY)

    if state == "finding":
        ax.add_patch(Rectangle((66.0, 46.0), 30.0, 26.0, facecolor="#ffffff",
                               edgecolor=FAINT, linewidth=2.4, **BOX))
        ax.text(81.0, 59.0, "?", ha="center", va="center", fontsize=40, color=FAINT,
                fontfamily=SANS, fontweight="bold", zorder=4)
        ax.add_patch(Rectangle((6.0, 12.0), 88.0, 20.0, facecolor="#ffffff",
                               edgecolor=INK, linewidth=2.6, **BOX))
        ax.text(9.0, 25.5, "a finding is a number rewritten as a sentence",
                ha="left", va="center", fontsize=14, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=4)
        ax.text(9.0, 19.5, "sample size and denominator stay attached: 11 / 344 = 3.2%",
                ha="left", va="center", fontsize=13, color=MUTED, fontfamily=MONO, zorder=4)

    elif state == "blocked":
        card(ax, 66.0, 46.0, 30.0, 26.0,
             ["the 2007 survey", "used a different", "collection process"],
             "CAUSE", ORANGE, ORANGE_FILL)
        arrow(ax, 59.5, 65.0, 59.0, ORANGE, dashed=True)
        ax.add_patch(Rectangle((55.0, 55.0), 15.0, 8.0, facecolor=ORANGE_FILL,
                               edgecolor=ORANGE, linewidth=2.8, zorder=5, joinstyle="miter"))
        ax.text(62.5, 59.0, "NOT YET", ha="center", va="center", fontsize=12.5,
                color=ORANGE, fontfamily=SANS, fontweight="bold", zorder=6)
        ax.add_patch(Rectangle((6.0, 12.0), 88.0, 20.0, facecolor="#ffffff",
                               edgecolor=INK, linewidth=2.6, **BOX))
        ax.text(9.0, 25.5, "nothing in this table records why a value is missing",
                ha="left", va="center", fontsize=14, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=4)
        ax.text(9.0, 19.5, "the cause box needs field notes, not a larger sample",
                ha="left", va="center", fontsize=13, color=MUTED, fontfamily=MONO, zorder=4)

    else:
        card(ax, 66.0, 46.0, 30.0, 26.0,
             ["collection process", "differed by year?", "UNCONFIRMED"],
             "SUSPICION", ORANGE, ORANGE_FILL)
        arrow(ax, 59.5, 65.0, 59.0, ORANGE)
        card(ax, 33.0, 10.0, 26.0, 26.0,
             ["inspect field notes", "per survey year"],
             "NEXT ACTION", PRIMARY, PRIMARY_FILL)
        ax.add_patch(FancyArrowPatch((81.0, 45.0), (55.0, 36.5), arrowstyle="-|>",
                                     mutation_scale=22, linewidth=2.8, color=PRIMARY,
                                     zorder=4))
        card(ax, 66.0, 10.0, 30.0, 26.0,
             ["report split-level", "row counts next to", "any model score"],
             "NEXT ACTION", PRIMARY, PRIMARY_FILL)

    save(fig, OUT, state)


if __name__ == "__main__":
    for s in STATES:
        draw(s)
