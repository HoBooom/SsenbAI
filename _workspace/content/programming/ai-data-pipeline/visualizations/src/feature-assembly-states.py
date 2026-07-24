#!/usr/bin/env python3
"""feature-assembly-states — 세 입력이 3행 학습 테이블이 되는 조립 3상태 (섹션 feature-table-criteria).

난점: "고객 한 명이 한 행"과 "왼쪽 조인 뒤 0으로 채운다"가 말로만 있으면, 거래가 없는 고객이
왜 남고 그 0이 무엇을 뜻하는지 보이지 않는다.
표현: 숫자 격자 + 접힘/조인 상태 전환(programming-data-track §6 — DataFrame·JOIN).

상태: inputs(세 입력 표) / folded(고객별 집계로 접힘) / joined(LEFT JOIN + 정의된 0).

실행: tools/viz/.venv/bin/python feature-assembly-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "feature-assembly-states"


def cell(ax, x, y, w, h, text, edge, face, tcol, fs=12, weight="bold"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.2, zorder=3, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily=MONO, fontweight=weight, zorder=4)


def table(ax, x, y_top, widths, heads, rows, edge, face, tcol, h=6.4, fs=12,
          head_col=None):
    hc = head_col or MUTED
    for i, hd in enumerate(heads):
        cell(ax, x + sum(widths[:i]), y_top, widths[i], h, hd, edge, "#ffffff",
             hc, fs=fs - 1)
    for r, row in enumerate(rows):
        yy = y_top - (r + 1) * h
        for i, val in enumerate(row):
            cell(ax, x + sum(widths[:i]), yy, widths[i], h, val, edge, face,
                 tcol, fs=fs)


def caption(ax, x, y, text, color):
    ax.text(x, y, text, ha="left", va="center", fontsize=13, color=color,
            fontfamily=MONO, fontweight="bold", zorder=5)


def arrow(ax, p0, p1, color, lw=2.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=17,
                                 linewidth=lw, color=color, zorder=4,
                                 shrinkA=0, shrinkB=0))


CUST_ROWS = [("13085",), ("16321",), ("12682",)]
HIST_ROWS = [("1", "13085", "83.4"), ("2", "13085", "81.0"),
             ("3", "13085", "81.0"), ("4", "13085", "100.8")]
LAB_ROWS = [("5", "16321", "True"), ("6", "16321", "True")]


def draw(state):
    fig, ax = canvas()

    if state == "inputs":
        title(ax, "Three inputs: the population, the history, the label events")
        caption(ax, 6.0, 76.0, "customers  (3)", INK)
        table(ax, 6.0, 68.0, [22.0], ["customer_id"], CUST_ROWS, INK,
              "#ffffff", INK, h=7.0, fs=13)
        caption(ax, 40.0, 86.5, "history  (4 lines, before 10:00)", PRIMARY)
        table(ax, 40.0, 79.0, [12.0, 15.0, 15.0],
              ["line_id", "customer_id", "line_amount"], HIST_ROWS, PRIMARY,
              PRIMARY_FILL, PRIMARY, head_col=PRIMARY)
        caption(ax, 40.0, 33.0, "label_events  (2 lines, after 10:00)", ORANGE)
        table(ax, 40.0, 25.5, [12.0, 15.0, 15.0],
              ["line_id", "customer_id", "is_cancel"], LAB_ROWS, ORANGE,
              ORANGE_FILL, ORANGE, head_col=ORANGE)
        note(ax, 6.0, 40.0, "12682 is in customers only.", color=MUTED,
             size=13, weight="normal")
        note(ax, 6.0, 34.5, "No line in either branch -", color=MUTED,
             size=13, weight="normal")
        note(ax, 6.0, 29.0, "that is a value, not a gap.", color=MUTED,
             size=13, weight="normal")

    elif state == "folded":
        title(ax, "Each branch folds into one row per customer")
        caption(ax, 6.0, 76.0, "customers  (3)", INK)
        table(ax, 6.0, 68.0, [22.0], ["customer_id"], CUST_ROWS, INK,
              "#ffffff", INK, h=7.0, fs=13)
        cell(ax, 34.0, 68.0, 20.0, 13.0, "history", PRIMARY, PRIMARY_FILL,
             PRIMARY, fs=14)
        ax.text(44.0, 65.0, "4 lines", ha="center", va="center", fontsize=12.5,
                color=PRIMARY, fontfamily=MONO, fontweight="bold", zorder=4)
        caption(ax, 34.0, 86.0, "groupby(customer_id).agg(sum)", PRIMARY)
        arrow(ax, (55.0, 74.5), (63.0, 74.5), PRIMARY)
        table(ax, 64.0, 80.0, [16.0, 15.0], ["customer_id", "spend_3h"],
              [("13085", "346.2")], PRIMARY, PRIMARY_FILL, PRIMARY, h=7.5,
              fs=12.5, head_col=PRIMARY)

        cell(ax, 34.0, 20.0, 20.0, 13.0, "label_events", ORANGE, ORANGE_FILL,
             ORANGE, fs=13)
        ax.text(44.0, 17.0, "2 lines", ha="center", va="center", fontsize=12.5,
                color=ORANGE, fontfamily=MONO, fontweight="bold", zorder=4)
        caption(ax, 34.0, 38.0, "groupby(customer_id).agg(max)", ORANGE)
        arrow(ax, (55.0, 26.5), (63.0, 26.5), ORANGE)
        table(ax, 64.0, 32.0, [16.0, 18.0], ["customer_id", "cancel_next_1h"],
              [("16321", "1")], ORANGE, ORANGE_FILL, ORANGE, h=7.5, fs=12.5,
              head_col=ORANGE)

        note(ax, 50, 11.5, "two cancellation lines become one label, not a count of 2",
             color=INK, size=14.5, ha="center")
        note(ax, 50, 6.0, "six source lines  ->  two customer rows",
             color=MUTED, size=13, ha="center", weight="normal")

    else:  # joined
        title(ax, "LEFT JOIN from customers keeps all three rows")
        caption(ax, 4.0, 76.0, "customers", MUTED)
        table(ax, 4.0, 68.0, [18.0], ["customer_id"], CUST_ROWS, MUTED,
              "#ffffff", MUTED, h=7.0, fs=12.5)
        arrow(ax, (24.0, 54.0), (32.0, 54.0), INK)

        x0, h = 34.0, 8.5
        widths = [16.0, 17.0, 14.0, 18.0]
        heads = ["customer_id", "purchase_lines", "spend_3h", "cancel_next_1h"]
        rows = [
            ("13085", ("4", PRIMARY), ("346.2", PRIMARY), ("0", "zero")),
            ("16321", ("0", "zero"), ("0.0", "zero"), ("1", ORANGE)),
            ("12682", ("0", "zero"), ("0.0", "zero"), ("0", "zero")),
        ]
        y_top = 70.0
        for i, hd in enumerate(heads):
            cell(ax, x0 + sum(widths[:i]), y_top, widths[i], h, hd, INK,
                 "#ffffff", MUTED, fs=11.5)
        for r, row in enumerate(rows):
            yy = y_top - (r + 1) * h
            cell(ax, x0, yy, widths[0], h, row[0], INK, "#ffffff", INK, fs=13)
            for i, (val, kind) in enumerate(row[1:], start=1):
                if kind == "zero":
                    cell(ax, x0 + sum(widths[:i]), yy, widths[i], h, val, INK,
                         "#ffffff", MUTED, fs=13)
                else:
                    fillc = PRIMARY_FILL if kind == PRIMARY else ORANGE_FILL
                    cell(ax, x0 + sum(widths[:i]), yy, widths[i], h, val, kind,
                         fillc, kind, fs=13)
        note(ax, 50, 28.0,
             "grey zeros are defined values: no event in that window",
             color=INK, size=14.5, ha="center")
        note(ax, 50, 21.5,
             "an INNER JOIN would have dropped 12682 and never reported it",
             color=MUTED, size=13, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 3.0), 96.0, 89.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("inputs", "folded", "joined"):
    draw(s)
