#!/usr/bin/env python3
"""profile-lens-states — 같은 8행을 다섯 렌즈로 읽는 프로파일 3상태 (섹션 profiling-source-data).

난점: "프로파일링"이 통계 요약 한 번으로 오해되기 쉽고, 각 숫자가 어떤 정제 결정으로
이어지는지 보이지 않는다.
표현: 숫자 격자 + 열/셀 강조 + 결정 칩(programming-data-track §6 — DataFrame 결과).

상태: table(손대지 않은 원천) / lenses(다섯 렌즈의 관측값) / decisions(관측값 -> 정제 결정).

실행: tools/viz/.venv/bin/python profile-lens-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "profile-lens-states"

HEADS = ["line_id", "Invoice", "Quantity", "InvoiceDate", "Price", "Customer ID"]
WIDTHS = [11.0, 14.0, 12.0, 13.0, 10.0, 15.0]
ROWS = [
    ("1", "489434", "12", "07:45", "6.95", "13085"),
    ("2", "489434", "12", "07:45", "6.75", "13085"),
    ("3", "489434", "12", "07:45", "6.75", "13085"),
    ("4", "489434", "48", "07:45", "2.10", "13085"),
    ("5", "C489449", "-12", "10:33", "2.95", "16321"),
    ("6", "C489449", "-6", "10:33", "1.65", "16321"),
    ("7", "489464", "-96", "10:52", "0.00", "NA"),
    ("8", "489463", "-240", "10:52", "0.00", "NA"),
]
X_LEFT = 12.5
ROW_H = 5.6
HEAD_Y = 82.0

CHIPS = [
    ("period", "07:45 - 10:52", "keep window"),
    ("line_id", "8 unique", "keep key"),
    ("Customer ID", "2 missing", "split missing"),
    ("Invoice C", "2 rows", "keep C rule"),
    ("Quantity/Price", "4 neg / 2 zero", "review zero rows"),
]


def col_x(i):
    return X_LEFT + sum(WIDTHS[:i])


def cell(ax, x, y, w, h, text, edge, face, tcol, fs=12.5, lw=2.0, weight="bold"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily=MONO, fontweight=weight, zorder=3)


def grid(ax, dim=False, highlight=False):
    base_edge = FAINT if dim else INK
    base_txt = FAINT if dim else INK
    head_txt = FAINT if dim else MUTED
    for i, hd in enumerate(HEADS):
        edge, face, tcol = base_edge, "#ffffff", head_txt
        if highlight and i in (0, 3):
            edge, face, tcol = PRIMARY, PRIMARY_FILL, PRIMARY
        cell(ax, col_x(i), HEAD_Y, WIDTHS[i], ROW_H, hd, edge, face, tcol,
             fs=11.5)
    for r, row in enumerate(ROWS):
        y = HEAD_Y - (r + 1) * ROW_H
        for i, val in enumerate(row):
            edge, face, tcol = base_edge, "#ffffff", base_txt
            if highlight:
                if i in (0, 3):
                    edge, face, tcol = PRIMARY, PRIMARY_FILL, PRIMARY
                if i == 1 and r in (4, 5):
                    edge, face, tcol = ORANGE, ORANGE_FILL, ORANGE
                if i == 5 and r in (6, 7):
                    edge, face, tcol = ORANGE, ORANGE_FILL, ORANGE
                if i == 4 and r in (6, 7):
                    edge, face, tcol = ORANGE, ORANGE_FILL, ORANGE
            cell(ax, col_x(i), y, WIDTHS[i], ROW_H, val, edge, face, tcol)


def chips(ax, mode):
    y0, w, h = 12.0, 16.5, 8.0
    gap = 18.0
    x_start = 50 - (5 * gap - (gap - w)) / 2
    for k, (name, value, decision) in enumerate(CHIPS):
        x = x_start + k * gap
        ax.text(x + w / 2, y0 + h + 4.0, name, ha="center", va="center",
                fontsize=11.5, color=MUTED, fontfamily=MONO,
                fontweight="bold", zorder=4)
        if mode == "value":
            cell(ax, x, y0, w, h, value, INK, "#ffffff", INK, fs=11)
        else:
            cell(ax, x, y0, w, h, decision, PRIMARY, PRIMARY_FILL, PRIMARY,
                 fs=11)
        ax.add_patch(FancyArrowPatch((x + w / 2, y0 + h + 1.5),
                                     (x + w / 2, y0 + h + 0.2),
                                     arrowstyle="-|>", mutation_scale=13,
                                     linewidth=2.0, color=MUTED, zorder=4,
                                     shrinkA=0, shrinkB=0))


def draw(state):
    fig, ax = canvas()

    if state == "table":
        title(ax, "The source, read but not touched")
        grid(ax)
        note(ax, 50, 20.0, "8 rows  x  6 columns  -  nothing dropped, nothing filled",
             color=INK, size=15, ha="center")
        note(ax, 50, 13.0,
             "a profile step changes no value; it only asks questions",
             color=MUTED, size=13.5, ha="center", weight="normal")
    elif state == "lenses":
        title(ax, "Five different questions over the same eight rows")
        grid(ax, highlight=True)
        chips(ax, "value")
    else:
        title(ax, "What the profile leaves behind is a cleaning decision")
        grid(ax, dim=True)
        chips(ax, "decision")

    ax.add_patch(Rectangle((2.0, 3.0), 96.0, 89.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("table", "lenses", "decisions"):
    draw(s)
