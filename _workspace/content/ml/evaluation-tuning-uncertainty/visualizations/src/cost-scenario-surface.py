#!/usr/bin/env python3
"""cost-scenario-surface (V11-4) — FP/FN 비용 시나리오와 최적 threshold.

난점: 같은 모델·같은 score라도 FP/FN 비용비가 바뀌면 최적 threshold가 이동한다.
표현: 고정 validation fixture의 threshold별 (fp, fn)에서 cost = cFP*fp + cFN*fn을
      막대로 그리고, argmin threshold를 PRIMARY로 강조. 표에 fp/fn/cost 제공.
출처: scikit-learn decision threshold user guide. 낮은 threshold 우선 동률 규칙.
결정론: 아래 FP_FN·비용은 하드코딩, cost는 파이썬 산식으로 계산(RNG 없음).
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python cost-scenario-surface.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, SANS, L, Rectangle, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "cost-scenario-surface"

# 고정 fixture 유래 threshold별 (fp, fn)
THRESHOLDS = [0.3, 0.5, 0.7]
FP_FN = {0.3: (4, 1), 0.5: (3, 2), 0.7: (1, 3)}

STATES = {
    "fp-cheap": dict(cfp=1, cfn=8, title=L("FP 저비용: cFP=1, cFN=8 -> 최적 threshold 0.3", "fp-cheap: cFP=1, cFN=8 -> best threshold 0.3")),
    "symmetric": dict(cfp=5, cfn=5, title=L("대칭 비용: cFP=5, cFN=5 -> 최적 threshold 0.7", "symmetric: cFP=5, cFN=5 -> best threshold 0.7")),
    "fn-costly": dict(cfp=2, cfn=10, title=L("FN 고비용: cFP=2, cFN=10 -> 최적 threshold 0.3", "fn-costly: cFP=2, cFN=10 -> best threshold 0.3")),
}


def costs_for(cfp, cfn):
    out = {}
    for t in THRESHOLDS:
        fp, fn = FP_FN[t]
        out[t] = cfp * fp + cfn * fn
    return out


def argmin_threshold(costs):
    # 낮은 threshold 우선 동률 규칙
    best_t, best_c = None, None
    for t in THRESHOLDS:
        if best_c is None or costs[t] < best_c:
            best_t, best_c = t, costs[t]
    return best_t


def render(state, cfg):
    fig, ax = canvas()
    cfp, cfn = cfg["cfp"], cfg["cfn"]
    costs = costs_for(cfp, cfn)
    best_t = argmin_threshold(costs)
    cmax = max(costs.values())

    title(ax, cfg["title"], y=93.0, size=17)
    note(ax, 50, 85.5,
         L("고정 fixture: y_true와 prob 10행 · 비용 = cFP*fp + cFN*fn",
           "fixed fixture: y_true and prob (10 rows); cost = cFP*fp + cFN*fn"),
         color=MUTED, size=12.5, ha="center")

    # 막대 차트 (사각 막대) — 왼쪽 영역
    base_y = 22.0
    top_y = 74.0
    bx0 = 10.0
    slot = 15.0
    bw = 9.0
    # y축 · x축
    ax.plot([bx0 - 2, bx0 - 2], [base_y, top_y], color=INK, lw=2.0, zorder=2)
    ax.plot([bx0 - 2, bx0 + 3 * slot], [base_y, base_y], color=INK, lw=2.0, zorder=2)
    note(ax, bx0 - 4.5, (base_y + top_y) / 2, L("비용", "cost"), color=MUTED, size=12,
         ha="center")
    for i, t in enumerate(THRESHOLDS):
        cx = bx0 + i * slot + 1.5
        h = (top_y - base_y - 6) * costs[t] / cmax
        is_best = t == best_t
        face = PRIMARY_FILL if is_best else CANVAS
        edge = PRIMARY if is_best else MUTED
        ax.add_patch(Rectangle((cx, base_y), bw, h, facecolor=face, edgecolor=edge,
                               linewidth=2.6 if is_best else 2.0, zorder=3,
                               joinstyle="miter"))
        ax.text(cx + bw / 2, base_y + h + 3, str(costs[t]), ha="center", va="center",
                fontsize=14, color=PRIMARY if is_best else INK,
                fontfamily=MONO, fontweight="bold", zorder=4)
        ax.text(cx + bw / 2, base_y - 3.2, "t=%.1f" % t, ha="center", va="center",
                fontsize=12.5, color=INK, fontfamily=MONO, zorder=4)
        if is_best:
            ax.text(cx + bw / 2, base_y - 6.8, L("최적", "best"), ha="center", va="center",
                    fontsize=12, color=PRIMARY, fontfamily=SANS,
                    fontweight="bold", zorder=4)

    # 표 — 오른쪽 영역
    header = ["thresh", "fp", "fn", L("비용", "cost")]
    rows = [["%.1f" % t, str(FP_FN[t][0]), str(FP_FN[t][1]), str(costs[t])]
            for t in THRESHOLDS]
    style = {}
    br = THRESHOLDS.index(best_t)
    for c in range(4):
        style[(br, c)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 60.0, 70.0, header, rows, col_w=[13, 8, 8, 10], row_h=6.4, fs=13.5,
          cell_style=style, label=L("비용이 가장 작은 행을 강조", "argmin cost row highlighted"))
    note(ax, 60, 33.0, L("비용비  cFP : cFN = %d : %d", "cost ratio  cFP : cFN = %d : %d") % (cfp, cfn),
         color=INK, size=13.5, ha="left")

    note(ax, 50, 5.0, L("비용비가 최적 threshold를 옮깁니다", "the cost ratio moves the best threshold"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)
