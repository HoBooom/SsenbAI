#!/usr/bin/env python3
"""5.3 마스크 적용 — 행 마스크는 표 구조를 지키고, 값 마스크는 행·열 위치를 지운다.

상태 2개: row-mask((6,) 마스크 -> (4, 4)) / value-mask(6x4 값 마스크 -> (7,)).
프레임 안 한글 금지 · 고정 캔버스 1280x720.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, cell, label, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "mask-shape-states"

SENSOR = [
    ["101", "22.4", "41", "0.12"],
    ["102", "23.1", "45", "0.18"],
    ["103", "-99.0", "47", "0.22"],
    ["104", "24.2", "130", "0.35"],
    ["105", "23.8", "52", "0.29"],
    ["106", "22.9", "49", "0.16"],
]
KEEP = [True, True, False, False, True, True]

S = 8.0
X0 = 26.0
Y_TOP = 78.0


def grid_at(ax, x0, y_top, values, style_fn, s=S, fs=13):
    for r, rowv in enumerate(values):
        for c, v in enumerate(rowv):
            st = style_fn(r, c, v)
            cell(ax, x0 + c * s, y_top - (r + 1) * s, v, s=s, fs=fs, **st)


def draw_row_mask():
    fig, ax = canvas()
    title(ax, "row mask of shape (6,)  ->  sensor[valid] keeps the columns")

    # (6,) 마스크 열
    mx = X0 - S - 7.0
    for r, k in enumerate(KEEP):
        cell(ax, mx, Y_TOP - (r + 1) * S, "T" if k else "F", s=S,
             face=PRIMARY_FILL if k else "#ffffff",
             edge=PRIMARY if k else FAINT,
             tcol=INK if k else MUTED, lw=2.8 if k else 1.6, fs=15)
    label(ax, mx + S / 2, Y_TOP + 5.0, "valid", color=PRIMARY, size=15, mono=True)
    label(ax, mx + S / 2, Y_TOP - 6 * S - 5.5, "(6,)", color=PRIMARY, size=15, mono=True)

    def style(r, c, v):
        keep = KEEP[r]
        return dict(face=PRIMARY_FILL if keep else "#ffffff",
                    edge=PRIMARY if keep else FAINT,
                    tcol=INK if keep else MUTED,
                    lw=2.6 if keep else 1.4)

    grid_at(ax, X0, Y_TOP, SENSOR, style)
    label(ax, X0 + 2 * S, Y_TOP + 5.0, "sensor  (6, 4)", color=INK, size=16, mono=True)

    # 결과 표
    rx = X0 + 4 * S + 24.0
    arrow(ax, X0 + 4 * S + 5, Y_TOP - 3 * S, rx - 5, Y_TOP - 3 * S, color=PRIMARY, lw=3.0)
    kept = [SENSOR[i] for i, k in enumerate(KEEP) if k]
    grid_at(ax, rx, Y_TOP - S, kept,
            lambda r, c, v: dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, lw=2.6))
    label(ax, rx + 2 * S, Y_TOP + 4.0, "sensor[valid]  (4, 4)",
          color=PRIMARY, size=16, mono=True)

    label(ax, CX, 15.0, "one True or False per row  --  the four columns stay attached",
          color=INK, size=17)
    label(ax, CX, 6.5, "shape (6,) matches axis 0, so whole rows are selected",
          color=MUTED, size=16, mono=True)
    save(fig, OUT, "row-mask")


def draw_value_mask():
    fig, ax = canvas()
    title(ax, "value mask of shape (6, 4)  ->  sensor[sensor > 100] flattens")

    def style(r, c, v):
        hot = float(v) > 100
        return dict(face=ORANGE_FILL if hot else "#ffffff",
                    edge=ORANGE if hot else FAINT,
                    tcol=INK if hot else MUTED,
                    lw=2.6 if hot else 1.4)

    grid_at(ax, X0, Y_TOP, SENSOR, style)
    label(ax, X0 + 2 * S, Y_TOP + 5.0, "sensor > 100  tested per cell",
          color=ORANGE, size=16, mono=True)

    picked = [v for rowv in SENSOR for v in rowv if float(v) > 100]
    rx = X0 + 4 * S + 24.0
    arrow(ax, X0 + 4 * S + 5, Y_TOP - 3 * S, rx - 5, Y_TOP - 3 * S, color=ORANGE, lw=3.0)
    for i, v in enumerate(picked):
        cell(ax, rx + i * S, Y_TOP - 3.5 * S, v, s=S, face=ORANGE_FILL,
             edge=ORANGE, tcol=INK, lw=2.6, fs=13)
    label(ax, rx + len(picked) * S / 2, Y_TOP - 2.5 * S + 3.0,
          "result  (7,)", color=ORANGE, size=16, mono=True)

    label(ax, CX, 17.0, "the ids 101 .. 106 came along because they are also above 100",
          color=INK, size=17)
    label(ax, CX, 8.5, "row and column positions are gone  --  to filter rows, mask one column first",
          color=ORANGE, size=17)
    save(fig, OUT, "value-mask")


draw_row_mask()
draw_value_mask()
