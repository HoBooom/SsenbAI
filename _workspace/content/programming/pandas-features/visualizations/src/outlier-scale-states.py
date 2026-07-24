#!/usr/bin/env python3
"""outlier-scale-states — 하나의 값이 축을 지배할 때 3상태 (섹션 outliers).

난점: 숫자 목록만 보면 990000이 "조금 큰 값"으로 보인다. 나머지 값들이 축의 어느 정도
      구간에 몰려 있는지, 자동 규칙(IQR)이 어디를 자르는지가 눈에 들어오지 않는다.
표현: 값 하나짜리 축(1D strip)에 주문 금액 8건을 찍고, 축 범위를 상태로 바꾼다.

상태: raw(선형 축 0~1,000,000) / fence(0~50,000 확대 + IQR 경계) / fixed(오타 수정 후).
수치 출처: 본문 code 블록 s2a·s2b·s2c의 static_output
          (fence -8312.5 ~ 42187.5, mean 137062.5 -> 14550.0, median 13500.0 -> 11500.0).
실행: tools/viz/.venv/bin/python outlier-scale-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "outlier-scale-states"

VALUES = [8000, 9500, 11000, 12000, 15000, 21000, 30000, 990000]
FIXED = [8000, 9500, 9900, 11000, 12000, 15000, 21000, 30000]

AX_X0, AX_X1, AX_Y = 12.0, 88.0, 44.0
S = 2.6  # 점(정사각) 한 변


def to_x(v, vmax):
    return AX_X0 + (AX_X1 - AX_X0) * (v / vmax)


def axis(ax, vmax, ticks, tick_labels):
    ax.plot([AX_X0, AX_X1], [AX_Y, AX_Y], color=INK, linewidth=2.6, zorder=3,
            solid_capstyle="butt")
    for t, lab in zip(ticks, tick_labels):
        x = to_x(t, vmax)
        ax.plot([x, x], [AX_Y - 1.6, AX_Y], color=INK, linewidth=2.0, zorder=3)
        note(ax, x, AX_Y - 5.4, lab, color=MUTED, size=13, ha="center", weight="normal",
             family="DejaVu Sans Mono")


def point(ax, v, vmax, face=CANVAS, edge=INK, lw=2.4):
    x = to_x(v, vmax)
    ax.add_patch(Rectangle((x - S / 2, AX_Y + 1.2), S, S, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=4, joinstyle="miter"))


def draw(state):
    fig, ax = canvas()

    if state == "raw":
        title(ax, "One value owns the whole axis")
        vmax = 1_000_000
        axis(ax, vmax, [0, 250_000, 500_000, 750_000, 1_000_000],
             ["0", "250k", "500k", "750k", "1M"])
        for v in VALUES[:-1]:
            point(ax, v, vmax)
        point(ax, 990_000, vmax, face=ORANGE_FILL, edge=ORANGE, lw=2.8)
        note(ax, to_x(990_000, vmax), AX_Y + 9, "990000", color=ORANGE, size=15,
             ha="center", family="DejaVu Sans Mono")
        note(ax, to_x(15_000, vmax) + 4, AX_Y + 9, "seven orders, all inside here",
             color=INK, size=14)
        note(ax, 50, 22, "mean 137062.5   vs   median 13500.0", color=INK, size=16,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 15, "the mean has left the neighbourhood the data lives in",
             color=MUTED, size=14, ha="center", weight="normal")

    elif state == "fence":
        title(ax, "The IQR rule draws a fence at 42187.5")
        vmax = 50_000
        ax.add_patch(Rectangle((AX_X0, AX_Y - 0.4), to_x(42_187.5, vmax) - AX_X0, 6.0,
                               facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2.4,
                               zorder=1, joinstyle="miter"))
        axis(ax, vmax, [0, 12_500, 25_000, 37_500, 50_000],
             ["0", "12.5k", "25k", "37.5k", "50k"])
        for v in VALUES[:-1]:
            point(ax, v, vmax, face=PRIMARY_FILL, edge=PRIMARY)
        note(ax, to_x(42_187.5, vmax), AX_Y + 12, "upper fence", color=PRIMARY, size=14,
             ha="center")
        ax.plot([to_x(42_187.5, vmax)] * 2, [AX_Y - 2.0, AX_Y + 10.5], color=PRIMARY,
                linewidth=2.6, zorder=5)
        arrow(ax, (89, AX_Y + 2.5), (95, AX_Y + 2.5), color=ORANGE, lw=3.0)
        note(ax, 92, AX_Y + 9, "990000", color=ORANGE, size=14, ha="center",
             family="DejaVu Sans Mono")
        note(ax, 92, AX_Y - 11.0, "off chart", color=ORANGE, size=13, ha="center")
        note(ax, 50, 22, "flagged: [990000]", color=ORANGE, size=16, ha="center",
             family="DejaVu Sans Mono")
        note(ax, 50, 15, "a rule can point at a value; only you can say what it is",
             color=MUTED, size=14, ha="center", weight="normal")

    else:  # fixed
        title(ax, "After the typo is corrected: 990000 -> 9900")
        vmax = 50_000
        axis(ax, vmax, [0, 12_500, 25_000, 37_500, 50_000],
             ["0", "12.5k", "25k", "37.5k", "50k"])
        for v in FIXED:
            face, edge = (ORANGE_FILL, ORANGE) if v == 9900 else (CANVAS, INK)
            point(ax, v, vmax, face=face, edge=edge)
        note(ax, to_x(9900, vmax), AX_Y + 9, "9900", color=ORANGE, size=15,
             ha="center", family="DejaVu Sans Mono")
        note(ax, 50, 22, "mean 137062.5 -> 14550.0", color=INK, size=16, ha="center",
             family="DejaVu Sans Mono")
        note(ax, 50, 15, "median barely moved: 13500.0 -> 11500.0", color=MUTED,
             size=14, ha="center", weight="normal", family="DejaVu Sans Mono")

    save(fig, OUT, state)


for s in ("raw", "fence", "fixed"):
    draw(s)
