#!/usr/bin/env python3
"""5.5 벡터화 전개 — 두 겹 반복문이 배열 연산 네 단계로 펴지는 과정.

상태 4개: subtract(docs - query) / square(** 2) / sum(sum(axis=1)) / sqrt(np.sqrt).
바깥 반복 5회 = 행, 안쪽 반복 3회 = 열로 같은 칸에 대응시킨다.
프레임 안 한글 금지 · 고정 캔버스 1280x720.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, cell, label, outline, save,
                        title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "vectorize-unfold-states"

DOCS = [["0.2", "0.4", "0.1"],
        ["0.9", "0.1", "0.7"],
        ["0.25", "0.5", "0.15"],
        ["0.0", "0.0", "0.0"],
        ["0.1", "0.45", "0.2"]]
QUERY = ["0.2", "0.5", "0.1"]
DIFF = [["0.0", "-0.1", "0.0"],
        ["0.7", "-0.4", "0.6"],
        ["0.05", "0.0", "0.05"],
        ["-0.2", "-0.5", "-0.1"],
        ["-0.1", "-0.05", "0.1"]]
SQUARE = [["0.0", "0.01", "0.0"],
          ["0.49", "0.16", "0.36"],
          ["0.0025", "0.0", "0.0025"],
          ["0.04", "0.25", "0.01"],
          ["0.01", "0.0025", "0.01"]]
SUMS = ["0.01", "1.01", "0.005", "0.3", "0.0225"]
DIST = ["0.1", "1.005", "0.0707", "0.5477", "0.15"]

S = 8.5
Y_TOP = 78.0
X_L = 16.0


def grid(ax, x0, y_top, values, face, edge, tcol, lw=2.6, fs=12, s=S):
    for r, rowv in enumerate(values):
        for c, v in enumerate(rowv):
            cell(ax, x0 + c * s, y_top - (r + 1) * s, v, s=s, face=face,
                 edge=edge, tcol=tcol, lw=lw, fs=fs)


def left_docs(ax, hot):
    grid(ax, X_L, Y_TOP, DOCS,
         "#ffffff", INK if hot else FAINT, INK if hot else MUTED,
         lw=2.6 if hot else 1.4)
    label(ax, X_L + 1.5 * S, Y_TOP + 5.0, "docs  (5, 3)",
          color=INK if hot else MUTED, size=15, mono=True)
    # query 행 — docs 격자 바로 아래, 라벨은 오른쪽에 두어 하단 문장과 겹치지 않게 한다.
    y_q = Y_TOP - 6.2 * S
    grid(ax, X_L, y_q + S, [QUERY],
         PRIMARY_FILL if hot else "#ffffff", PRIMARY if hot else FAINT,
         INK if hot else MUTED, lw=2.8 if hot else 1.4)
    label(ax, X_L + 3 * S + 5, y_q + S / 2, "query  (3,)", ha="left",
          color=PRIMARY if hot else MUTED, size=15, mono=True)


def loop_note(ax):
    label(ax, CX, 9.0,
          "outer loop over 5 docs = the rows      inner loop over 3 dims = the columns",
          color=MUTED, size=16, mono=True)


def draw(state):
    fig, ax = canvas()
    x_mid = X_L + 3 * S + 26.0

    if state == "subtract":
        title(ax, "step 1  --  docs - query      one subtraction per cell")
        left_docs(ax, True)
        arrow(ax, X_L + 3 * S + 5, Y_TOP - 2.5 * S, x_mid - 6, Y_TOP - 2.5 * S,
              color=PRIMARY, lw=3.0)
        grid(ax, x_mid, Y_TOP, DIFF, PRIMARY_FILL, PRIMARY, INK, lw=2.8)
        label(ax, x_mid + 1.5 * S, Y_TOP + 5.0, "diff  (5, 3)",
              color=PRIMARY, size=15, mono=True)
        label(ax, CX, 18.0,
              "the query row is reused for all 5 documents",
              color=INK, size=18)
        loop_note(ax)
        save(fig, OUT, state)
        return

    if state == "square":
        title(ax, "step 2  --  ** 2      still (5, 3), nothing collapsed yet")
        grid(ax, X_L, Y_TOP, DIFF, "#ffffff", FAINT, MUTED, lw=1.4)
        label(ax, X_L + 1.5 * S, Y_TOP + 5.0, "diff  (5, 3)", color=MUTED, size=15, mono=True)
        arrow(ax, X_L + 3 * S + 5, Y_TOP - 2.5 * S, x_mid - 6, Y_TOP - 2.5 * S,
              color=PRIMARY, lw=3.0)
        grid(ax, x_mid, Y_TOP, SQUARE, PRIMARY_FILL, PRIMARY, INK, lw=2.8, fs=11)
        label(ax, x_mid + 1.5 * S, Y_TOP + 5.0, "squared  (5, 3)",
              color=PRIMARY, size=15, mono=True)
        label(ax, CX, 18.0, "every value is now positive, the shape is unchanged",
              color=INK, size=18)
        loop_note(ax)
        save(fig, OUT, state)
        return

    if state == "sum":
        title(ax, "step 3  --  .sum(axis=1)      axis 1 disappears")
        grid(ax, X_L, Y_TOP, SQUARE, "#ffffff", INK, INK, lw=2.4, fs=11)
        label(ax, X_L + 1.5 * S, Y_TOP + 5.0, "squared  (5, 3)", color=INK, size=15, mono=True)
        for r in range(5):
            arrow(ax, X_L + 3 * S + 4, Y_TOP - (r + 0.5) * S,
                  x_mid - 4, Y_TOP - (r + 0.5) * S, color=ORANGE, lw=2.2)
        grid(ax, x_mid, Y_TOP, [[v] for v in SUMS], ORANGE_FILL, ORANGE, INK, lw=2.8)
        label(ax, x_mid + S / 2, Y_TOP + 5.0, "(5,)", color=ORANGE, size=15, mono=True)
        label(ax, CX, 18.0, "3 numbers per row become 1  --  one sum per document",
              color=ORANGE, size=18)
        label(ax, CX, 8.5, "sum(axis=0) would leave (3,) and answer a different question",
              color=MUTED, size=16, mono=True)
        save(fig, OUT, state)
        return

    title(ax, "step 4  --  np.sqrt      5 distances, one per document")
    grid(ax, X_L + 2 * S, Y_TOP, [[v] for v in SUMS], "#ffffff", INK, INK, lw=2.4)
    label(ax, X_L + 2.5 * S, Y_TOP + 5.0, "(5,)", color=INK, size=15, mono=True)
    xr = X_L + 3 * S + 30.0
    arrow(ax, X_L + 3 * S + 4, Y_TOP - 2.5 * S, xr - 6, Y_TOP - 2.5 * S,
          color=PRIMARY, lw=3.0)
    grid(ax, xr, Y_TOP, [[v] for v in DIST], PRIMARY_FILL, PRIMARY, INK, lw=2.8, fs=11)
    label(ax, xr + S / 2, Y_TOP + 5.0, "dist  (5,)", color=PRIMARY, size=15, mono=True)
    outline(ax, xr, Y_TOP - 3 * S, S, S, color=ORANGE, lw=3.4)
    label(ax, xr + S + 6, Y_TOP - 2.5 * S, "argmin -> 2   the nearest document",
          ha="left", color=ORANGE, size=16, mono=True)
    label(ax, CX, 17.0, "the check that matters:  one distance per document, so (5,)",
          color=INK, size=18)
    label(ax, CX, 7.5, "np.sqrt(((docs - query) ** 2).sum(axis=1))",
          color=PRIMARY, size=17, mono=True)
    save(fig, OUT, "sqrt")


for st in ["subtract", "square", "sum", "sqrt"]:
    draw(st)
