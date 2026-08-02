#!/usr/bin/env python3
"""label-permutation-partition — 12.1 성공 기준 (라벨은 임의, 분할이 본질).

난점: 두 실행이 서로 다른 정수 라벨을 내면 "결과가 다르다"고 오해. 라벨은
      임의 치환일 뿐 같은 분할(partition)이면 ARI = 1.0 로 동일하다.
표현: 3그룹 9점을 고정. 색은 그룹(=분할)으로 일관되게(두 상태 동일) 칠하고,
      run-A/run-B에서 원시 정수 라벨만 치환되어 표시됨을 대비로 보인다.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html
"""
import sys
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = Path(SRC).parent / "frames" / "label-permutation-partition"

PTS = np.array([[-2.0, -1.0], [-2.2, -0.8], [-1.8, -1.2],
                [0.0, 2.0], [0.2, 2.1], [-0.2, 1.9],
                [2.0, -1.0], [2.2, -0.9], [1.8, -1.1]])
GROUPS = [(0, 3), (3, 6), (6, 9)]  # index ranges per visual group
GCOLOR = [cv.PRIMARY, cv.ORANGE, cv.MUTED]  # same partition color both states

LABELS_A = [1, 1, 1, 0, 0, 0, 2, 2, 2]
LABELS_B = [0, 0, 0, 2, 2, 2, 1, 1, 1]


def render(state):
    active = "A" if state == "run-A" else "B"
    fig, ax = cv.scatter_fig(equal=True)
    cv.fig_title(fig, "Label integers are arbitrary; the partition is what counts")

    # same group boundaries in both states (angular Rectangle per group)
    for g, (s, e) in enumerate(GROUPS):
        sub = PTS[s:e]
        x0, y0 = sub[:, 0].min(), sub[:, 1].min()
        x1, y1 = sub[:, 0].max(), sub[:, 1].max()
        pad = 0.42
        ax.add_patch(Rectangle((x0 - pad, y0 - pad),
                               (x1 - x0) + 2 * pad, (y1 - y0) + 2 * pad,
                               facecolor="none", edgecolor=GCOLOR[g],
                               linewidth=2.2, linestyle=(0, (5, 3)),
                               zorder=2, joinstyle="miter"))

    for g, (s, e) in enumerate(GROUPS):
        centroid = PTS[s:e].mean(axis=0)
        for i in range(s, e):
            ax.scatter(PTS[i, 0], PTS[i, 1], s=210, facecolor=GCOLOR[g],
                       edgecolor=cv.INK, linewidth=1.8, zorder=4)
            a, b = LABELS_A[i], LABELS_B[i]
            # single compact label per point, active run listed first
            if active == "A":
                text = "A{}/B{}".format(a, b)
            else:
                text = "B{}/A{}".format(b, a)
            # fan labels radially out of the group centroid so identical
            # in-group labels do not stack on top of each other
            d = PTS[i] - centroid
            n = float(np.hypot(*d))
            u = d / n if n > 1e-6 else np.array([1.0, 0.0])
            off = u * 30.0
            ha = "left" if off[0] >= 0 else "right"
            ax.annotate(text, (PTS[i, 0], PTS[i, 1]),
                        textcoords="offset points", xytext=(off[0], off[1]),
                        ha=ha, va="center", fontsize=10.5, fontweight="bold",
                        color=cv.INK, fontfamily=cv.MONO, zorder=5)

    ax.set_xlabel("x1", fontsize=13, color=cv.INK, fontfamily=cv.SANS)
    ax.set_ylabel("x2", fontsize=13, color=cv.INK, fontfamily=cv.SANS)
    ax.margins(0.22)

    cv.fig_note(fig, 0.5, 0.885, "raw labels: {}".format("run A" if active == "A"
                else "run B"), color=cv.PRIMARY, size=14, ha="center")
    # ARI note inside the plot (top-left empty area) to avoid the x-axis label
    ax.annotate("raw_labels_equal = False\npartition ARI = 1.0",
                xy=(0.03, 0.965), xycoords="axes fraction", ha="left", va="top",
                fontsize=12, fontweight="bold", color=cv.INK, fontfamily=cv.MONO,
                zorder=6)
    cv.save(fig, OUT, state)


for st in ("run-A", "run-B"):
    render(st)
