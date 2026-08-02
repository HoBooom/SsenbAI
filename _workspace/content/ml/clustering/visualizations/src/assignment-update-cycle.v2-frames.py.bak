#!/usr/bin/env python3
"""assignment-update-cycle — K-means 배정/갱신 한 사이클 산점도.

난점: 학습자는 "배정(assign) → 중심 갱신(update)"이 번갈아 도는 EM식 루프를
      한 그림에서 상태 변화로 보지 못한다. 정적 결과만 보면 중심이 왜/어디로
      움직였는지, 언제 멈추는지(수렴)를 감각하기 어렵다.
표현: 6개 점을 최근접 중심 색으로 칠하고(iter0), 중심을 그룹 평균으로 옮기며
      옛 중심→새 중심 화살표로 이동을 보이고(iter1), 같은 배정이 유지되어
      inertia가 고정되는 수렴을 보인다(iter2). 중심은 INK 'X' 마커.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/assignment-update-cycle")

# 결정론 하드코딩 데이터
PTS = [[0, 0], [0, 2], [2, 0], [8, 8], [8, 10], [10, 8]]
LABELS = [0, 0, 0, 1, 1, 1]
C0 = [[0.0, 0.0], [8.0, 8.0]]          # 초기 중심
C1 = [[0.667, 0.667], [8.667, 8.667]]  # 그룹 평균으로 갱신
INERTIA_1 = 10.667
PT_LETTER = ["A", "A", "A", "B", "B", "B"]  # 클러스터별 문자 라벨
FILLS = [cv.PRIMARY_FILL, cv.ORANGE_FILL]
EDGES = [cv.PRIMARY, cv.ORANGE]


def draw_points(ax):
    for (x, y), lab, letter in zip(PTS, LABELS, PT_LETTER):
        ax.scatter([x], [y], s=210, facecolor=FILLS[lab], edgecolor=EDGES[lab],
                   linewidths=2.4, zorder=4)
        ax.text(x, y, letter, ha="center", va="center", fontsize=12,
                color=EDGES[lab], fontweight="bold", zorder=5)


def draw_centers(ax, centers):
    for k, (cx, cy) in enumerate(centers):
        ax.scatter([cx], [cy], marker="X", s=340, color=cv.INK,
                   edgecolor=cv.CANVAS, linewidths=1.4, zorder=7)


def base_axes():
    fig, ax = cv.scatter_fig()
    ax.set_xlim(-2.5, 12.5)
    ax.set_ylim(-2.5, 12.5)
    ax.set_xticks([0, 4, 8, 12])
    ax.set_yticks([0, 4, 8, 12])
    return fig, ax


def render(state):
    fig, ax = base_axes()
    draw_points(ax)
    cv.fig_title(fig, "K-means: assign then update, one cycle")

    if state == "iter0":
        draw_centers(ax, C0)
        cv.fig_note(fig, 0.10, 0.045,
                    "iter0: assign points to nearest center  C=(0,0),(8,8)",
                    color=cv.INK, size=13)
        ax.text(-0.9, -1.6, "X=(0,0)", ha="left", va="center", fontsize=11,
                color=cv.INK, fontweight="bold", zorder=8)
        ax.text(7.1, 6.4, "X=(8,8)", ha="left", va="center", fontsize=11,
                color=cv.INK, fontweight="bold", zorder=8)
    elif state == "iter1":
        for a, b in zip(C0, C1):
            cv.arrow(ax, tuple(a), tuple(b), color=cv.INK, lw=2.4, ms=15)
        draw_centers(ax, C1)
        cv.fig_note(fig, 0.10, 0.045,
                    "iter1: centers -> (0.667,0.667),(8.667,8.667)  (group means)",
                    color=cv.INK, size=13)
        ax.text(1.2, 0.667, "(0.667,0.667)", ha="left", va="center", fontsize=11,
                color=cv.INK, fontweight="bold", zorder=8)
        ax.text(6.0, 9.6, "(8.667,8.667)", ha="left", va="center", fontsize=11,
                color=cv.INK, fontweight="bold", zorder=8)
    else:  # iter2
        draw_centers(ax, C1)
        cv.fig_note(fig, 0.10, 0.045,
                    "iter2: same assignment held -> stable; inertia = 10.667",
                    color=cv.INK, size=13)
        ax.text(1.2, 0.667, "(0.667,0.667)", ha="left", va="center", fontsize=11,
                color=cv.INK, fontweight="bold", zorder=8)
        ax.text(6.0, 9.6, "(8.667,8.667)", ha="left", va="center", fontsize=11,
                color=cv.INK, fontweight="bold", zorder=8)

    cv.save(fig, OUT, state)


for st in ("iter0", "iter1", "iter2"):
    render(st)
