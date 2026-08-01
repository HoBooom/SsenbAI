#!/usr/bin/env python3
"""prevalence-shift-cost (V11-10) — prevalence 이동에 따른 비용 곡선 변화.

난점: 모델의 score 순위가 같아도 모집단 양성 비율(prevalence)이 바뀌면 FP·FN
      절대 count가 달라져 최적 threshold가 이동한다는 점을 놓친다.
표현: prevalence 5·15·30% 세 시나리오의 결정론적 비용 곡선을 같은 축에 그린다.
      활성 시나리오는 INK 선 + PRIMARY square marker, 나머지는 FAINT로 흐리게.
      각 곡선의 최소점(0.7 / 0.5 / 0.3)에 ORANGE marker를 얹는다.
출처: precision-recall과 prevalence의 정의. 고정 비용 곡선(예시).
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python prevalence-shift-cost.py
"""
from pathlib import Path

from tableframe import (FAINT, INK, MONO, MUTED, ORANGE, PRIMARY, PRIMARY_FILL,
                        SANS, L, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "prevalence-shift-cost"

T = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
CURVE = {
    "prev-5":  dict(prev="5%",  cost=[40, 34, 29, 26, 25, 27, 24, 28, 33],
                    best_i=6),  # t=0.7 cost=24
    "prev-15": dict(prev="15%", cost=[46, 38, 31, 28, 27, 30, 33, 38, 44],
                    best_i=4),  # t=0.5 cost=27
    "prev-30": dict(prev="30%", cost=[52, 41, 33, 35, 40, 46, 53, 60, 66],
                    best_i=2),  # t=0.3 cost=33
}
ORDER = ["prev-5", "prev-15", "prev-30"]

CX0, CX1 = 15.0, 63.0
CY0, CY1 = 24.0, 72.0
CMIN, CMAX = 20.0, 68.0


def tx(t):
    return CX0 + (t - 0.1) / (0.9 - 0.1) * (CX1 - CX0)


def cy(c):
    return CY0 + (c - CMIN) / (CMAX - CMIN) * (CY1 - CY0)


def render(state):
    fig, ax = canvas()
    active = CURVE[state]
    title(ax, L("유병률이 이동하면 최적 threshold도 이동합니다 (%s)",
                "Prevalence shift moves the optimal threshold (%s)") % active["prev"],
          y=93.0, size=16.5)
    note(ax, 50, 85.5,
         L("같은 score 순위를 모집단 유병률로 다시 가중합니다",
           "same score ranking, re-weighted by population prevalence"),
         color=MUTED, size=13, ha="center")

    # 축
    ax.plot([CX0, CX1], [CY0, CY0], color=INK, lw=2.2, zorder=2)
    ax.plot([CX0, CX0], [CY0, CY1], color=INK, lw=2.2, zorder=2)
    for t in T:
        ax.text(tx(t), CY0 - 3.6, f"{t:.1f}", ha="center", va="center", fontsize=11,
                color=MUTED, fontfamily=MONO, zorder=3)
    for c in (20, 30, 40, 50, 60):
        ax.plot([CX0 - 1.0, CX0], [cy(c), cy(c)], color=INK, lw=1.4, zorder=2)
        ax.text(CX0 - 2.4, cy(c), str(c), ha="right", va="center", fontsize=11,
                color=MUTED, fontfamily=MONO, zorder=3)
    ax.text((CX0 + CX1) / 2, CY0 - 7.6, "threshold t", ha="center", va="center",
            fontsize=13, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(CX0 - 6.5, (CY0 + CY1) / 2, L("비용", "cost"), ha="center", va="center",
            fontsize=13, color=INK, fontfamily=SANS, fontweight="bold",
            rotation=90)

    # 비활성 곡선 (FAINT)
    for name in ORDER:
        if name == state:
            continue
        d = CURVE[name]
        xs = [tx(t) for t in T]
        ys = [cy(c) for c in d["cost"]]
        ax.plot(xs, ys, color=FAINT, lw=2.0, zorder=2)
        ax.text(xs[-1] + 1.0, ys[-1], d["prev"], ha="left", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, zorder=3)

    # 활성 곡선 (INK 선 + PRIMARY square marker)
    xs = [tx(t) for t in T]
    ys = [cy(c) for c in active["cost"]]
    ax.plot(xs, ys, color=INK, lw=2.8, zorder=4)
    ax.scatter(xs, ys, marker="s", s=58, color=PRIMARY, edgecolor=INK, linewidth=1.0,
               zorder=5)

    # 최소점 강조 (ORANGE)
    bi = active["best_i"]
    bt, bc = T[bi], active["cost"][bi]
    ax.plot([tx(bt)], [cy(bc)], marker="s", markersize=15, color=ORANGE,
            markeredgecolor=INK, markeredgewidth=1.4, zorder=6)
    ax.text(tx(bt), cy(bc) + 8.0,
            L("최적 t=%.1f\n비용=%d", "best t=%.1f\ncost=%d") % (bt, bc), ha="center",
            va="center", fontsize=11.5, color=ORANGE, fontfamily=SANS,
            fontweight="bold", zorder=6)

    # 표 (prevalence, best t, min cost)
    header = [L("유병률", "prev"), L("최적 t", "best t"), L("비용", "cost")]
    rows = []
    hi = None
    for k, name in enumerate(ORDER):
        d = CURVE[name]
        rows.append([d["prev"], f"{T[d['best_i']]:.1f}", str(d["cost"][d["best_i"]])])
        if name == state:
            hi = k
    style = {(hi, c): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") for c in range(3)}
    table(ax, 70.0, 74.0, header, rows, col_w=[9, 11, 9], row_h=5.6, fs=12,
          cell_style=style, label=L("유병률 / 최적 t / 비용",
                                    "prevalence / best t / cost"))

    note(ax, 45, 8.0,
         L("유병률이 높을수록 이탈자가 많아지고 최적 threshold는 낮아집니다",
           "Higher prevalence -> more churners -> optimal threshold shifts lower."),
         color=INK, size=12.5, ha="center")
    save(fig, OUT, state)


for name in ORDER:
    render(name)
