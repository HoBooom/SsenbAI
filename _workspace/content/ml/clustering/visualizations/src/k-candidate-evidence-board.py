#!/usr/bin/env python3
"""k-candidate-evidence-board — k 후보를 여러 증거로 함께 심사하는 보드.

난점: 학습자는 실루엣 하나가 높으면 그 k를 곧장 채택하려 한다. 한 지표만 보고
      최소 지지(min-support)나 안정성을 무시하면, 근거가 얇은 분할을 승인하게 된다.
표현: k=2,3,4 를 행으로 두고 inertia·silhouette·min-support·stability·decision 를
      정성 토큰(down/ok/low, stable/unstable, PASS/REVIEW/REJECT)으로만 채운다.
      상태별로 선택 k 행을 강조하고 판정 사유 메모를 ASCII로 남긴다. 가짜 수치 없음.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.silhouette_score.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/k-candidate-evidence-board")

HEADER = ["k", "inertia", "silhouette", "min-support", "stability", "decision"]
ROWS = [
    ["k=2", "high", "ok", "ok", "stable", "REVIEW"],
    ["k=3", "down", "ok", "ok", "stable", "PASS"],
    ["k=4", "down", "ok", "low", "unstable", "REJECT"],
]
COL_W = [11.0, 14.0, 15.0, 16.0, 15.0, 15.0]

# state -> (row index, memo lines)
STATES = {
    "k2": (0, ["memo: k=2 -> inertia high but simple; silhouette ok,",
               "      support ok, stable  ->  REVIEW (keep as baseline)"]),
    "k3": (1, ["memo: k=3 -> inertia down, silhouette ok, min-support ok,",
               "      stable  ->  PASS (evidence agrees)"]),
    "k4": (2, ["memo: k=4 -> silhouette ok BUT min-support low + unstable",
               "      ->  REJECT (one good metric is not enough)"]),
}
DECISION_FILL = {"PASS": cv.PRIMARY_FILL, "REVIEW": "#f2f4f7", "REJECT": cv.ORANGE_FILL}
DECISION_EDGE = {"PASS": cv.PRIMARY, "REVIEW": cv.MUTED, "REJECT": cv.ORANGE}


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "k-candidate evidence board: no single metric approves k")

    sel_row, memo = STATES[state]
    cell_style = {}
    # 판정 열은 항상 색+텍스트(색만 쓰지 않음)
    for i, row in enumerate(ROWS):
        dec = row[5]
        cell_style[(i, 5)] = (DECISION_FILL[dec], DECISION_EDGE[dec], cv.INK, "bold")
    # 선택 k 행 강조
    for j in range(len(HEADER)):
        if (sel_row, j) in cell_style:
            face, _e, _t, _w = cell_style[(sel_row, j)]
        else:
            face = cv.PRIMARY_FILL
        cell_style[(sel_row, j)] = (face, cv.PRIMARY, cv.INK, "bold")

    x0 = 50.0 - sum(COL_W) / 2.0
    cv.table(ax, x0, 78.0, HEADER, ROWS, COL_W, row_h=8.0, fs=13.0,
             cell_style=cell_style)

    cv.textlines(ax, [(memo[0], cv.INK, "bold"), (memo[1], cv.INK, "normal")],
                 x=x0, y_top=24.0, dy=6.0, size=13.0)
    cv.note(ax, 50.0, 7.0,
            "one good metric with low support/stability cannot be approved",
            color=cv.ORANGE, size=13.5, ha="center")
    cv.save(fig, OUT, state)


for st in ("k2", "k3", "k4"):
    render(st)
