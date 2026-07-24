#!/usr/bin/env python3
"""record-shapes-states — 주문표 한 장이 리스트 안의 딕셔너리로 들어오는 모양.

절: lists-and-dicts
상태: table(표로 볼 때) / python(리스트 안의 딕셔너리) / access(값 하나 찾아가기)
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, SANS, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "record-shapes-states"

HEAD = ("order_id", "user_id", "item", "quantity", "unit_price", "status")
ROWS = [
    ("O-1001", "U-01", "mug", "2", "12000", "paid"),
    ("O-1002", "U-02", "notebook", "1", "8000", "pending"),
    ("O-1003", "U-01", "pen", "3", "1500", "paid"),
    ("O-1004", "U-03", "pouch", "1", "18000", "cancelled"),
    ("O-1005", "U-04", "tumbler", "2", "15000", "paid"),
]
COLW = (10, 9, 10, 9, 11, 10)
X0, CW = 14.0, 1.02           # mono char width at fontsize 15
ROW_Y = [66.0 - i * 6.4 for i in range(6)]   # 0 = header


def cell_x(col):
    return X0 + sum(COLW[:col]) * CW


def row_text(vals):
    return "".join(v.ljust(COLW[i]) for i, v in enumerate(vals))


def draw_table(ax, hl_row=None, hl_col=None):
    ax.text(X0, 74.0, "the order table", ha="left", va="center", fontsize=14,
            color=MUTED, fontfamily=SANS, fontweight="bold", zorder=5)
    if hl_col is not None:
        band(ax, cell_x(hl_col) - 0.5, ROW_Y[5] - 2.6,
             COLW[hl_col] * CW, ROW_Y[0] - ROW_Y[5] + 5.6, ORANGE_FILL, ORANGE, 2.4)
    if hl_row is not None:
        band(ax, X0 - 0.8, ROW_Y[hl_row] - 2.6,
             sum(COLW) * CW + 1.2, 5.2, PRIMARY_FILL, PRIMARY, 2.4)
    ax.text(X0, ROW_Y[0], row_text(HEAD), ha="left", va="center", fontsize=15,
            color=INK, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.plot([X0 - 0.8, X0 + sum(COLW) * CW + 0.4], [ROW_Y[0] - 3.0] * 2,
            color=INK, linewidth=2.4, zorder=4)
    for i, r in enumerate(ROWS):
        col = PRIMARY if hl_row == i + 1 else INK
        ax.text(X0, ROW_Y[i + 1], row_text(r), ha="left", va="center", fontsize=15,
                color=col, fontfamily=MONO, fontweight="bold", zorder=4)


CODE = [
    "orders = [",
    '    {"order_id": "O-1001", ..., "item": "mug",      ...},',
    '    {"order_id": "O-1002", ..., "item": "notebook", ...},',
    '    {"order_id": "O-1003", ..., "item": "pen",      ...},',
    '    {"order_id": "O-1004", ..., "item": "pouch",    ...},',
    '    {"order_id": "O-1005", ..., "item": "tumbler",  ...},',
    "]",
]


def draw_code(ax, hl=None):
    ax.text(X0, 74.0, "the same table in python", ha="left", va="center", fontsize=14,
            color=MUTED, fontfamily=SANS, fontweight="bold", zorder=5)
    if hl is not None:
        band(ax, X0 - 0.8, 66.0 - hl * 6.4 - 2.6, 62.0, 5.2, PRIMARY_FILL, PRIMARY, 2.4)
    rows = [(t, PRIMARY if hl == i else INK, "bold") for i, t in enumerate(CODE)]
    lines(ax, rows, x=X0, y_top=66.0, dy=6.4, size=15)
    note(ax, X0 + 66.0, 66.0, "outer list", color=ORANGE, size=14)
    note(ax, X0 + 66.0, 60.0, "keeps row order", color=MUTED, size=12, weight="normal")
    note(ax, X0 + 66.0, 47.0, "inner dicts", color=ORANGE, size=14)
    note(ax, X0 + 66.0, 41.0, "keep column names", color=MUTED, size=12, weight="normal")


def frame(state):
    fig, ax = canvas()
    if state == "table":
        title(ax, "one table, five rows, six columns")
        draw_table(ax)
        note(ax, 50, 20, "a row is one order; a column is one field",
             color=INK, size=17, ha="center")
    elif state == "python":
        title(ax, "the outer list holds five inner dicts")
        draw_code(ax)
        note(ax, 50, 20, "list -> row order   |   dict -> column names",
             color=INK, size=17, ha="center")
    else:
        title(ax, 'orders[1]["item"]  =  pick the row, then pick the field')
        draw_table(ax, hl_row=2, hl_col=2)
        # 행 표시자: 표 왼쪽에서 짧은 화살표로
        ax.text(X0 - 6.0, ROW_Y[2], "[1]", ha="right", va="center", fontsize=18,
                color=PRIMARY, fontfamily=MONO, fontweight="bold", zorder=5)
        ax.add_patch(FancyArrowPatch((X0 - 5.2, ROW_Y[2]), (X0 - 1.6, ROW_Y[2]),
                                     arrowstyle="-|>", mutation_scale=16,
                                     linewidth=2.8, color=PRIMARY, zorder=5))
        # 열 표시자: 열 위에서 짧은 화살표로
        cx = cell_x(2) + COLW[2] * CW / 2
        ax.text(cx, 76.5, '["item"]', ha="center", va="center", fontsize=18,
                color=ORANGE, fontfamily=MONO, fontweight="bold", zorder=5)
        ax.add_patch(FancyArrowPatch((cx, 74.0), (cx, 70.0),
                                     arrowstyle="-|>", mutation_scale=16,
                                     linewidth=2.8, color=ORANGE, zorder=5))
        ax.text(X0, 27.0, 'orders[1]["item"]  ->  "notebook"', ha="left", va="center",
                fontsize=19, color=INK, fontfamily=MONO, fontweight="bold", zorder=5)
        note(ax, 50, 16, 'step 1: pick row index 1      step 2: pick field "item"',
             color=MUTED, size=15, ha="center")
    save(fig, OUT, state)


for s in ("table", "python", "access"):
    frame(s)
