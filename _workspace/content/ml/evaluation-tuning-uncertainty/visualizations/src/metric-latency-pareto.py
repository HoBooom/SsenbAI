#!/usr/bin/env python3
"""metric-latency-pareto (V11-39) — metric-latency-memory Pareto 보드.

난점: 평균 metric 최고점(boosting/forest)이 운영 자원 예산 안의 최적점과 다를 수 있다.
표현: x=p95 latency(ms), y=avg_precision, 점 크기=memory, 색=예산 상태의 산점도.
      budget-loose는 모두 예산 안(Pareto front=forest·boosting), budget-tight는 forest·
      boosting가 예산 밖(FAINT)으로 빠지고 logistic만 feasible.
출처: estimator resource 특성·운영 측정 원칙. 값은 실습 release-gate 후보 고정값.
결정론: 아래 후보 값·예산은 하드코딩. RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python metric-latency-pareto.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, SANS, L, Rectangle, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "metric-latency-pareto"

# 후보: p95(ms), avg_precision, memory(mb)
CANDS = ["logistic", "forest", "boosting"]
P95 = {"logistic": 4.0, "forest": 9.0, "boosting": 8.0}
AP = {"logistic": 0.78, "forest": 0.81, "boosting": 0.82}
MEM = {"logistic": 1.2, "forest": 10.0, "boosting": 9.0}

STATES = {
    "budget-loose": dict(lat=12.0, size=12.0,
                         title=L("느슨한 예산: p95<=12 & size<=12 -> 모두 예산 안",
                                 "budget-loose: p95<=12 & size<=12 -> all in budget")),
    "budget-tight": dict(lat=6.0, size=6.0,
                         title=L("빠듯한 예산: p95<=6 & size<=6 -> logistic만 실행 가능",
                                 "budget-tight: p95<=6 & size<=6 -> only logistic feasible")),
}

# 축: x p95 0..12 -> 화면 18..80 ; y ap 0.75..0.85 -> 화면 36..80
XX0, XX1 = 18.0, 80.0
PX0, PX1 = 0.0, 12.0
YY0, YY1 = 36.0, 80.0
AY0, AY1 = 0.75, 0.85


def px(v):
    return XX0 + (v - PX0) / (PX1 - PX0) * (XX1 - XX0)


def py(v):
    return YY0 + (v - AY0) / (AY1 - AY0) * (YY1 - YY0)


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=16.5)
    note(ax, 50, 87.5,
         L("x = p95 지연(ms) · y = avg_precision · 표식 크기 ~ 메모리(mb)",
           "x = p95 latency (ms), y = avg_precision, marker size ~ memory (mb)"),
         color=MUTED, size=12, ha="center")

    feasible = {c: (P95[c] <= cfg["lat"] and MEM[c] <= cfg["size"]) for c in CANDS}

    # 예산 영역 음영(x<=lat)
    bxr = px(cfg["lat"])
    ax.add_patch(Rectangle((XX0, YY0), bxr - XX0, YY1 - YY0, facecolor=PRIMARY_FILL,
                           edgecolor="none", alpha=0.35, zorder=1))
    ax.plot([bxr, bxr], [YY0, YY1], color=PRIMARY, lw=2.0, linestyle="--", zorder=2)
    ax.text(bxr, YY1 + 2.0, L("지연 예산 %d ms", "latency budget %d ms") % int(cfg["lat"]),
            ha="center",
            va="center", fontsize=11.5, color=PRIMARY, fontfamily=SANS,
            fontweight="bold")

    # 축
    ax.plot([XX0, XX0], [YY0, YY1], color=INK, lw=2.0, zorder=3)
    ax.plot([XX0, XX1], [YY0, YY0], color=INK, lw=2.0, zorder=3)
    for v in [0, 2, 4, 6, 8, 10, 12]:
        x = px(v)
        ax.plot([x, x], [YY0, YY0 - 1.0], color=INK, lw=1.4, zorder=3)
        ax.text(x, YY0 - 3.2, str(v), ha="center", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, zorder=3)
    for v in [0.75, 0.78, 0.81, 0.84]:
        y = py(v)
        ax.plot([XX0 - 1.0, XX0], [y, y], color=INK, lw=1.4, zorder=3)
        ax.text(XX0 - 2.0, y, "%.2f" % v, ha="right", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, zorder=3)
    ax.text((XX0 + XX1) / 2, YY0 - 6.5, L("p95 지연(ms)", "p95 latency (ms)"), ha="center",
            va="center", fontsize=11.5, color=MUTED, fontfamily=SANS)
    ax.text(XX0 - 7.5, (YY0 + YY1) / 2, "avg_precision", ha="center", va="center",
            rotation=90, fontsize=11.5, color=MUTED, fontfamily=SANS)

    # Pareto front(예산 안 후보 중 metric 상위) 연결선 — loose에서 forest·boosting
    if state == "budget-loose":
        fx = [px(P95["boosting"]), px(P95["forest"])]
        fy = [py(AP["boosting"]), py(AP["forest"])]
        ax.plot(fx, fy, color=PRIMARY, lw=2.4, linestyle="-", zorder=4)
        ax.text(px(8.0), py(0.82) + 3.5, L("Pareto 앞면", "Pareto front"), ha="center",
                va="center",
                fontsize=11.5, color=PRIMARY, fontfamily=SANS,
                fontweight="bold")

    # 후보 marker(정사각, 크기 ~ memory)
    for c in CANDS:
        x, y = px(P95[c]), py(AP[c])
        side = 2.0 + MEM[c] * 0.7
        infb = feasible[c]
        face = PRIMARY_FILL if infb else CANVAS
        edge = PRIMARY if infb else FAINT
        tcol = PRIMARY if infb else FAINT
        ax.add_patch(Rectangle((x - side / 2, y - side / 2), side, side,
                               facecolor=face, edgecolor=edge,
                               linewidth=2.8 if infb else 1.6, zorder=6,
                               joinstyle="miter"))
        ax.text(x, y - side / 2 - 2.2, c, ha="center", va="center", fontsize=11,
                color=tcol if infb else MUTED, fontfamily=MONO,
                fontweight="bold", zorder=6)

    # 표
    header = [L("후보", "candidate"), "ap", "p95", "mem", L("상태", "status")]
    rows = []
    style = {}
    for i, c in enumerate(CANDS):
        st = L("예산 안", "in-budget") if feasible[c] else L("예산 밖", "out")
        rows.append([c, "%.2f" % AP[c], "%.1f" % P95[c], "%.1f" % MEM[c], st])
        if feasible[c]:
            style[(i, 4)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
        else:
            style[(i, 4)] = (CANVAS, FAINT, MUTED, "bold")
    table(ax, 6.0, 20.0, header, rows, col_w=[17, 8, 8, 8, 12], row_h=4.6,
          fs=11, cell_style=style, label=L("후보별 자원 상태", "candidate resource status"))

    note(ax, 72, 14.0,
         L("평균 지표의 최고점이", "the average-metric peak"), color=INK, size=12.5,
         ha="center")
    note(ax, 72, 9.5,
         L("예산 밖에 있을 수 있습니다", "may sit outside the budget"), color=INK, size=12.5,
         ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)
