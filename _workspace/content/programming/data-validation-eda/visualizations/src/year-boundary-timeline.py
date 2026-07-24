#!/usr/bin/env python3
"""year-boundary-timeline — 조사 연도로 그은 분할 경계와 통계의 방향 (9.3).

상태: split(연도 경계와 행 수) → train-stats(train 통계의 단방향 적용).
카드 숫자는 노트북 `nb-s3-splits`·`nb-s3-train-stats` 출력과 동일하다.
"""
from pathlib import Path

from matplotlib.patches import Rectangle, FancyArrowPatch

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "year-boundary-timeline"

CARDS = [
    ("TRAIN", "2007", "rows 110", "complete 103", 8.0),
    ("VALID", "2008", "rows 114", "complete 113", 37.0),
    ("TEST",  "2009", "rows 120", "complete 117", 66.0),
]
CW, CY, CH = 26.0, 46.0, 22.0

STATS = ["fill median = 3900.0", "mass mean = 4122.5", "mass std  = 789.2"]

STATES = {
    "split": ("Survey year draws the boundary",
              "three splits, no shared year"),
    "train-stats": ("Statistics flow one way only",
                    "fitted on train, applied to valid and test"),
}


def draw(state):
    fig, ax = canvas()
    title, sub = STATES[state]
    ax.text(50, 92, title, ha="center", va="center", fontsize=20, color=INK,
            fontfamily=SANS, fontweight="bold")
    ax.text(50, 86, sub, ha="center", va="center", fontsize=13.5, color=MUTED,
            fontfamily=MONO)

    # 시간축
    ax.plot([6, 94], [40.0, 40.0], color=INK, linewidth=2.6, zorder=2)
    ax.add_patch(FancyArrowPatch((92.0, 40.0), (95.5, 40.0), arrowstyle="-|>",
                                 mutation_scale=20, linewidth=2.6, color=INK, zorder=3))
    ax.text(95.5, 35.5, "time", ha="right", va="center", fontsize=13, color=MUTED,
            fontfamily=MONO, fontweight="bold", zorder=3)

    for i, (role, year, rows, comp, x) in enumerate(CARDS):
        active = state == "train-stats" and i == 0
        face = PRIMARY_FILL if (i == 0 and state == "train-stats") else "#ffffff"
        edge = PRIMARY if i == 0 else INK
        ax.add_patch(Rectangle((x, CY), CW, CH, facecolor=face, edgecolor=edge,
                               linewidth=2.8, zorder=2, joinstyle="miter"))
        ax.text(x + CW / 2, CY + CH - 5.0, role, ha="center", va="center", fontsize=15,
                color=PRIMARY if i == 0 else INK, fontfamily=SANS, fontweight="bold", zorder=3)
        ax.text(x + CW / 2, CY + CH - 11.0, year, ha="center", va="center", fontsize=19,
                color=INK, fontfamily=MONO, fontweight="bold", zorder=3)
        ax.text(x + CW / 2, CY + 6.5, rows, ha="center", va="center", fontsize=13,
                color=INK, fontfamily=MONO, zorder=3)
        ax.text(x + CW / 2, CY + 2.8, comp, ha="center", va="center", fontsize=12.5,
                color=MUTED, fontfamily=MONO, zorder=3)
        # 축 눈금
        ax.plot([x + CW / 2, x + CW / 2], [40.0, 44.0], color=INK, linewidth=2.2, zorder=2)

    # 경계 점선
    for xb in (35.0, 64.0):
        ax.plot([xb, xb], [34.0, 72.0], color=FAINT, linewidth=2.2,
                linestyle=(0, (5, 4)), zorder=1)

    if state == "split":
        ax.add_patch(Rectangle((6.0, 10.0), 88.0, 18.0, facecolor="#ffffff",
                               edgecolor=INK, linewidth=2.6, zorder=3, joinstyle="miter"))
        ax.text(9.0, 22.5, "year ranges do not overlap:  train {2007}  valid {2008}  test {2009}",
                ha="left", va="center", fontsize=13.5, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=4)
        ax.text(9.0, 17.0, "row overlap between splits: 0",
                ha="left", va="center", fontsize=13.5, color=PRIMARY, fontfamily=MONO,
                fontweight="bold", zorder=4)
        ax.text(9.0, 12.8, "individual-level overlap: NOT VERIFIABLE (no id column)",
                ha="left", va="center", fontsize=13, color=MUTED, fontfamily=MONO, zorder=4)
    else:
        # train 통계 카드
        ax.add_patch(Rectangle((6.0, 8.0), 30.0, 20.0, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.8, zorder=3, joinstyle="miter"))
        ax.text(21.0, 24.5, "FITTED ON TRAIN", ha="center", va="center", fontsize=13,
                color=PRIMARY, fontfamily=SANS, fontweight="bold", zorder=4)
        for k, s in enumerate(STATS):
            ax.text(8.5, 19.5 - k * 4.2, s, ha="left", va="center", fontsize=12.5,
                    color=INK, fontfamily=MONO, fontweight="bold", zorder=4)

        # 단방향 적용 화살표
        for x in (50.0, 79.0):
            ax.add_patch(FancyArrowPatch((36.5, 18.0), (x - 3.0, 18.0),
                                         arrowstyle="-|>", mutation_scale=22,
                                         linewidth=2.8, color=PRIMARY, zorder=4))
            ax.add_patch(Rectangle((x - 3.0, 10.0), 18.0, 16.0, facecolor="#ffffff",
                                   edgecolor=INK, linewidth=2.4, zorder=3, joinstyle="miter"))
            ax.text(x + 6.0, 21.5, "APPLY", ha="center", va="center", fontsize=12.5,
                    color=INK, fontfamily=SANS, fontweight="bold", zorder=4)
            ax.text(x + 6.0, 15.0, "same values", ha="center", va="center", fontsize=12,
                    color=MUTED, fontfamily=MONO, zorder=4)

        # 역방향 금지
        ax.add_patch(FancyArrowPatch((79.0, 32.0), (24.0, 32.0), arrowstyle="-|>",
                                     mutation_scale=20, linewidth=2.6,
                                     linestyle=(0, (4, 3)), color=ORANGE, zorder=4))
        ax.add_patch(Rectangle((44.0, 28.5), 15.0, 7.0, facecolor=ORANGE_FILL,
                               edgecolor=ORANGE, linewidth=2.6, zorder=5, joinstyle="miter"))
        ax.text(51.5, 32.0, "NOT ALLOWED", ha="center", va="center", fontsize=11.5,
                color=ORANGE, fontfamily=SANS, fontweight="bold", zorder=6)

    save(fig, OUT, state)


if __name__ == "__main__":
    for s in STATES:
        draw(s)
