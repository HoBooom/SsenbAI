#!/usr/bin/env python3
"""5.4 브로드캐스팅 세 갈래 — 의도한 확장 / 명시적 에러 / 조용한 확장.

상태 3개: aligned((4,3)-(1,3)) / mismatch((4,3)+(4,) -> ValueError) /
exploded((4,)-(4,1) -> (4,4) 조용한 오답).
프레임 안 한글 금지 · 고정 캔버스 1280x720.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, cell, label, outline, save,
                        title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "broadcast-cases-states"

RED = "#c81e1e"
RED_FILL = "#fbdcdc"
S = 11.0


def grid(ax, x0, y_top, values, face, edge, tcol, lw=2.6, s=S, fs=14):
    for r, rowv in enumerate(values):
        for c, v in enumerate(rowv):
            cell(ax, x0 + c * s, y_top - (r + 1) * s, v, s=s, face=face,
                 edge=edge, tcol=tcol, lw=lw, fs=fs)


FEATURES = [["10", "100", "1"], ["12", "110", "2"],
            ["14", "120", "3"], ["16", "130", "4"]]
MEAN = [["13", "115", "2.5"]]
CENTERED = [["-3", "-15", "-1.5"], ["-1", "-5", "-0.5"],
            ["1", "5", "0.5"], ["3", "15", "1.5"]]


def draw_aligned():
    fig, ax = canvas()
    title(ax, "(4, 3)  -  (1, 3)  ->  (4, 3)     the intended broadcast")
    y = 70.0
    x1 = 14.0
    grid(ax, x1, y, FEATURES, "#ffffff", INK, INK)
    label(ax, x1 + 1.5 * S, y + 5.0, "features (4, 3)", color=INK, size=15, mono=True)

    x2 = x1 + 3 * S + 14.0
    label(ax, x2 - 7.0, y - 2 * S, "-", color=INK, size=26, mono=True)
    grid(ax, x2, y, MEAN, PRIMARY_FILL, PRIMARY, INK, lw=2.8)
    label(ax, x2 + 1.5 * S, y + 5.0, "mean (1, 3)", color=PRIMARY, size=15, mono=True)
    for r in range(1, 4):
        grid(ax, x2, y - r * S, MEAN, "#ffffff", PRIMARY, MUTED, lw=1.4)
    outline(ax, x2, y - 4 * S, 3 * S, 4 * S, color=PRIMARY, lw=3.0, ls="--")
    label(ax, x2 + 1.5 * S, y - 4 * S - 5.5, "stretched to 4 rows",
          color=PRIMARY, size=15, mono=True)

    x3 = x2 + 3 * S + 20.0
    label(ax, x3 - 8.0, y - 2 * S, "=", color=INK, size=26, mono=True)
    grid(ax, x3, y, CENTERED, PRIMARY_FILL, PRIMARY, INK, lw=2.8)
    label(ax, x3 + 1.5 * S, y + 5.0, "centered (4, 3)", color=PRIMARY, size=15, mono=True)

    label(ax, CX, 12.5, "shape in == shape out, and every column mean is 0",
          color=INK, size=18)
    label(ax, CX, 4.0, "one mean per feature, the same one for all samples",
          color=MUTED, size=16, mono=True)
    save(fig, OUT, "aligned")


def draw_mismatch():
    fig, ax = canvas()
    title(ax, "(4, 3)  +  (4,)  ->  ValueError     the explicit shape error")
    s = 9.0
    y = 78.0
    x1 = 40.0
    grid(ax, x1, y, [["0"] * 3 for _ in range(4)], "#ffffff", INK, MUTED, s=s)
    label(ax, x1 + 1.5 * s, y + 4.5, "a  (4, 3)", color=INK, size=16, mono=True)

    x2 = x1 + 3 * s + 24.0
    label(ax, x2 - 12.0, y - 2 * s, "+", color=INK, size=24, mono=True)
    grid(ax, x2, y - 1.5 * s, [["0"] * 4], RED_FILL, RED, INK, lw=2.8, s=s)
    label(ax, x2 + 2 * s, y - 1.5 * s + 4.5, "b  (4,)", color=RED, size=16, mono=True)

    # 오른쪽 끝 축끼리 대조: a의 마지막 축 3, b의 마지막 축 4.
    outline(ax, x1 + 2 * s, y - 4 * s, s, 4 * s, color=RED, lw=3.4)
    label(ax, x1 + 2.5 * s, y - 4 * s - 5.0, "3", color=RED, size=20, mono=True)
    outline(ax, x2, y - 2.5 * s, 4 * s, s, color=RED, lw=3.4)
    label(ax, x2 + 2 * s, y - 2.5 * s - 5.0, "4", color=RED, size=20, mono=True)

    label(ax, CX, 30.0, "numpy lines the shapes up from the RIGHT end",
          color=INK, size=18)
    label(ax, CX, 21.0, "3  vs  4       neither is 1, so it stops here",
          color=RED, size=19, mono=True)
    label(ax, CX, 11.5,
          "operands could not be broadcast together with shapes (4,3) (4,)",
          color=RED, size=15, mono=True)
    label(ax, CX, 3.5,
          "b[:, None] gives (4, 1) if b is one value per sample",
          color=MUTED, size=16, mono=True)
    save(fig, OUT, "mismatch")


def draw_exploded():
    fig, ax = canvas()
    title(ax, "(4,)  -  (4, 1)  ->  (4, 4)     the silent expansion")
    y = 72.0
    x1 = 12.0
    grid(ax, x1, y - 1.5 * S, [["1", "2", "3", "4"]], "#ffffff", INK, INK)
    label(ax, x1 + 2 * S, y - 1.5 * S + 5.0, "pred  (4,)", color=INK, size=15, mono=True)

    x2 = x1 + 4 * S + 12.0
    label(ax, x2 - 7.0, y - 2 * S, "-", color=INK, size=26, mono=True)
    grid(ax, x2, y, [["1.5"], ["2.5"], ["3.5"], ["4.5"]], "#ffffff", INK, INK)
    label(ax, x2 + S / 2, y + 5.0, "true  (4, 1)", color=INK, size=15, mono=True)

    x3 = x2 + S + 16.0
    label(ax, x3 - 8.0, y - 2 * S, "=", color=INK, size=26, mono=True)
    err = [["-0.5", "0.5", "1.5", "2.5"],
           ["-1.5", "-0.5", "0.5", "1.5"],
           ["-2.5", "-1.5", "-0.5", "0.5"],
           ["-3.5", "-2.5", "-1.5", "-0.5"]]
    for r in range(4):
        for c in range(4):
            diag = (r == c)
            cell(ax, x3 + c * S, y - (r + 1) * S, err[r][c], s=S,
                 face=ORANGE_FILL if diag else "#ffffff",
                 edge=ORANGE if diag else FAINT,
                 tcol=INK if diag else MUTED,
                 lw=2.8 if diag else 1.4, fs=14)
    label(ax, x3 + 2 * S, y + 5.0, "err  (4, 4)  --  16 numbers",
          color=ORANGE, size=15, mono=True)

    label(ax, CX, 22.0, "only the 4 diagonal cells compare the same sample",
          color=ORANGE, size=18)
    label(ax, CX, 13.0, "(err ** 2).mean() -> 2.75      the honest value is 0.25",
          color=INK, size=17, mono=True)
    label(ax, CX, 5.0, "no error was raised  --  the result just got bigger",
          color=MUTED, size=16)
    save(fig, OUT, "exploded")


draw_aligned()
draw_mismatch()
draw_exploded()
