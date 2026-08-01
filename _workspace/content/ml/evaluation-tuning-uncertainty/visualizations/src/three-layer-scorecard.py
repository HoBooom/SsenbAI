#!/usr/bin/env python3
"""three-layer-scorecard (V11-38) — 후보별 3층 scorecard.

난점: ranking·probability·decision·resource 성능을 하나의 점수로 뭉개면 어떤 축에서
      약한지 숨는다. 열을 분리해 guardrail 통과/실패를 각각 봐야 한다.
표현: 후보 행 x [avg_prec, Brier, worst_slice, cost, p95_ms, size_mb] 열 scorecard.
      guardrail 열은 pass/fail 음영, Brier·cost는 열 내 best를 강조. cost 열은 업무
      비용 시나리오(baseline-cost/high-fn-cost)에 따라 재계산되어 best가 바뀐다.
출처: scikit-learn metrics·calibration guides. mean_ap·worst_slice·p95·size는 실습
      ml-11-07-release-gates 값, Brier·비용은 교육용 illustrative 고정값.
결정론: 비용은 아래 fp/fn 고정값에서 파이썬 산식으로 계산. RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python three-layer-scorecard.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, L, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "three-layer-scorecard"

CANDS = ["logistic", "forest", "boosting"]
AVG_PREC = {"logistic": 0.78, "forest": 0.81, "boosting": 0.82}
BRIER = {"logistic": 0.14, "forest": 0.11, "boosting": 0.12}
WORST = {"logistic": 0.69, "forest": 0.72, "boosting": 0.66}
P95 = {"logistic": 4.0, "forest": 9.0, "boosting": 8.0}
SIZE = {"logistic": 1.2, "forest": 10.0, "boosting": 9.0}

# decision 열 재계산용 fp/fn(교육용 고정값)
FP = {"logistic": 18, "forest": 28, "boosting": 22}
FN = {"logistic": 44, "forest": 30, "boosting": 34}

STATES = {
    "baseline-cost": dict(
        w_fn=1,
        title=L("기본 비용: 결정 비용이 대칭입니다 (cFN = cFP)",
                "baseline-cost: decision cost is symmetric (cFN = cFP)")),
    "high-fn-cost": dict(
        w_fn=4,
        title=L("FN 고비용: cFN >> cFP 로 비용 열만 다시 계산합니다",
                "high-fn-cost: recompute ONLY cost with cFN >> cFP")),
}

# guardrail: (열이름, 방향 'ge'/'le', 임계)
GUARD = {"avg_prec": ("ge", 0.80), "worst_slice": ("ge", 0.70),
         "p95_ms": ("le", 10.0), "size_mb": ("le", 12.0)}

HEADER = [L("후보", "candidate"), "avg_prec", "Brier", "worst_slice",
          L("비용", "cost"), "p95_ms", "size_mb"]


def cost_for(cfg):
    return {c: 1 * FP[c] + cfg["w_fn"] * FN[c] for c in CANDS}


def render(state, cfg):
    fig, ax = canvas()
    cost = cost_for(cfg)
    best_cost = min(cost.values())
    best_brier = min(BRIER.values())

    title(ax, cfg["title"], y=93.0, size=16.5)
    # 열 그룹 라벨(ranking | probability | decision | resource)
    note(ax, 50, 85.5,
         L("순위 | 확률 | 결정 | 자원 -- 열을 따로 둡니다",
           "ranking | probability | decision | resource -- kept in separate columns"),
         color=MUTED, size=12.5, ha="center")

    rows = []
    style = {}
    for i, c in enumerate(CANDS):
        rows.append([
            c,
            "%.2f" % AVG_PREC[c],
            "%.2f" % BRIER[c],
            "%.2f" % WORST[c],
            str(cost[c]),
            "%.1f" % P95[c],
            "%.1f" % SIZE[c],
        ])
        # guardrail 음영
        vals = {"avg_prec": AVG_PREC[c], "worst_slice": WORST[c],
                "p95_ms": P95[c], "size_mb": SIZE[c]}
        col_idx = {"avg_prec": 1, "worst_slice": 3, "p95_ms": 5, "size_mb": 6}
        for key, (direction, thr) in GUARD.items():
            v = vals[key]
            ok = v >= thr if direction == "ge" else v <= thr
            j = col_idx[key]
            if ok:
                style[(i, j)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
            else:
                style[(i, j)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        # Brier best(낮을수록 좋음) — 외곽선 강조
        if BRIER[c] == best_brier:
            style[(i, 2)] = (CANVAS, PRIMARY, PRIMARY, "bold")
        # cost best(낮을수록 좋음) — 열 내 best 강조(상태에 따라 바뀜)
        if cost[c] == best_cost:
            style[(i, 4)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")

    table(ax, 6.0, 74.0, HEADER, rows, col_w=[17, 13, 10, 15, 10, 12, 12],
          row_h=8.0, fs=12.5, cell_style=style,
          label=L("가드레일 열: 통과 = 파랑, 실패 = 주황 · 최고 = 파란 외곽선",
                  "pass = blue, fail = orange (guardrail cols); best = blue outline"))

    note(ax, 50, 34.0,
         L("가드레일: avg_prec>=0.80, worst_slice>=0.70, p95<=10, size<=12",
           "guardrails: avg_prec>=0.80, worst_slice>=0.70, p95<=10, size<=12"),
         color=MUTED, size=12, ha="center")
    note(ax, 50, 27.0,
         L("비용 = 1*FP + %d*FN  ->  최저 비용 후보 = %s",
           "cost = 1*FP + %d*FN  ->  best-cost candidate = %s")
         % (cfg["w_fn"], [c for c in CANDS if cost[c] == best_cost][0]),
         color=PRIMARY, size=12.5, ha="center")
    note(ax, 50, 13.0,
         L("모든 열에서 앞서는 후보는 없습니다 -> 절충을 명시적으로 승인해야 합니다",
           "no candidate dominates every column -> explicit tradeoff approval"),
         color=ORANGE, size=12.5, ha="center")
    note(ax, 50, 6.0,
         L("순위 / 확률 / 결정 / 자원을 따로 봅니다 — 뭉개지 않습니다",
           "separate ranking / probability / decision / resource; do not blend"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)
