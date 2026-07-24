#!/usr/bin/env python3
"""schema-contract-states — 스키마 계약과 들어온 배치를 세 검사로 대조 (§1).

상태: columns(컬럼 존재) → types(타입) → ranges(값 범위).
"""
from pathlib import Path

from textframe import (CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "schema-contract-states"

# (column, expected type, expected range, incoming type, incoming note, fail_state)
ROWS = [
    ("order_id",    "integer",  "-",         "int64",    "ok",             None),
    ("user_id",     "integer",  "-",         "int64",    "ok",             None),
    ("order_ts",    "datetime", "-",         "datetime", "ok",             None),
    ("region",      "string",   "-",         "string",   "ok",             None),
    ("channel",     "string",   "-",         "string",   "ok",             None),
    ("age",         "numeric",  "18 .. 100", "float64",  "max = 999.0",    "ranges"),
    ("amount",      "numeric",  "0 .. 1000", "text",     '"39.8" quoted',  "types"),
    ("is_refunded", "integer",  "0 .. 1",    "int64",    "ok",             None),
]

X_COL, X_TYPE, X_RANGE, X_IN = 7.0, 27.0, 45.0, 63.0
Y_HEAD, Y0, DY = 76.0, 68.0, 6.2

STATES = {
    "columns": ("CHECK 1  column presence", X_COL - 1.5, 18.0,
                "all 8 expected columns are present"),
    "types":   ("CHECK 2  column type",     X_TYPE - 1.5, 17.0,
                'amount arrived as text -> "39.8", not a number'),
    "ranges":  ("CHECK 3  value range",     X_RANGE - 1.5, 17.0,
                "age holds 999.0, far outside 18 .. 100"),
}


def draw(state):
    fig, ax = canvas()
    ax.text(50, 93, "Schema contract vs incoming batch", ha="center", va="center",
            fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")

    label, band_x, band_w, note = STATES[state]

    # 검사 대상 열 강조 띠
    ax.add_patch(Rectangle((band_x, Y0 - DY * 7.6), band_w, DY * 8.6 + 4.0,
                           facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.4,
                           zorder=1, joinstyle="miter"))

    ax.text(7, 84, "CONTRACT", ha="left", va="center", fontsize=13, color=PRIMARY,
            fontfamily=SANS, fontweight="bold")
    ax.text(63, 84, "INCOMING BATCH", ha="left", va="center", fontsize=13, color=MUTED,
            fontfamily=SANS, fontweight="bold")

    for x, head in ((X_COL, "column"), (X_TYPE, "type"), (X_RANGE, "range"),
                    (X_IN, "actual")):
        ax.text(x, Y_HEAD, head, ha="left", va="center", fontsize=13.5, color=MUTED,
                fontfamily=MONO, fontweight="bold", zorder=3)
    ax.plot([6, 94], [Y_HEAD - 3.4, Y_HEAD - 3.4], color=FAINT, linewidth=2, zorder=1)

    for i, (col, etype, erange, itype, inote, fail) in enumerate(ROWS):
        y = Y0 - i * DY
        hit = fail == state
        if hit:
            ax.add_patch(Rectangle((5.5, y - 2.6), 89, 5.2, facecolor=ORANGE_FILL,
                                   edgecolor=ORANGE, linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
        tc = INK if hit else INK
        for x, txt in ((X_COL, col), (X_TYPE, etype), (X_RANGE, erange)):
            ax.text(x, y, txt, ha="left", va="center", fontsize=14, color=tc,
                    fontfamily=MONO, fontweight="bold" if hit else "normal", zorder=4)
        ax.text(X_IN, y, itype, ha="left", va="center", fontsize=14,
                color=ORANGE if hit else MUTED, fontfamily=MONO,
                fontweight="bold" if hit else "normal", zorder=4)
        ax.text(X_IN + 12, y, inote, ha="left", va="center", fontsize=13,
                color=ORANGE if hit else FAINT, fontfamily=MONO,
                fontweight="bold" if hit else "normal", zorder=4)

    ax.text(7, 15.0, label, ha="left", va="center", fontsize=16, color=PRIMARY,
            fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(7, 9.5, note, ha="left", va="center", fontsize=14.5, color=INK,
            fontfamily=MONO, zorder=5)
    save(fig, OUT, state)


for s in STATES:
    draw(s)
