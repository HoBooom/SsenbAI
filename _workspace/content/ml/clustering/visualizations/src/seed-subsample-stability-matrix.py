#!/usr/bin/env python3
"""seed-subsample-stability-matrix — 시드 민감도와 표본 민감도는 다른 축.

난점: 학습자는 "안정성"을 한 덩어리로 본다. 초기 시드를 바꿔 생기는 흔들림과,
      표본(행)을 덜어내도 분할이 유지되는지는 서로 다른 축인데 이를 구분하지 못한다.
표현: seed-matrix 상태는 시드 [1..4] 쌍별 ARI 4x4 격자로, 값이 높으면 PRIMARY_FILL·
      낮으면 ORANGE_FILL 로 음영하되 숫자를 반드시 적는다(색만 아님). subsample-match
      상태는 base 90행 적합 vs 72행 하위표본 predict 의 ARI=1.0 을 표로 보인다.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/seed-subsample-stability-matrix")

# 시드 쌍별 ARI (정확값)
ARI = [
    [1.000, 0.869, 1.000, 0.869],
    [0.869, 1.000, 0.869, 1.000],
    [1.000, 0.869, 1.000, 0.869],
    [0.869, 1.000, 0.869, 1.000],
]
SEEDS = ["seed1", "seed2", "seed3", "seed4"]


def render_seed_matrix(fig, ax):
    cv.title(ax, "Seed pairwise ARI matrix (different inits, same data)")
    n = 4
    cell = 13.0
    gx0, gy_top = 30.0, 74.0            # 격자 좌상단(첫 데이터 셀)
    # 열 라벨
    for j in range(n):
        ax.text(gx0 + cell * (j + 0.5), gy_top + 4.0, SEEDS[j], ha="center",
                va="center", fontsize=11, color=cv.INK, fontfamily=cv.MONO,
                fontweight="bold")
    # 행 라벨 + 셀
    for i in range(n):
        ax.text(gx0 - 4.0, gy_top - cell * (i + 0.5), SEEDS[i], ha="right",
                va="center", fontsize=11, color=cv.INK, fontfamily=cv.MONO,
                fontweight="bold")
        for j in range(n):
            v = ARI[i][j]
            face = cv.PRIMARY_FILL if v >= 0.999 else cv.ORANGE_FILL
            edge = cv.PRIMARY if v >= 0.999 else cv.ORANGE
            x = gx0 + cell * j
            y = gy_top - cell * (i + 1)
            cv.box(ax, x, y, cell, cell, "%.3f" % v, face=face, edge=edge,
                   tcol=cv.INK, fs=13, lw=2.4, family=cv.MONO)
    cv.note(ax, 50.0, 12.0, "min pairwise ARI = 0.869", color=cv.PRIMARY,
            size=15, ha="center")
    cv.note(ax, 50.0, 6.0,
            "seed sensitivity is ONE axis; low cells are the same-data reruns",
            color=cv.INK, size=12.5, ha="center")


def render_subsample(fig, ax):
    cv.title(ax, "Subsample stability: drop rows, partition holds (ARI=1.0)")
    header = ["step", "rows", "detail"]
    rows = [
        ["base fit", "90", "counts [29,28,33]"],
        ["subsample", "72", "mask: idx % 5 != 0"],
        ["predict(full ref)", "90", "ARI = 1.000 vs base"],
    ]
    col_w = [26.0, 12.0, 30.0]
    cell_style = {(2, 2): (cv.PRIMARY_FILL, cv.PRIMARY, cv.INK, "bold")}
    x0 = 50.0 - sum(col_w) / 2.0
    cv.table(ax, x0, 66.0, header, rows, col_w, row_h=9.0, fs=13.0,
             cell_style=cell_style)
    cv.note(ax, 50.0, 20.0,
            "sample sensitivity = a DIFFERENT axis from seed sensitivity",
            color=cv.INK, size=13.0, ha="center")
    cv.note(ax, 50.0, 12.0,
            "seed sensitivity (0.869) and sample sensitivity (1.0) are different axes",
            color=cv.ORANGE, size=13.0, ha="center")


def render(state):
    fig, ax = cv.canvas()
    if state == "seed-matrix":
        render_seed_matrix(fig, ax)
    else:
        render_subsample(fig, ax)
    cv.save(fig, OUT, state)


for st in ("seed-matrix", "subsample-match"):
    render(st)
