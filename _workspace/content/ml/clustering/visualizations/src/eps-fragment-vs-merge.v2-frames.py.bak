#!/usr/bin/env python3
"""VIZ 2 — eps-fragment-vs-merge (12.4 DBSCAN eps 민감도).

난점: 단일 eps 하나가 결과를 뒤흔든다는 점 — 너무 작으면 파편화, 너무 크면 과병합.
     "군집 개수만 최적화"가 과병합을 좋은 결과로 착각하게 만드는 함정을 보여야 함.
표현: 두 밀집 blob + 대각선 bridge 점. 상태별 eps 원을 실제로 그리고 DBSCAN 라벨로 색칠.
      cluster0=PRIMARY, cluster1=ORANGE, noise=INK 'x'. 등거리 축으로 원을 둥글게.
출처: https://scikit-learn.org/stable/modules/clustering.html#dbscan
"""
import sys
from pathlib import Path

import numpy as np
from sklearn.cluster import DBSCAN

sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src")
import clusterviz as cv
from matplotlib.patches import Circle

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/eps-fragment-vs-merge")

# 결정론 고정 author fixture (하드코딩 좌표).
# 각 blob = 반경 0.30 오각형(이웃 간격 0.35) → eps=0.25에선 이웃 부족(noise),
# eps=0.60에선 blob 내부만 연결(2 clusters), eps=1.10에선 bridge가 두 blob을 잇는다.
BLOB_A = [[0.0000, 0.3000], [-0.2853, 0.0927], [-0.1763, -0.2427],
          [0.1763, -0.2427], [0.2853, 0.0927]]
BLOB_B = [[2.0000, 2.3000], [1.7147, 2.0927], [1.8237, 1.7573],
          [2.1763, 1.7573], [2.2853, 2.0927]]
BRIDGE = [[0.8000, 0.8000], [1.2000, 1.2000]]
PTS = np.array(BLOB_A + BLOB_B + BRIDGE)
MIN_SAMPLES = 3

STATES = {"small": 0.25, "review": 0.60, "large": 1.10}

CLUSTER_COLOR = {0: cv.PRIMARY, 1: cv.ORANGE}
CLUSTER_FILL = {0: cv.PRIMARY_FILL, 1: cv.ORANGE_FILL}


def render(state, eps, default=False):
    labels = DBSCAN(eps=eps, min_samples=MIN_SAMPLES).fit_predict(PTS)
    n_clusters = len(set(labels) - {-1})
    n_noise = int((labels == -1).sum())

    fig, ax = cv.scatter_fig(rect=(0.08, 0.11, 0.60, 0.72))
    ax.set_xlim(-0.9, 3.0)
    ax.set_ylim(-0.9, 3.0)
    ax.set_xlabel("x", fontsize=13, color=cv.INK)
    ax.set_ylabel("y", fontsize=13, color=cv.INK)

    # eps 이웃 반경 원(faint)
    for (x, y), lab in zip(PTS, labels):
        edge = cv.FAINT if lab == -1 else CLUSTER_COLOR.get(lab, cv.MUTED)
        ax.add_patch(Circle((x, y), eps, facecolor="none", edgecolor=edge,
                            linewidth=1.2, alpha=0.5, zorder=2))
    # 점
    for (x, y), lab in zip(PTS, labels):
        if lab == -1:
            ax.scatter([x], [y], s=200, marker="x", color=cv.INK, linewidth=3.2, zorder=5)
        else:
            ax.scatter([x], [y], s=170, marker="s",
                       facecolor=CLUSTER_FILL.get(lab, cv.CANVAS),
                       edgecolor=CLUSTER_COLOR.get(lab, cv.MUTED),
                       linewidth=2.4, zorder=4)

    cv.fig_title(fig, "DBSCAN eps sensitivity: fragment vs merge")

    # 우측 패널
    y = 0.80
    lines = [
        (f"state: {state.upper()}", cv.INK, "bold"),
        (f"eps = {eps:.2f}", cv.INK, "bold"),
        (f"min_samples = {MIN_SAMPLES}", cv.MUTED, "normal"),
        ("", cv.INK, "normal"),
        (f"clusters = {n_clusters}", cv.PRIMARY, "bold"),
        (f"noise    = {n_noise}", cv.INK, "bold"),
        ("", cv.INK, "normal"),
    ]
    if state == "small":
        lines += [("small eps ->", cv.MUTED, "normal"),
                  ("clusters fragmented,", cv.INK, "bold"),
                  ("most points noise", cv.INK, "bold")]
    elif state == "review":
        lines += [("mid eps ->", cv.MUTED, "normal"),
                  ("two clusters form,", cv.INK, "bold"),
                  ("bridge ambiguous", cv.ORANGE, "bold")]
    else:
        lines += [("large eps ->", cv.MUTED, "normal"),
                  ("bridge merges blobs", cv.INK, "bold"),
                  ("into ONE cluster", cv.PRIMARY, "bold")]
    for text, col, wt in lines:
        fig.text(0.72, y, text, ha="left", va="center", fontsize=13.5,
                 color=col, fontweight=wt, family=cv.MONO)
        y -= 0.050

    cv.fig_note(fig, 0.08, 0.045,
                "optimizing cluster-count alone can mistake over-merging for a good result",
                cv.MUTED, 12)
    cv.save(fig, OUT, state)
    print(f"  {state}: eps={eps} clusters={n_clusters} noise={n_noise} labels={list(labels)}")


if __name__ == "__main__":
    render("small", STATES["small"], default=True)
    render("review", STATES["review"])
    render("large", STATES["large"])
