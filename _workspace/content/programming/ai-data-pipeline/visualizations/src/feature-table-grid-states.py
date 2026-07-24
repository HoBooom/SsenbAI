#!/usr/bin/env python3
"""feature-table-grid-states — 피처 테이블의 세 가지 확인 지점 3상태 (섹션 feature-table-criteria).

난점: "한 행이 무엇인가 / 언제 만들어졌나 / 라벨과 어떻게 이어지나"를 말로만 나열하면
      학습자가 실제 표의 어느 칸을 보라는 것인지 알지 못한다.
표현: 숫자·문자 격자(programming-data-track §6 — DataFrame 결과 유형) + 열 단위 강조.

상태: grain(키 두 열 = 한 행의 정체) / timing(as-of 이전 정보로 만든 피처)
      / leak(as-of 이후를 포함해 만든 열 = 피처가 아님).

실행: tools/viz/.venv/bin/python feature-table-grid-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "feature-table-grid-states"

HEADERS = ["user_id", "as_of", "orders_30d", "amount_30d",
           "lifetime_orders", "churn_30d"]
ROWS = [
    ["42", "2026-03-01", "3", "2400", "51", "0"],
    ["17", "2026-03-01", "0", "0", "8", "1"],
    ["23", "2026-03-01", "5", "990", "12", "0"],
    ["64", "2026-03-01", "1", "300", "27", "1"],
]

X0, COLW = 5.0, 15.0
HEAD_Y, ROW_H = 62.0, 8.0
N_ROWS = len(ROWS)
TOP = HEAD_Y + ROW_H
BOTTOM = HEAD_Y - N_ROWS * ROW_H


def col_x(i):
    return X0 + i * COLW


def highlight(ax, cols, edge, face):
    x = col_x(cols[0])
    w = COLW * len(cols)
    ax.add_patch(Rectangle((x, BOTTOM), w, TOP - BOTTOM, facecolor=face,
                           edgecolor=edge, linewidth=3.0, zorder=1,
                           joinstyle="miter"))


def grid(ax, marked, mark_color):
    for i, head in enumerate(HEADERS):
        col = mark_color if i in marked else MUTED
        ax.text(col_x(i) + COLW / 2, HEAD_Y + ROW_H / 2, head, ha="center",
                va="center", fontsize=13, color=col,
                fontfamily="DejaVu Sans Mono", fontweight="bold", zorder=3)
    ax.plot([X0, X0 + COLW * len(HEADERS)], [HEAD_Y, HEAD_Y], color=INK,
            linewidth=2.4, zorder=3)
    for r, row in enumerate(ROWS):
        y = HEAD_Y - (r + 0.5) * ROW_H
        for i, cell in enumerate(row):
            col = mark_color if i in marked else INK
            weight = "bold" if i in marked else "normal"
            ax.text(col_x(i) + COLW / 2, y, cell, ha="center", va="center",
                    fontsize=13.5, color=col, fontfamily="DejaVu Sans Mono",
                    fontweight=weight, zorder=3)
        if r < N_ROWS - 1:
            ax.plot([X0, X0 + COLW * len(HEADERS)],
                    [HEAD_Y - (r + 1) * ROW_H, HEAD_Y - (r + 1) * ROW_H],
                    color=FAINT, linewidth=1.6, zorder=2)


def draw(state):
    fig, ax = canvas()

    if state == "grain":
        title(ax, "What is one row ?")
        highlight(ax, [0, 1], PRIMARY, PRIMARY_FILL)
        grid(ax, {0, 1}, PRIMARY)
        note(ax, 50, 22.0, "one row = one user at one as-of date", color=PRIMARY,
             size=17, ha="center")
        note(ax, 50, 15.5, "this pair must be unique in the whole table",
             color=MUTED, size=14, ha="center", weight="normal")
    elif state == "timing":
        title(ax, "When was each feature computed ?")
        highlight(ax, [2, 3], PRIMARY, PRIMARY_FILL)
        grid(ax, {2, 3}, PRIMARY)
        note(ax, 50, 22.0, "built only from events before as_of", color=PRIMARY,
             size=17, ha="center")
        note(ax, 50, 15.5, "the same value would exist in production that morning",
             color=MUTED, size=14, ha="center", weight="normal")
    else:
        title(ax, "One column does not belong here")
        highlight(ax, [4], ORANGE, ORANGE_FILL)
        grid(ax, {4}, ORANGE)
        note(ax, 50, 22.0, "lifetime_orders counts orders after as_of too",
             color=ORANGE, size=17, ha="center")
        note(ax, 50, 15.5,
             "high score, useless model  -  it reads the future",
             color=INK, size=14, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 8.0), 96.0, 76.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("grain", "timing", "leak"):
    draw(s)
