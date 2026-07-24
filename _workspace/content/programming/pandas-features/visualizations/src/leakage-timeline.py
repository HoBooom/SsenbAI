#!/usr/bin/env python3
"""leakage-timeline — 기준 시점 오른쪽의 값이 왼쪽 피처로 역류할 때 (섹션 label-leakage).

난점: 누수는 "정답 열을 넣었다"가 아니라 "예측 순간에 없던 값을 넣었다"는 문제다. 열 이름을
      훑어서는 보이지 않고, 값이 확정되는 시각을 기준 시점과 대 봐야 드러난다.
표현: 기준 시점을 세로선으로 둔 시간선 + 피처 구간/라벨 구간 상자, 역류 화살표
      (programming-data-track §6 "파이프라인·시간 흐름").

상태: windows / leak.

측정 근거: 7.6 실측 — cutoff 2009-12-01 10:00, past 4행(07:45), future 4행(10:33·10:52),
      leaky_invoice_prefix는 라벨과 완전 동일(1.000), 음수 수량 상관 0.577.
실행: tools/viz/.venv/bin/python leakage-timeline.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "leakage-timeline"

AXY = 50.0
XL, XR = 8.0, 94.0
CUT = 52.0        # 기준 시점 x

EVENTS = [
    (20.0, "07:45", "489434 x4", True),
    (66.0, "10:33", "C489449 x2", False),
    (84.0, "10:52", "489464/489463", False),
]

HEAD = {
    "windows": "cutoff 10:00  splits the day into a feature window and a label window",
    "leak": "two columns that only exist after the cutoff",
}
FOOT = {
    "windows": "features from the left only   |   labels from the right only",
    "leak": "corr with label:  invoice prefix 1.000   negative quantity 0.577   ->  both are unusable",
}


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])
    leak = state == "leak"

    # 구간 띠
    ax.add_patch(Rectangle((XL, AXY + 2.0), CUT - XL, 14.0, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.6, zorder=1, joinstyle="miter"))
    ax.text((XL + CUT) / 2, AXY + 12.0, "feature window", ha="center", va="center",
            fontsize=15, color=PRIMARY, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.text((XL + CUT) / 2, AXY + 6.0, "InvoiceDate < cutoff", ha="center",
            va="center", fontsize=12.5, color=MUTED, fontfamily=MONO, zorder=4)

    ax.add_patch(Rectangle((CUT, AXY + 2.0), XR - CUT, 14.0, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.6, zorder=1, joinstyle="miter"))
    ax.text((CUT + XR) / 2, AXY + 12.0, "label window", ha="center", va="center",
            fontsize=15, color=ORANGE, fontfamily=MONO, fontweight="bold", zorder=4)
    ax.text((CUT + XR) / 2, AXY + 6.0, "InvoiceDate >= cutoff", ha="center",
            va="center", fontsize=12.5, color=MUTED, fontfamily=MONO, zorder=4)

    # 시간축
    ax.plot([XL, XR], [AXY, AXY], color=INK, linewidth=2.8, zorder=3)
    ax.plot([CUT, CUT], [AXY - 6.0, AXY + 20.0], color=INK, linewidth=3.0,
            linestyle=(0, (5, 3)), zorder=4)
    ax.text(CUT, AXY + 23.0, "cutoff  2009-12-01 10:00", ha="center", va="center",
            fontsize=14, color=INK, fontfamily=MONO, fontweight="bold", zorder=5)

    for x, hhmm, what, before in EVENTS:
        ax.add_patch(Rectangle((x - 1.3, AXY - 1.3), 2.6, 2.6,
                               facecolor=PRIMARY_FILL if before else ORANGE_FILL,
                               edgecolor=PRIMARY if before else ORANGE,
                               linewidth=2.8, zorder=5, joinstyle="miter"))
        ax.text(x, AXY - 5.5, hhmm, ha="center", va="center", fontsize=13,
                color=INK, fontfamily=MONO, fontweight="bold", zorder=5)
        ax.text(x, AXY - 9.5, what, ha="center", va="center", fontsize=11.5,
                color=MUTED, fontfamily=MONO, zorder=5)

    if leak:
        for i, (label, cx) in enumerate([("C prefix", 66.0), ("negative Quantity", 82.0)]):
            by = 26.0 - i * 9.0
            box(ax, cx - 12.0, by, 24.0, 6.6, label, face=ORANGE_FILL, edge=ORANGE,
                tcol=INK, fs=12.5, lw=2.6, family=MONO)
            arrow(ax, (cx - 12.0, by + 3.3), (24.0, by + 3.3), color=ORANGE, lw=2.8)
        box(ax, 8.0, 17.0, 16.0, 15.6, "feature\ntable", face=PRIMARY_FILL,
            edge=PRIMARY, tcol=PRIMARY, fs=13, lw=2.8, family=MONO)
        note(ax, 40.0, 34.0, "LEAK", color=ORANGE, size=17, ha="center", family=MONO)
    else:
        note(ax, 50.0, 26.0,
             "the same column is safe or leaky depending on the window it is computed over",
             color=MUTED, size=13.5, ha="center", family=MONO)

    note(ax, 50.0, 8.0, FOOT[state], color=INK, size=14, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("windows", "leak"):
    draw(s)
