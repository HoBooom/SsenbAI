#!/usr/bin/env python3
"""raw-vs-standardized-partition — 스케일 표준화가 K-means 분할을 바꾼다.

난점: 학습자는 유클리드 거리 기반 K-means가 값 범위가 큰 특징(body_mass_g)에
      지배당한다는 점을 놓친다. 표준화 전에는 대질량 행들끼리 잘게 쪼개져
      support가 [2,2,8]처럼 불균형해지고, 표준화 후엔 [4,4,4]로 바뀐다.
표현: 같은 12개 Palmer 행을 (bill length, body mass) 2D로 투영해 raw_labels로
      칠한 raw 상태와 std_labels로 칠한 standardized 상태를 비교. 종 이름은 붙이지
      않고 support와 ARI만 ASCII로 표기.
출처: https://allisonhorst.github.io/palmerpenguins/
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/raw-vs-standardized-partition")

# [bill_len_mm, bill_depth_mm, flipper_mm, body_mass_g]
ROWS = [
    [39.1, 18.7, 181, 3750], [39.5, 17.4, 186, 3800], [40.3, 18.0, 195, 3250],
    [36.7, 19.3, 193, 3450], [46.1, 13.2, 211, 4500], [50.0, 16.3, 230, 5700],
    [48.7, 14.1, 210, 4450], [50.0, 15.2, 218, 5700], [46.5, 17.9, 192, 3500],
    [50.0, 19.5, 196, 3900], [51.3, 19.2, 193, 3650], [45.4, 18.7, 188, 3525],
]
RAW_LABELS = [2, 2, 2, 2, 0, 1, 0, 1, 2, 2, 2, 2]
STD_LABELS = [0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2]
# 라벨->색 (값 순 램프 아님, 클러스터 구분용)
FILLS = {0: cv.PRIMARY_FILL, 1: cv.ORANGE_FILL, 2: "#e5e7eb"}
EDGES = {0: cv.PRIMARY, 1: cv.ORANGE, 2: cv.MUTED}


def base_axes():
    fig, ax = cv.scatter_fig(equal=False)
    ax.set_xlim(35, 53)
    ax.set_ylim(3000, 6000)
    ax.set_xticks([36, 40, 44, 48, 52])
    ax.set_yticks([3000, 3750, 4500, 5250, 6000])
    ax.set_xlabel("bill length (mm)", fontsize=12.5, color=cv.INK, fontweight="bold")
    ax.set_ylabel("body mass (g)", fontsize=12.5, color=cv.INK, fontweight="bold")
    return fig, ax


def render(state):
    fig, ax = base_axes()
    labels = RAW_LABELS if state == "raw" else STD_LABELS
    for (row, lab) in zip(ROWS, labels):
        x, y = row[0], row[3]
        ax.scatter([x], [y], s=200, facecolor=FILLS[lab], edgecolor=EDGES[lab],
                   linewidths=2.4, zorder=4)

    if state == "raw":
        cv.fig_title(fig, "Raw features: body mass dominates the distance")
        cv.fig_note(fig, 0.5, 0.885,
                    "raw KMeans(k=3): support [2,2,8]  "
                    "(high-mass rows split into tiny clusters 0 and 1)",
                    color=cv.INK, size=12.5, ha="center")
    else:
        cv.fig_title(fig, "Standardized: balanced partition")
        cv.fig_note(fig, 0.5, 0.885,
                    "z-scored KMeans(k=3): support [4,4,4]  "
                    "ARI vs raw = 0.3678",
                    color=cv.INK, size=12.5, ha="center")
    cv.save(fig, OUT, state)


for st in ("raw", "standardized"):
    render(st)
