#!/usr/bin/env python3
"""stability-to-action-gate — 안정성 게이트 사슬과 '행동 승인 금지' 규칙.

난점: 학습자는 군집이 안정적이면 곧바로 고객 행동(캠페인 등)을 확정해도 된다고
      착각한다. 안정성 게이트를 모두 통과해도, 실험 전에는 고객 행동을 승인할 수 없다.
표현: schema/data -> seed -> sample -> time-holdout -> human interp -> action exp 를
      좌->우 직렬 게이트로 그린다. 각 상태는 관련 게이트를 강조하고 입력 지표 /
      통과 조건 / 금지된 자동 결론을 ASCII로 보인다. 모든 프레임 공통 경고를 하단에.
출처: https://scikit-learn.org/stable/modules/clustering.html#clustering-performance-evaluation
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/stability-to-action-gate")

# 6개 게이트: 위치(x), 라벨
GATES = [
    ("schema/\ndata", 1.5),
    ("seed", 17.7),
    ("sample", 33.9),
    ("time-\nholdout", 50.1),
    ("human\ninterp", 66.3),
    ("action\nexp", 82.5),
]
GW, GH, GY = 15.0, 15.0, 60.0

# state -> (강조 게이트 인덱스 집합, ASCII 블록 줄들)
STATES = {
    "data-gate": ({0}, [
        "gate: schema / data",
        "input : schema + block valid; hash/transform/metric fixed",
        "pass  : all inputs frozen before any clustering",
        "forbid: do NOT read clusters as truth yet",
    ]),
    "seed-gate": ({1, 2}, [
        "gate: seed + sample",
        "input : min pairwise ARI (seeds); subsample ARI",
        "pass  : ARI >= threshold on both axes",
        "forbid: stable != correct (a rerun-match is not meaning)",
    ]),
    "time-gate": ({3}, [
        "gate: time-holdout",
        "input : ARI of partition across time windows",
        "pass  : partition holds on a later, unseen window",
        "forbid: temporal stability != causal effect",
    ]),
    "action-gate": ({4, 5}, [
        "gate: human interp + action exp",
        "input : human review sign-off; testable hypothesis",
        "pass  : interpretable AND a controlled experiment is run",
        "forbid: do NOT ship customer action without the experiment",
    ]),
}
ORDER = ["data-gate", "seed-gate", "time-gate", "action-gate"]


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "Stability gates -> action: passing gates is not approval")

    hot, block = STATES[state]
    for i, (label, x) in enumerate(GATES):
        sel = i in hot
        edge = cv.PRIMARY if sel else cv.FAINT
        face = cv.PRIMARY_FILL if sel else cv.CANVAS
        tcol = cv.INK if sel else cv.MUTED
        lw = 3.2 if sel else 2.0
        cv.box(ax, x, GY, GW, GH, label, face=face, edge=edge, tcol=tcol,
               fs=12.5, lw=lw, family=cv.MONO)
        if i < len(GATES) - 1:
            xr = x + GW
            xn = GATES[i + 1][1]
            cv.arrow(ax, (xr, GY + GH / 2), (xn, GY + GH / 2), color=cv.INK,
                     lw=2.2, ms=13)

    # ASCII 입력/통과/금지 블록
    rows = [(block[0], cv.PRIMARY, "bold")]
    for ln in block[1:]:
        col = cv.ORANGE if ln.startswith("forbid") else cv.INK
        rows.append((ln, col, "bold" if ln.startswith("forbid") else "normal"))
    cv.textlines(ax, rows, x=8.0, y_top=45.0, dy=7.0, size=13.5)

    cv.note(ax, 50.0, 5.0,
            "passing all stability gates still does NOT approve customer action before the experiment",
            color=cv.ORANGE, size=13.0, ha="center")
    cv.save(fig, OUT, state)


for st in ORDER:
    render(st)
