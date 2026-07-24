#!/usr/bin/env python3
"""init-random-vs-kmeanspp — 초기 중심 시딩 전략 비교(무작위 vs k-means++).

난점: 학습자는 K-means 결과가 초기 중심에 좌우된다는 점, 무작위 시드가 한 덩이에
      몰리면 나쁜 국소최소로 빠질 수 있다는 점을 감각하지 못한다. k-means++가
      "거리제곱 가중"으로 씨앗을 멀리 퍼뜨린다는 규칙도 추상적으로만 안다.
표현: 고정된 3덩이 점구름에 대해 random은 두 씨앗을 한 덩이 안에 몰아 배치,
      kmeanspp는 서로 먼 덩이에 하나씩 배치. 중심은 X + 선택순서 번호(1,2).
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.kmeans_plusplus.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/init-random-vs-kmeanspp")

# 결정론 하드코딩 점구름 — 3개의 느슨한 덩이(각 10점)
BLOB1 = [[1.4, 2.1], [2.2, 1.6], [1.8, 2.8], [2.6, 2.3], [1.2, 1.5],
         [2.9, 1.9], [1.6, 3.1], [2.4, 2.9], [3.0, 2.5], [1.9, 1.2]]
BLOB2 = [[9.4, 2.6], [10.2, 3.1], [9.8, 2.0], [10.6, 2.8], [9.2, 3.4],
         [10.9, 3.5], [9.6, 3.9], [10.4, 2.2], [11.1, 2.9], [9.9, 3.2]]
BLOB3 = [[5.4, 9.6], [6.2, 10.1], [5.8, 9.0], [6.6, 9.8], [5.2, 10.4],
         [6.9, 10.5], [5.6, 8.6], [6.4, 8.9], [7.0, 9.9], [5.9, 10.2]]
CLOUD = BLOB1 + BLOB2 + BLOB3

# author 선택 초기 중심
RANDOM_SEEDS = [(1.7, 2.4), (2.5, 2.0)]      # 한 덩이 안에 몰림
KPP_SEEDS = [(2.1, 2.2), (10.1, 2.9)]        # 서로 먼 덩이에 하나씩

XLIM = (-1.0, 13.0)
YLIM = (-1.0, 12.5)


def base_axes():
    fig, ax = cv.scatter_fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xticks([0, 4, 8, 12])
    ax.set_yticks([0, 4, 8, 12])
    return fig, ax


def draw_cloud(ax):
    xs = [p[0] for p in CLOUD]
    ys = [p[1] for p in CLOUD]
    ax.scatter(xs, ys, s=120, facecolor=cv.FAINT, edgecolor=cv.MUTED,
               linewidths=1.6, zorder=3)


def draw_seeds(ax, seeds):
    for i, (cx, cy) in enumerate(seeds, start=1):
        ax.scatter([cx], [cy], marker="X", s=360, color=cv.INK,
                   edgecolor=cv.CANVAS, linewidths=1.4, zorder=7)
        ax.text(cx + 0.35, cy + 0.45, str(i), ha="left", va="bottom", fontsize=15,
                color=cv.INK, fontweight="bold", zorder=8)


def render(state):
    fig, ax = base_axes()
    draw_cloud(ax)
    if state == "random":
        draw_seeds(ax, RANDOM_SEEDS)
        cv.fig_title(fig, "Random init: seeds can land in one blob")
        cv.fig_note(fig, 0.10, 0.058,
                    "seeds crowded -> wasted space / bad local min risk",
                    color=cv.INK, size=13)
    else:
        draw_seeds(ax, KPP_SEEDS)
        cv.fig_title(fig, "k-means++ init: distance^2 weighted spread")
        cv.fig_note(fig, 0.10, 0.058,
                    "distance^2 weighted -> spread seeds",
                    color=cv.INK, size=13)
    cv.fig_note(fig, 0.10, 0.028,
                "k-means++ is still stochastic; still needs n_init + stability",
                color=cv.MUTED, size=12)
    cv.save(fig, OUT, state)


for st in ("random", "kmeanspp"):
    render(st)
