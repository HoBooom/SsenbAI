#!/usr/bin/env python3
"""cost-curve-capacity (V11-9) — threshold 비용 곡선과 capacity 영역.

난점: 전역 최소 비용 threshold가 연락팀 capacity를 넘으면 실행 불가인데,
      비용 곡선만 보면 그 최소점을 그대로 운영 선택으로 착각한다.
표현: 실습2에서 측정된 비용 곡선(t=0.1..0.9, cost, fp)을 INK 선 + PRIMARY
      square marker로 그린다. global-min은 전역 최소(t=0.2, cost=15)를 강조,
      capacity-limited는 fp>2인 t<0.6 구간을 FAINT로 음영 처리하고 실행 가능한
      최소(t=0.6, cost=22)를 ORANGE로 강조한다.
출처: scikit-learn threshold tuning. 실습2 static_output(고정 정수).

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python cost-curve-capacity.py
"""
from pathlib import Path

from tableframe import (FAINT, INK, L, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, Rectangle, SANS, canvas, note,
                        save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "cost-curve-capacity"

# 실습2에서 측정된 값 (고정)
T = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
COST = [18, 15, 23, 20, 28, 22, 30, 27, 32]
FP = [6, 5, 5, 4, 4, 2, 2, 1, 0]
CAP = 2  # capacity: fp <= 2 feasible

# 차트 영역
CX0, CX1 = 16.0, 60.0        # t 0.1..0.9 -> x
CY0, CY1 = 24.0, 74.0        # cost 0..36 -> y
CMAX = 36.0


def tx(t):
    return CX0 + (t - 0.1) / (0.9 - 0.1) * (CX1 - CX0)


def cy(c):
    return CY0 + c / CMAX * (CY1 - CY0)


def render(state):
    fig, ax = canvas()
    cap_mode = state == "capacity-limited"
    if cap_mode:
        title(ax, L("처리 용량 한계가 있는 비용 곡선 (fp <= 2)",
                    "Cost curve with capacity limit (fp <= 2)"), y=93.0, size=18)
    else:
        title(ax, L("비용 곡선: 전역 최소", "Cost curve: global minimum"),
              y=93.0, size=18)

    # capacity 음영: fp>2 (t < 0.6) 구간 infeasible
    if cap_mode:
        x_edge = tx(0.55)  # 0.5 와 0.6 사이 경계
        ax.add_patch(Rectangle((CX0, CY0), x_edge - CX0, CY1 - CY0,
                               facecolor=FAINT, edgecolor="none", alpha=0.55,
                               zorder=1))
        ax.text((CX0 + x_edge) / 2, CY1 - 3.0,
                L("실행 불가 (fp > 2)", "infeasible (fp > 2)"),
                ha="center", va="center", fontsize=11.5, color=MUTED,
                fontfamily=SANS, fontweight="bold", zorder=4)

    # 축
    ax.plot([CX0, CX1], [CY0, CY0], color=INK, lw=2.2, zorder=2)
    ax.plot([CX0, CX0], [CY0, CY1], color=INK, lw=2.2, zorder=2)
    for t in T:
        ax.text(tx(t), CY0 - 3.6, f"{t:.1f}", ha="center", va="center", fontsize=11,
                color=MUTED, fontfamily=MONO, zorder=3)
    for c in (0, 10, 20, 30):
        ax.plot([CX0 - 1.0, CX0], [cy(c), cy(c)], color=INK, lw=1.4, zorder=2)
        ax.text(CX0 - 2.4, cy(c), str(c), ha="right", va="center", fontsize=11,
                color=MUTED, fontfamily=MONO, zorder=3)
    ax.text((CX0 + CX1) / 2, CY0 - 7.6, "threshold t", ha="center", va="center",
            fontsize=13, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(CX0 - 6.5, (CY0 + CY1) / 2, L("비용", "cost"), ha="center",
            va="center",
            fontsize=13, color=INK, fontfamily=SANS, fontweight="bold",
            rotation=90)

    # 곡선 (INK 선 + PRIMARY square marker)
    xs = [tx(t) for t in T]
    ys = [cy(c) for c in COST]
    ax.plot(xs, ys, color=INK, lw=2.6, zorder=3)
    ax.scatter(xs, ys, marker="s", s=60, color=PRIMARY, edgecolor=INK,
               linewidth=1.0, zorder=4)

    # 강조점
    if cap_mode:
        i = 5  # t=0.6 cost=22
        ax.plot([tx(T[i])], [cy(COST[i])], marker="s", markersize=15, color=ORANGE,
                markeredgecolor=INK, markeredgewidth=1.4, zorder=6)
        ax.text(tx(T[i]) + 1.5, cy(COST[i]) - 6.5,
                L("실행 가능 최소\nt=0.6 cost=22 fp=2",
                  "feasible min\nt=0.6 cost=22 fp=2"),
                ha="left", va="center", fontsize=11.5, color=ORANGE,
                fontfamily=SANS, fontweight="bold", zorder=6)
    else:
        i = 1  # t=0.2 cost=15
        ax.plot([tx(T[i])], [cy(COST[i])], marker="s", markersize=15, color=PRIMARY,
                markeredgecolor=INK, markeredgewidth=1.4, zorder=6)
        ax.text(tx(T[i]) + 1.5, cy(COST[i]) - 5.5,
                L("전역 최소\nt=0.2 cost=15 fp=5",
                  "global min\nt=0.2 cost=15 fp=5"),
                ha="left", va="center", fontsize=11.5, color=PRIMARY,
                fontfamily=SANS, fontweight="bold", zorder=6)

    # 표 (t, cost, fp, feasible?)
    header = ["t", L("비용", "cost"), "fp", L("가능", "feas")]
    rows = []
    yes_s, no_s = L("예", "yes"), L("아니오", "no")
    for t, c, f in zip(T, COST, FP):
        rows.append([f"{t:.1f}", str(c), str(f), yes_s if f <= CAP else no_s])
    style = {}
    hi_row, face, edge, tc = (5, ORANGE_FILL, ORANGE, ORANGE) if cap_mode \
        else (1, PRIMARY_FILL, PRIMARY, PRIMARY)
    for cidx in range(4):
        style[(hi_row, cidx)] = (face, edge, tc, "bold")
    table(ax, 65.0, 82.0, header, rows, col_w=[8, 8, 7, 9], row_h=4.7, fs=11,
          cell_style=style,
          label=L("t / 비용 / fp / 실행 가능", "t / cost / fp / feasible"))

    if cap_mode:
        msg = L("전역 최소(t=0.2)는 실행 불가 — 운영 선택은 t=0.6으로 옮겨집니다.",
                "Global min (t=0.2) is infeasible; operating choice moves to t=0.6.")
    else:
        msg = L("전역 최소 비용은 t=0.2(cost=15)이지만 fp=5입니다.",
                "Global minimum cost is at t=0.2 (cost=15), but fp=5.")
    note(ax, 42, 8.0, msg, color=INK, size=12.5, ha="center")
    save(fig, OUT, state)


for name in ("global-min", "capacity-limited"):
    render(name)
