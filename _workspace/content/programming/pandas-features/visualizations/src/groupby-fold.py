#!/usr/bin/env python3
"""groupby-fold — 거래 6행이 고객 2행으로 접힌다 (섹션 groupby).

난점: groupby가 "통계 함수"가 아니라 "표의 한 행이 뜻하는 대상을 바꾸는 연산"이라는 것.
      split-apply-combine 세 단계를 눈으로 밟아야 6행 -> 2행의 이유가 설명된다.
표현: 같은 격자를 3단계로 다시 그린다(programming-data-track §6 "DataFrame 결과" 격자).

상태: split / apply / combine (세 단계 전환).

측정 근거: 7.4 실측 — 식별 가능 6행, 13085(n_lines 4, n_invoices 1, net_amount 346.2),
      16321(n_lines 2, n_invoices 1, net_amount -45.3).
실행: tools/viz/.venv/bin/python groupby-fold.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "groupby-fold"

# (Customer ID, Invoice, StockCode, line_amount)
ROWS = [
    ("13085", "489434", "85048", "83.4"),
    ("13085", "489434", "79323P", "81.0"),
    ("13085", "489434", "79323W", "81.0"),
    ("13085", "489434", "22041", "100.8"),
    ("16321", "C489449", "22087", "-35.4"),
    ("16321", "C489449", "85206A", "-9.9"),
]
GROUP_COLOR = {"13085": (PRIMARY, PRIMARY_FILL), "16321": (ORANGE, ORANGE_FILL)}

HEAD = {
    "split": "split:  gather rows that share the key",
    "apply": "apply:  compute one number per group",
    "combine": "combine:  stack one row per group",
}
FOOT = {
    "split": "6 line rows  ->  2 key groups   (Customer ID)",
    "apply": "size / nunique / sum  are three different counts",
    "combine": "one row now means one customer, not one product line",
}

HEADERS = ["Customer ID", "Invoice", "StockCode", "line_amount"]
CX = [12.0, 32.0, 52.0, 74.0]
CW = 18.0
TOP, RH = 66.0, 6.4


def cell(ax, x, y, w, h, text, edge, face, tcol, lw=2.0, fs=12.5, weight="normal"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=3, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily=MONO, fontweight=weight, zorder=5)


def header(ax, y, cols):
    for x, name in zip(CX, cols):
        cell(ax, x, y, CW, RH, name, INK, "#f2f4f7", MUTED, lw=2.2, weight="bold")


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])

    if state == "split":
        header(ax, TOP, HEADERS)
        for r, row in enumerate(ROWS):
            edge, face = GROUP_COLOR[row[0]]
            y = TOP - (r + 1) * RH - (0 if r < 4 else 3.0)
            for x, v in zip(CX, row):
                cell(ax, x, y, CW, RH, v, edge, face if x == CX[0] else CANVAS,
                     edge if x == CX[0] else INK, weight="bold" if x == CX[0] else "normal")

    elif state == "apply":
        for g, (key, rows) in enumerate([("13085", ROWS[:4]), ("16321", ROWS[4:])]):
            edge, face = GROUP_COLOR[key]
            gy = 56.0 - g * 26.0
            box(ax, 10.0, gy, 22.0, 9.0, key, face=face, edge=edge, tcol=edge,
                fs=17, lw=2.8, family=MONO)
            note(ax, 21.0, gy - 4.2, f"{len(rows)} line rows", color=MUTED,
                 size=12.5, ha="center", family=MONO)
            arrow(ax, (33.5, gy + 4.5), (39.0, gy + 4.5), color=edge, lw=2.6)
            aggs = ([("size", "4"), ("nunique(Invoice)", "1"), ("sum(line_amount)", "346.2")]
                    if key == "13085" else
                    [("size", "2"), ("nunique(Invoice)", "1"), ("sum(line_amount)", "-45.3")])
            for i, (fn, val) in enumerate(aggs):
                ay = gy + 6.0 - i * 4.4
                ax.text(40.0, ay, fn, ha="left", va="center", fontsize=13,
                        color=INK, fontfamily=MONO, zorder=5)
                ax.text(71.0, ay, "->", ha="center", va="center", fontsize=13,
                        color=MUTED, fontfamily=MONO, zorder=5)
                ax.text(76.0, ay, val, ha="left", va="center", fontsize=13,
                        color=edge, fontfamily=MONO, fontweight="bold", zorder=5)

    else:  # combine
        cols = ["Customer ID", "n_lines", "n_invoices", "net_amount"]
        header(ax, 52.0, cols)
        out = [("13085", "4", "1", "346.2"), ("16321", "2", "1", "-45.3")]
        for r, row in enumerate(out):
            edge, face = GROUP_COLOR[row[0]]
            y = 52.0 - (r + 1) * RH
            for x, v in zip(CX, row):
                cell(ax, x, y, CW, RH, v, edge, face if x == CX[0] else CANVAS,
                     edge if x == CX[0] else INK, weight="bold" if x == CX[0] else "normal")
        note(ax, 50.0, 30.0, "rows:  8  ->  6  ->  2", color=INK, size=17,
             ha="center", family=MONO)
        note(ax, 50.0, 24.0, "8 raw   ->  6 identified   ->  2 customers",
             color=MUTED, size=13.5, ha="center", family=MONO)

    note(ax, 50.0, 10.0, FOOT[state], color=INK, size=14.5, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("split", "apply", "combine"):
    draw(s)
