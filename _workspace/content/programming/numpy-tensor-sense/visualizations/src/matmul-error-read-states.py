#!/usr/bin/env python3
"""5.6 matmul shape 에러 판독 — 어긋난 안쪽 축 -> 메시지 해독 -> 생성 지점 수정.

상태 3개: inner(안쪽 축 3 vs 2) / decode(operand 1 / core dimension 0 / size 2 vs 3) /
fix(W를 (3, 2)로 만들어 (4, 2) 획득).
프레임 안 한글 금지 · 고정 캔버스 1280x720.
"""
import sys
from pathlib import Path

from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, cell, label, outline, save,
                        title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "matmul-error-read-states"

RED = "#c81e1e"
RED_FILL = "#fbdcdc"
S = 11.0


def block(ax, x0, y_top, rows, cols, face, edge, tcol, lw=2.4, s=S):
    for r in range(rows):
        for c in range(cols):
            cell(ax, x0 + c * s, y_top - (r + 1) * s, "0", s=s, face=face,
                 edge=edge, tcol=tcol, lw=lw, fs=14)


def draw_inner():
    fig, ax = canvas()
    title(ax, "X (4, 3) @ W (2, 5)   --   the two inner axes must agree")
    s = 9.0
    y = 78.0
    x1 = 24.0
    block(ax, x1, y, 4, 3, "#ffffff", INK, MUTED, s=s)
    label(ax, x1 + 1.5 * s, y + 4.5, "X  (4, 3)   (batch, input_features)",
          color=INK, size=15, mono=True)

    x2 = x1 + 3 * s + 30.0
    label(ax, x2 - 15.0, y - 2 * s, "@", color=INK, size=24, mono=True)
    block(ax, x2, y, 2, 5, "#ffffff", INK, MUTED, s=s)
    label(ax, x2 + 2.5 * s, y + 4.5, "W  (2, 5)   made by the layer init",
          color=RED, size=15, mono=True)

    # 안쪽 축: X의 마지막 축(열 3개) vs W의 첫 축(행 2개).
    outline(ax, x1 + 2 * s, y - 4 * s, s, 4 * s, color=RED, lw=3.4)
    label(ax, x1 + 2.5 * s, y - 4 * s - 5.0, "3", color=RED, size=20, mono=True)
    outline(ax, x2, y - 2 * s, 5 * s, 2 * s, color=RED, lw=3.4)
    label(ax, x2 - 5.0, y - s, "2", color=RED, size=20, mono=True)

    label(ax, CX, 30.0, "X.shape[-1] = 3      W.shape[0] = 2", color=RED, size=20, mono=True)
    label(ax, CX, 20.0, "the last axis of the left array meets the first axis of the right",
          color=INK, size=18)
    label(ax, CX, 10.0, "the message tells you they differ, not which array is wrong",
          color=MUTED, size=16)
    save(fig, OUT, "inner")


def draw_decode():
    fig, ax = canvas()
    title(ax, "reading the last line of the traceback")
    x = 14.0
    lines = [
        ("ValueError: matmul: Input operand 1 has a mismatch in its core", RED),
        ("dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?)", RED),
        ("(size 2 is different from 3)", RED),
    ]
    ax.add_patch(Rectangle((x - 4, 60.0), 150.0, 22.0, facecolor=RED_FILL,
                           edgecolor=RED, linewidth=2.6, zorder=1, joinstyle="miter"))
    for i, (t, col) in enumerate(lines):
        label(ax, x, 77.0 - i * 6.5, t, ha="left", color=col, size=15.5, mono=True)

    notes = [
        ("operand 1", "the RIGHT-hand array  ->  W"),
        ("core dimension 0", "its first axis  ->  W.shape[0] = 2"),
        ("size 2 vs 3", "W.shape[0] against X.shape[-1] = 3"),
    ]
    for i, (k, v) in enumerate(notes):
        yy = 47.0 - i * 10.0
        label(ax, x, yy, k, ha="left", color=PRIMARY, size=17, mono=True)
        label(ax, x + 46.0, yy, "=  " + v, ha="left", color=INK, size=17, mono=True)

    label(ax, CX, 11.0,
          "three facts, zero opinion about which line to change",
          color=MUTED, size=17)
    save(fig, OUT, "decode")


def draw_fix():
    fig, ax = canvas()
    title(ax, "the fix is at the creation site, not at the multiply")
    s = 9.0
    y = 78.0
    x1 = 20.0
    block(ax, x1, y, 4, 3, "#ffffff", INK, MUTED, s=s)
    label(ax, x1 + 1.5 * s, y + 4.5, "X  (4, 3)", color=INK, size=16, mono=True)

    x2 = x1 + 3 * s + 22.0
    label(ax, x2 - 11.0, y - 2 * s, "@", color=INK, size=24, mono=True)
    block(ax, x2, y, 3, 2, PRIMARY_FILL, PRIMARY, INK, lw=2.8, s=s)
    label(ax, x2 + s, y + 4.5, "W  (3, 2)", color=PRIMARY, size=16, mono=True)
    label(ax, x2 + s, y - 3 * s - 5.0, "np.zeros((3, 2))", color=PRIMARY, size=15, mono=True)

    x3 = x2 + 2 * s + 24.0
    label(ax, x3 - 12.0, y - 2 * s, "=", color=INK, size=24, mono=True)
    block(ax, x3, y, 4, 2, PRIMARY_FILL, PRIMARY, INK, lw=2.8, s=s)
    label(ax, x3 + s, y + 4.5, "scores  (4, 2)", color=PRIMARY, size=16, mono=True)

    label(ax, CX, 28.0, "3 meets 3, and the batch size 4 rides through untouched",
          color=INK, size=18)
    label(ax, CX, 18.0, "assert scores.shape == (4, 2)", color=PRIMARY, size=18, mono=True)
    label(ax, CX, 8.0, "W.T would give (5, 2) and still not match 3",
          color=MUTED, size=16, mono=True)
    save(fig, OUT, "fix")


draw_inner()
draw_decode()
draw_fix()
