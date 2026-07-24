#!/usr/bin/env python3
"""contract-windows-states — 문제 계약의 두 시간창과 행 그레인 3상태 (섹션 problem-to-data-task).

난점: "기준 시점·입력 구간·라벨 구간·한 행"이 문장으로만 있으면 무엇이 입력이고 무엇이
정답인지, 최종 표가 몇 행인지 잡히지 않는다.
표현: 시간축 다이어그램 + 행 접힘 격자(programming-data-track §6 — 흐름·구조 / DataFrame 결과).

상태: windows(두 창과 as_of) / events(실제 8줄이 어느 창에 떨어지나) / grain(고객 3명 = 3행).

실행: tools/viz/.venv/bin/python contract-windows-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "contract-windows-states"

X0, X1 = 9.0, 93.0          # 07:00 .. 11:00
AXIS_Y = 58.0
BAND_H = 11.0


def tx(hours_from_7):
    return X0 + (X1 - X0) * hours_from_7 / 4.0


AS_OF = tx(3.0)


def band(ax, xa, xb, face, edge, y=AXIS_Y):
    ax.add_patch(Rectangle((xa, y), xb - xa, BAND_H, facecolor=face,
                           edgecolor=edge, linewidth=2.8, zorder=2,
                           joinstyle="miter"))


def axis(ax, dim=False):
    col = FAINT if dim else INK
    ax.plot([X0 - 3, X1 + 3], [AXIS_Y - 5.0, AXIS_Y - 5.0], color=col,
            linewidth=2.4, zorder=2, solid_capstyle="butt")
    for h, lab in ((0.0, "07:00"), (3.0, "10:00"), (4.0, "11:00")):
        x = tx(h)
        ax.plot([x, x], [AXIS_Y - 6.8, AXIS_Y - 5.0], color=col, linewidth=2.4,
                zorder=2)
        ax.text(x, AXIS_Y - 10.0, lab, ha="center", va="center", fontsize=14,
                color=MUTED if dim else INK, fontfamily=MONO,
                fontweight="bold", zorder=3)


def cutline(ax, y0, y1, strong=True):
    ax.plot([AS_OF, AS_OF], [y0, y1], color=INK if strong else FAINT,
            linewidth=2.6 if strong else 1.6,
            linestyle=(0, (5, 3)), zorder=4)


def tag(ax, cx, y, w, h, text, edge, face, fs=13):
    ax.add_patch(Rectangle((cx - w / 2, y), w, h, facecolor=face,
                           edgecolor=edge, linewidth=2.4, zorder=5,
                           joinstyle="miter"))
    ax.text(cx, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=edge, fontfamily=MONO, fontweight="bold", zorder=6)


def cell(ax, x, y, w, h, text, edge=INK, face="#ffffff", fs=13.5, mono=True):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.4, zorder=3, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=edge, fontfamily=MONO if mono else "DejaVu Sans",
            fontweight="bold", zorder=4)


def draw(state):
    fig, ax = canvas()

    if state == "windows":
        title(ax, "One as-of splits time into input and answer")
        band(ax, X0, AS_OF, PRIMARY_FILL, PRIMARY)
        band(ax, AS_OF, X1, ORANGE_FILL, ORANGE)
        ax.text((X0 + AS_OF) / 2, AXIS_Y + BAND_H / 2, "FEATURE WINDOW",
                ha="center", va="center", fontsize=17, color=PRIMARY,
                fontweight="bold", zorder=3)
        ax.text((AS_OF + X1) / 2, AXIS_Y + BAND_H / 2, "LABEL", ha="center",
                va="center", fontsize=17, color=ORANGE, fontweight="bold",
                zorder=3)
        axis(ax)
        cutline(ax, AXIS_Y - 7.0, AXIS_Y + BAND_H + 8.0)
        note(ax, AS_OF, AXIS_Y + BAND_H + 11.5, "as_of = 2009-12-01 10:00",
             color=INK, size=16, ha="center")
        note(ax, (X0 + AS_OF) / 2, AXIS_Y - 15.5, "[07:00, 10:00)",
             color=PRIMARY, size=15, ha="center")
        note(ax, (AS_OF + X1) / 2, AXIS_Y - 15.5, "[10:00, 11:00)",
             color=ORANGE, size=15, ha="center")
        note(ax, 50, 26.0,
             "left of the line may become input   -   right of the line is the answer",
             color=INK, size=15.5, ha="center")
        note(ax, 50, 19.0,
             "the boundary belongs to the label side:  < 10:00   vs   >= 10:00",
             color=MUTED, size=14, ha="center", weight="normal")

    elif state == "events":
        title(ax, "Where the eight source lines actually fall")
        band(ax, X0, AS_OF, PRIMARY_FILL, PRIMARY)
        band(ax, AS_OF, X1, ORANGE_FILL, ORANGE)
        axis(ax)
        cutline(ax, AXIS_Y - 7.0, AXIS_Y + BAND_H + 13.0)
        note(ax, AS_OF, AXIS_Y + BAND_H + 16.0, "as_of = 10:00", color=INK,
             size=15, ha="center")
        tag(ax, tx(0.75), AXIS_Y + BAND_H + 3.0, 27.0, 8.0,
            "07:45  line_id 1-4", PRIMARY, "#ffffff")
        tag(ax, tx(3.55), AXIS_Y + BAND_H + 3.0, 25.0, 8.0,
            "10:33  line_id 5-6", ORANGE, "#ffffff")
        tag(ax, 84.0, 34.0, 25.0, 8.0, "10:52  line_id 7-8", MUTED, "#ffffff")
        note(ax, tx(0.75), 38.0, "customer 13085", color=PRIMARY, size=13.5,
             ha="center")
        note(ax, tx(0.75), 33.0, "normal invoice 489434", color=MUTED,
             size=13, ha="center", weight="normal")
        note(ax, 50, 22.0,
             "C489449 at 10:33  ->  label side only, never an input",
             color=ORANGE, size=16, ha="center")
        note(ax, 50, 15.0,
             "line_id 7-8 have no customer  ->  held out, not a cancellation",
             color=MUTED, size=14, ha="center", weight="normal")

    else:  # grain
        title(ax, "Whatever happened, one registered customer is one row")
        band(ax, X0, AS_OF, "#ffffff", FAINT, y=68.0)
        band(ax, AS_OF, X1, "#ffffff", FAINT, y=68.0)
        tag(ax, tx(0.75), 69.5, 24.0, 8.0, "line_id 1-4", PRIMARY, PRIMARY_FILL)
        tag(ax, tx(3.55), 69.5, 24.0, 8.0, "line_id 5-6", ORANGE, ORANGE_FILL)
        ax.plot([AS_OF, AS_OF], [66.0, 81.0], color=FAINT, linewidth=1.8,
                linestyle=(0, (5, 3)), zorder=1)
        note(ax, X0 + 1.0, 63.0, "07:00", color=MUTED, size=12.5,
             weight="normal")
        note(ax, AS_OF, 63.0, "as_of 10:00", color=MUTED, size=12.5,
             ha="center", weight="normal")
        note(ax, X1 - 1.0, 63.0, "11:00", color=MUTED, size=12.5, ha="right",
             weight="normal")

        head_y, row_h, col_w = 44.0, 8.0, 20.0
        cols = [20.0, 40.0, 60.0]
        heads = ["customer_id", "features", "cancel_next_1h"]
        rows = [
            ("13085", ("4 lines", PRIMARY), ("0", None)),
            ("16321", ("0", None), ("1", ORANGE)),
            ("12682", ("0", None), ("0", None)),
        ]
        for cx, hd in zip(cols, heads):
            cell(ax, cx, head_y, col_w, row_h, hd, edge=MUTED, fs=12)
        for i, (cid, feat, lab) in enumerate(rows):
            y = head_y - (i + 1) * row_h
            cell(ax, cols[0], y, col_w, row_h, cid, fs=13.5)
            for cx, (val, hi) in zip(cols[1:], (feat, lab)):
                if hi is None:
                    cell(ax, cx, y, col_w, row_h, val, fs=13.5)
                else:
                    fillc = PRIMARY_FILL if hi == PRIMARY else ORANGE_FILL
                    cell(ax, cx, y, col_w, row_h, val, edge=hi, face=fillc,
                         fs=13.5)
        cell(ax, cols[0], head_y - 4 * row_h, col_w * 3, row_h,
             "3 rows  =  3 registered customers", edge=INK, fs=14.5,
             mono=False)
        note(ax, 50, 6.5,
             "12682 has no transaction at all and still gets a row",
             color=MUTED, size=13.5, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 3.0), 96.0, 89.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("windows", "events", "grain"):
    draw(s)
