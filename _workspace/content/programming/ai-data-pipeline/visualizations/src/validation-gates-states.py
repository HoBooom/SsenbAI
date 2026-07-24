#!/usr/bin/env python3
"""validation-gates-states — 여섯 검증 게이트의 관측값과 정지 2상태 (섹션 validation-checklist).

난점: "검증을 넣는다"가 항목 목록으로만 읽히면, 각 조건이 어느 흐름 위에 서 있고 실패하면
무엇이 멈추는지 보이지 않는다.
표현: 흐름선 위의 게이트 다이어그램 + 관측값 칩(programming-data-track §6 — 파이프라인).

상태: pass(여섯 게이트가 실제 관측값을 들고 통과) / fail(중복 키에 첫 게이트가 멈춤).

주: 팔레트에 적색이 없으므로 정지 표시는 ORANGE(대비강조)로 렌더한다(tools/viz/DESIGN.md).

실행: tools/viz/.venv/bin/python validation-gates-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "validation-gates-states"

SRC_X, TRUNK_Y = 3.0, 52.0
SPLIT_X = 46.0
TOP_Y, BOT_Y = 72.0, 30.0
END_X = 88.0

# (x, y, name, observed)
TRUNK_GATES = [
    (25.0, TRUNK_Y, "line_id_unique", "6/6 unique"),
    (38.5, TRUNK_Y, "known_customers", "{13085,16321}"),
]
TOP_GATES = [
    (52.0, TOP_Y, "positive_price", "min Price=2.10"),
    (70.0, TOP_Y, "history_before_as_of", "4 lines / max 07:45"),
]
BOT_GATES = [
    (58.0, BOT_Y, "label_inside_window", "2 lines / 10:33"),
]


def gate(ax, x, y, name, observed, color, live=True, stop=False):
    face = "#ffffff" if not stop else ORANGE_FILL
    ax.add_patch(Rectangle((x - 1.6, y - 6.0), 3.2, 12.0, facecolor=face,
                           edgecolor=color, linewidth=2.8, zorder=5,
                           joinstyle="miter"))
    ax.text(x, y + 9.0, name, ha="center", va="center", fontsize=11.5,
            color=color, fontfamily=MONO, fontweight="bold", zorder=5)
    txt = observed if live else "not reached"
    ax.text(x, y - 9.2, txt, ha="center", va="center", fontsize=11.5,
            color=color if live else FAINT, fontfamily=MONO,
            fontweight="bold", zorder=5)
    if stop:
        ax.text(x, y, "X", ha="center", va="center", fontsize=15,
                color=ORANGE, fontweight="bold", zorder=6)


def line(ax, x0, x1, y, color, lw=3.0):
    ax.plot([x0, x1], [y, y], color=color, linewidth=lw, zorder=2,
            solid_capstyle="butt")


def box(ax, x, y, w, h, top, bottom, edge, face, fs=14):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8, zorder=4, joinstyle="miter"))
    ax.text(x + w / 2, y + h * 0.63, top, ha="center", va="center", fontsize=fs,
            color=edge, fontweight="bold", zorder=5)
    ax.text(x + w / 2, y + h * 0.27, bottom, ha="center", va="center",
            fontsize=fs - 2, color=edge, fontfamily=MONO, fontweight="bold",
            zorder=5)


def draw(state):
    fig, ax = canvas()
    ok = state == "pass"
    down = INK if ok else FAINT
    hist_c = PRIMARY if ok else FAINT
    lab_c = ORANGE if ok else FAINT

    title(ax, "Six gates carry observed values, not the word PASS" if ok
          else "One duplicated key stops the run at the first gate")

    box(ax, SRC_X, TRUNK_Y - 6.5, 15.0, 13.0, "clean events", "6 lines", INK,
        "#ffffff", fs=13)
    line(ax, SRC_X + 15.0, SPLIT_X, TRUNK_Y, INK)

    g0 = TRUNK_GATES[0]
    gate(ax, g0[0], g0[1], g0[2], g0[3] if ok else "duplicate [1]",
         INK if ok else ORANGE, live=True, stop=not ok)
    gate(ax, *TRUNK_GATES[1], down, live=ok)

    # split
    ax.plot([SPLIT_X, SPLIT_X], [BOT_Y, TOP_Y], color=down, linewidth=3.0,
            zorder=2)
    line(ax, SPLIT_X, END_X - 14.0, TOP_Y, hist_c)
    line(ax, SPLIT_X, END_X - 14.0, BOT_Y, lab_c)
    ax.add_patch(FancyArrowPatch((END_X - 14.5, TOP_Y), (END_X - 12.5, TOP_Y),
                                 arrowstyle="-|>", mutation_scale=18,
                                 linewidth=3.0, color=hist_c, zorder=3,
                                 shrinkA=0, shrinkB=0))
    ax.add_patch(FancyArrowPatch((END_X - 14.5, BOT_Y), (END_X - 12.5, BOT_Y),
                                 arrowstyle="-|>", mutation_scale=18,
                                 linewidth=3.0, color=lab_c, zorder=3,
                                 shrinkA=0, shrinkB=0))

    for g in TOP_GATES:
        gate(ax, *g, hist_c, live=ok)
    for g in BOT_GATES:
        gate(ax, *g, lab_c, live=ok)

    box(ax, END_X - 12.0, TOP_Y - 6.0, 12.0, 12.0, "history", "4", hist_c,
        PRIMARY_FILL if ok else "#ffffff", fs=13)
    box(ax, END_X - 12.0, BOT_Y - 6.0, 12.0, 12.0, "label", "2", lab_c,
        ORANGE_FILL if ok else "#ffffff", fs=13)

    # 6번째 게이트 — 두 갈래 사이의 비중첩
    ov_c = down
    ax.plot([80.0, 80.0], [TRUNK_Y + 6.5, TOP_Y - 6.5], color=ov_c,
            linewidth=2.0, linestyle=(0, (5, 3)), zorder=3)
    ax.plot([80.0, 80.0], [BOT_Y + 6.5, TRUNK_Y - 6.5], color=ov_c,
            linewidth=2.0, linestyle=(0, (5, 3)), zorder=3)
    ax.add_patch(Rectangle((68.0, TRUNK_Y - 6.5), 24.0, 13.0,
                           facecolor="#ffffff", edgecolor=ov_c, linewidth=2.6,
                           zorder=5, joinstyle="miter"))
    ax.text(80.0, TRUNK_Y + 2.7, "window_overlap", ha="center", va="center",
            fontsize=11.5, color=ov_c, fontfamily=MONO, fontweight="bold",
            zorder=6)
    ax.text(80.0, TRUNK_Y - 2.7, "empty" if ok else "not reached",
            ha="center", va="center", fontsize=12.5, color=ov_c,
            fontfamily=MONO, fontweight="bold", zorder=6)

    if ok:
        note(ax, 50, 12.5,
             "a passing gate still prints what it saw - 10:59:59 would still pass, but visibly close",
             color=INK, size=13.5, ha="center")
    else:
        note(ax, 50, 17.0, "ValueError: duplicate line_id: [1]", color=ORANGE,
             size=16, ha="center")
        note(ax, 50, 11.0,
             "the run stops with a key to investigate, and no later gate is trusted",
             color=MUTED, size=13, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 3.0), 96.0, 89.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("pass", "fail"):
    draw(s)
