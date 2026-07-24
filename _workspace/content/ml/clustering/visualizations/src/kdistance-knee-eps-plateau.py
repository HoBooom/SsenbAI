#!/usr/bin/env python3
"""kdistance-knee-eps-plateau — k-거리 곡선의 무릎과 eps 평탄대(plateau).

난점: DBSCAN의 eps를 학습자는 임의로 고른다. 5-최근접 거리 곡선의 "무릎"이
      어디인지, 서로 다른 eps가 같은 분할을 내는 평탄대(국소 안정성)를 못 본다.
      게다가 어떤 eps에서 두 분할이 같다는 사실을 '권장값'으로 오해하기 쉽다.
표현: 위 패널은 정렬된 5-NN 거리 곡선 + 현재 eps 수평선 + 무릎(이상치) 구간 음영.
      아래 패널은 세 eps 행(clusters/noise/support/인접 ARI)의 ASCII 요약표로,
      현재 eps 행을 강조한다. 0.25 와 0.45 가 같은 분할(ARI=1.0)임을 평탄대로 보인다.
출처: https://scikit-learn.org/stable/modules/clustering.html#dbscan
"""
import sys
from pathlib import Path

import numpy as np
from sklearn.neighbors import NearestNeighbors

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/kdistance-knee-eps-plateau")

# ---- 픽스처 정확 재현 (min_samples=5, brute euclidean) ----
rng = np.random.default_rng(12)
dense = rng.normal([0, 0], [0.05, 0.05], (30, 2))
sparse = rng.normal([1, 1], [0.20, 0.20], (30, 2))
outliers = [[2, 0], [-1, 1], [0.5, 2]]
X = np.vstack([dense, sparse, outliers])
nn = NearestNeighbors(n_neighbors=5, algorithm="brute", metric="euclidean").fit(X)
dists, _ = nn.kneighbors(X)
K5 = np.sort(dists[:, 4])            # 5번째 최근접 거리(열 인덱스 4) 오름차순
IDX = np.arange(len(K5))
KNEE_LO, KNEE_HI = 59.0, 62.0        # 곡선이 급격히 치솟는 무릎(이상치) 구간

# ---- 아래 요약표 (상수, 현재 eps 강조) ----
T_HEADER = ["eps", "clusters", "noise", "support", "ARI vs next"]
T_ROWS = [
    ["0.12", "2", "12", "[21,30]", "0.772"],
    ["0.25", "2", "3", "[30,30]", "1.000"],
    ["0.45", "2", "3", "[30,30]", "-"],
]
T_COLW = [12.0, 14.0, 12.0, 16.0, 16.0]

STATES = {"eps012": (0.12, 0), "eps025": (0.25, 1), "eps045": (0.45, 2)}


def render(state):
    eps, sel = STATES[state]
    fig, axbg = cv.canvas()
    cv.title(ax=axbg, text="k-distance knee and the eps plateau (min_samples=5)")

    # 상단 곡선 패널
    axc = fig.add_axes([0.10, 0.50, 0.83, 0.34])
    axc.set_facecolor(cv.CANVAS)
    for s in axc.spines.values():
        s.set_edgecolor(cv.INK)
        s.set_linewidth(2.0)
    axc.tick_params(colors=cv.INK, labelsize=11, width=1.5)
    axc.axvspan(KNEE_LO, KNEE_HI, color=cv.ORANGE_FILL, zorder=0)
    axc.plot(IDX, K5, color=cv.INK, lw=2.4, zorder=3)
    axc.scatter(IDX, K5, s=14, color=cv.INK, zorder=4)
    axc.axhline(eps, color=cv.PRIMARY, lw=2.6, ls="--", zorder=5)
    axc.text(1.5, eps + 0.04, "eps = %.2f" % eps, ha="left", va="bottom",
             fontsize=12.5, color=cv.PRIMARY, fontweight="bold", zorder=6)
    axc.text((KNEE_LO + KNEE_HI) / 2, 1.30, "knee\n(outliers)", ha="center",
             va="top", fontsize=10.5, color=cv.ORANGE, fontweight="bold", zorder=6)
    axc.set_xlim(-1, 63)
    axc.set_ylim(0, 1.5)
    axc.set_xlabel("points sorted by 5th-NN distance", fontsize=11, color=cv.INK)
    axc.set_ylabel("5th-NN dist", fontsize=11, color=cv.INK)

    # 하단 ASCII 요약표
    cell_style = {(sel, j): (cv.PRIMARY_FILL, cv.PRIMARY, cv.INK, "bold")
                  for j in range(len(T_HEADER))}
    x0 = 50.0 - sum(T_COLW) / 2.0
    cv.table(axbg, x0, 33.0, T_HEADER, T_ROWS, T_COLW, row_h=5.4, fs=12.5,
             cell_style=cell_style)
    cv.note(axbg, 50.0, 4.5,
            "0.25 & 0.45 = same partition (plateau): local stability, NOT a recommended value",
            color=cv.ORANGE, size=12.5, ha="center")
    cv.save(fig, OUT, state)


for st in ("eps012", "eps025", "eps045"):
    render(st)
