#!/usr/bin/env python3
"""schema-contract-vs-batch — 계약과 들어온 배치를 세 층으로 대조 (9.1).

상태: type-check(타입) → allowed-check(허용 목록) → range-check(범위).
같은 배치가 세 검사에서 각각 다른 자리에 걸린다는 것이 학습 포인트다.
본문 표(열·타입·값)와 실습 셀의 `ranges` 계약 숫자를 그대로 쓴다.
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "schema-contract-vs-batch"

# (column, contract type, contract values, incoming value, note, fail_state)
ROWS = [
    ("species",           "string",  "Adelie|Chinstrap|Gentoo", '"Gentooo"', "not in allowed list", "allowed-check"),
    ("island",            "string",  "Biscoe|Dream|Torgersen",  '"Biscoe"',  "ok", None),
    ("bill_length_mm",    "numeric", "30 .. 65",                "390.0",     "unit error, outside 30..65", "range-check"),
    ("bill_depth_mm",     "numeric", "10 .. 25",                "18.7",      "ok", None),
    ("flipper_length_mm", "numeric", "160 .. 250",              "181.0",     "ok", None),
    ("body_mass_g",       "numeric", "2000 .. 7000",            '"3750"',    "quoted -> not numeric", "type-check"),
    ("sex",               "string",  "female|male|NA",          '"male"',    "ok", None),
    ("year",              "numeric", "2007 .. 2009",            "2009",      "ok", None),
]

X_COL, X_TYPE, X_VAL, X_IN, X_NOTE = 6.0, 25.0, 38.0, 60.0, 71.5
Y_HEAD, Y0, DY = 76.0, 68.5, 6.4

STATES = {
    "type-check": ("CHECK 1  column type",
                   "body_mass_g arrived quoted, so it is not a number",
                   X_TYPE - 1.5, 12.0),
    "allowed-check": ("CHECK 2  allowed values",
                      "Gentooo is a valid string but not an allowed species",
                      X_VAL - 1.5, 21.0),
    "range-check": ("CHECK 3  value range",
                    "bill_length_mm 390.0 is numeric but outside 30..65, only the range catches it",
                    X_VAL - 1.5, 21.0),
}


def draw(state):
    fig, ax = canvas()
    ax.text(50, 93, "Expected schema vs incoming data", ha="center", va="center",
            fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")

    label, note, band_x, band_w = STATES[state]
    ax.add_patch(Rectangle((band_x, Y0 - DY * 7.55), band_w, DY * 8.5 + 3.0,
                           facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.4,
                           zorder=1, joinstyle="miter"))

    ax.text(6, 84, "EXPECTED SCHEMA", ha="left", va="center", fontsize=13,
            color=PRIMARY, fontfamily=SANS, fontweight="bold")
    ax.text(60, 84, "INCOMING DATA", ha="left", va="center", fontsize=13,
            color=MUTED, fontfamily=SANS, fontweight="bold")

    for x, head in ((X_COL, "column"), (X_TYPE, "type"), (X_VAL, "allowed"),
                    (X_IN, "value"), (X_NOTE, "check result")):
        ax.text(x, Y_HEAD, head, ha="left", va="center", fontsize=13, color=MUTED,
                fontfamily=MONO, fontweight="bold", zorder=3)
    ax.plot([5, 96], [Y_HEAD - 3.5, Y_HEAD - 3.5], color=FAINT, linewidth=2, zorder=1)

    for i, (col, ctype, cval, ival, inote, fail) in enumerate(ROWS):
        y = Y0 - i * DY
        hit = fail == state
        if hit:
            ax.add_patch(Rectangle((4.6, y - 2.7), 91.5, 5.4, facecolor=ORANGE_FILL,
                                   edgecolor=ORANGE, linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
        w = "bold" if hit else "normal"
        for x, txt in ((X_COL, col), (X_TYPE, ctype), (X_VAL, cval)):
            ax.text(x, y, txt, ha="left", va="center", fontsize=13.5, color=INK,
                    fontfamily=MONO, fontweight=w, zorder=4)
        ax.text(X_IN, y, ival, ha="left", va="center", fontsize=13.5,
                color=ORANGE if hit else MUTED, fontfamily=MONO, fontweight=w, zorder=4)
        ax.text(X_NOTE, y, inote if hit else ("ok" if fail is None else ""),
                ha="left", va="center", fontsize=13,
                color=ORANGE if hit else FAINT, fontfamily=MONO, fontweight=w, zorder=4)

    ax.add_patch(Rectangle((5.5, 8.0), 89, 9.5, facecolor="#ffffff",
                           edgecolor=INK, linewidth=2.6, zorder=3, joinstyle="miter"))
    ax.text(8.5, 14.2, label, ha="left", va="center", fontsize=15.5, color=PRIMARY,
            fontfamily=SANS, fontweight="bold", zorder=4)
    ax.text(8.5, 10.6, note, ha="left", va="center", fontsize=13.5, color=INK,
            fontfamily=MONO, zorder=4)
    save(fig, OUT, state)


if __name__ == "__main__":
    for s in STATES:
        draw(s)
