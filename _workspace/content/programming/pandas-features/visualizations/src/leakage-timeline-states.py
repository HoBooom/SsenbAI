#!/usr/bin/env python3
"""leakage-timeline-states — 미래 정보가 피처로 새어 드는 순간 3상태 (섹션 label-leakage).

난점: 누수는 코드가 아니라 "시간"의 문제라, 표만 보면 어느 열이 문제인지 보이지 않는다.
      기준 시점(cutoff) 이전/이후라는 시간축 위에 열을 올려놓아야 잘못이 드러난다.
표현: 가로 시간축 + 기준선, 그 위에 피처 구간과 라벨 구간을 상자로 배치한 다이어그램.

상태: leak(라벨 구간의 정보가 피처로) / cutoff(기준 시점 이전만 피처로) /
      serving(운영 시점에는 그 정보가 아직 없다).
수치 출처: 본문 code 블록 s6a·s6b·s6c의 static_output(refund_amount 상관 0.996 등).
실행: tools/viz/.venv/bin/python leakage-timeline-states.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, box, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "leakage-timeline-states"

X0, X1, AX_Y = 8.0, 94.0, 30.0
CUT = 54.0


def timeline(ax):
    ax.plot([X0, X1], [AX_Y, AX_Y], color=INK, linewidth=2.6, zorder=3,
            solid_capstyle="butt")
    ax.plot([CUT, CUT], [AX_Y - 4.0, AX_Y + 46.0], color=INK, linewidth=2.6,
            linestyle=(0, (5, 3)), zorder=3)
    note(ax, CUT, AX_Y - 8.0, "cutoff  2026-04-01", color=INK, size=15, ha="center",
         family="DejaVu Sans Mono")
    note(ax, X0 + 2, AX_Y - 8.0, "past", color=MUTED, size=14, weight="normal")
    note(ax, X1 - 2, AX_Y - 8.0, "future", color=MUTED, size=14, ha="right",
         weight="normal")
    arrow(ax, (X1 - 4, AX_Y), (X1, AX_Y), color=INK, lw=2.6)


def draw(state):
    fig, ax = canvas()
    timeline(ax)

    if state == "leak":
        title(ax, "Leakage: a feature built after the label was decided")
        box(ax, 10, 40, 42, 10, "orders before cutoff", face=PRIMARY_FILL, edge=PRIMARY,
            tcol=INK, fs=15)
        box(ax, 56, 40, 36, 10, "churn label window", face=CANVAS, edge=INK, tcol=INK,
            fs=15)
        box(ax, 56, 56, 36, 10, "refund_amount", face=ORANGE_FILL, edge=ORANGE,
            tcol=ORANGE, fs=16, family="DejaVu Sans Mono")
        arrow(ax, (56, 61), (30, 50), color=ORANGE, lw=3.0)
        note(ax, 30, 68, "pulled into the feature table", color=ORANGE, size=15,
             ha="center")
        note(ax, 50, 16, "corr with churned = 0.996", color=ORANGE, size=17,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 9, "the column is not predicting the answer, it is repeating it",
             color=INK, size=15, ha="center")

    elif state == "cutoff":
        title(ax, "A cutoff makes the rule explicit")
        box(ax, 10, 40, 42, 10, "features: orders before cutoff", face=PRIMARY_FILL,
            edge=PRIMARY, tcol=INK, fs=15)
        box(ax, 56, 40, 36, 10, "label: churn after cutoff", face=CANVAS, edge=INK,
            tcol=INK, fs=15)
        arrow(ax, (31, 51), (31, 60), color=PRIMARY, lw=3.0)
        note(ax, 31, 64, "every feature column comes from here", color=PRIMARY, size=15,
             ha="center")
        note(ax, 74, 64, "nothing on this side", color=MUTED, size=15, ha="center")
        note(ax, 74, 59, "may enter the features", color=MUTED, size=15, ha="center")
        note(ax, 50, 16, 'events[events["date"] < cutoff]', color=PRIMARY, size=17,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 9, "one filter line carries the whole design decision",
             color=INK, size=15, ha="center")

    else:  # serving
        title(ax, "At serving time the future simply does not exist yet")
        box(ax, 10, 40, 42, 10, "features available today", face=PRIMARY_FILL,
            edge=PRIMARY, tcol=INK, fs=15)
        box(ax, 56, 40, 36, 10, "not observed yet", face=CANVAS, edge=FAINT, tcol=MUTED,
            fs=15)
        box(ax, 56, 56, 36, 10, "refund_amount = ?", face=CANVAS, edge=ORANGE,
            tcol=ORANGE, fs=16, family="DejaVu Sans Mono")
        note(ax, 74, 70, "X   no value to fill in", color=ORANGE, size=15, ha="center")
        note(ax, 50, 16, "offline accuracy high  ->  live accuracy collapses",
             color=ORANGE, size=17, ha="center")
        note(ax, 50, 9, "ask of every column: would I have had this at prediction time?",
             color=INK, size=15, ha="center")

    save(fig, OUT, state)


for s in ("leak", "cutoff", "serving"):
    draw(s)
