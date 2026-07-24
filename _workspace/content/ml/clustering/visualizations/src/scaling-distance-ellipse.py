#!/usr/bin/env python3
"""scaling-distance-ellipse — 12.1 성공 기준 (스케일이 거리를 지배한다).

난점: 유클리드 거리는 단위가 큰 피처(body mass g)가 작은 피처(bill length mm)를
      압도한다. "가장 가까운 쌍"이 사실상 큰 축 하나로 결정되어 버린다.
표현: 실제 Palmer 3행(bill_len mm, body_mass g)을 raw 단위로 찍어 최근접 쌍을
      표시하고, 같은 3점을 z-score 표준화한 뒤 다시 찍으면 최근접 쌍이 바뀜을 보인다.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "scaling-distance-ellipse"

# 3 real Palmer rows: (bill length mm, body mass g)
RAW = np.array([[39.1, 3750.0], [46.1, 4500.0], [50.0, 5700.0]])
IDS = ["P1", "P2", "P3"]


def pair_dists(pts):
    return {(i, j): float(np.hypot(*(pts[i] - pts[j])))
            for i, j in combinations(range(3), 2)}


def nearest(dists):
    return min(dists, key=dists.get)


def render(state):
    if state == "raw":
        pts = RAW
        xlabel, ylabel = "bill length (mm)", "body mass (g)"
        eq = False
        dfmt = "{:.1f}"
        subtitle = "raw units: body mass (g) range ~1950 dwarfs bill length (mm) range ~11"
    else:
        mean = RAW.mean(axis=0)
        std = RAW.std(axis=0)  # population std (ddof=0) over the 3 pts
        pts = (RAW - mean) / std
        xlabel, ylabel = "bill length (z)", "body mass (z)"
        eq = True
        dfmt = "{:.2f}"
        subtitle = "z-score both features: axes comparable, nearest pair can flip"

    dists = pair_dists(pts)
    near = nearest(dists)

    fig, ax = cv.scatter_fig(equal=eq)
    cv.fig_title(fig, "Scaling decides which points are 'nearest'")
    cv.fig_note(fig, 0.5, 0.885, subtitle, color=cv.MUTED, size=12.5, ha="center")

    # nearest-pair connector (drawn under points)
    (a, b) = near
    ax.plot([pts[a, 0], pts[b, 0]], [pts[a, 1], pts[b, 1]], color=cv.ORANGE,
            lw=3.2, zorder=2, solid_capstyle="round")

    ax.scatter(pts[:, 0], pts[:, 1], s=190, facecolor=cv.PRIMARY_FILL,
               edgecolor=cv.PRIMARY, linewidth=2.6, zorder=4)
    for i, name in enumerate(IDS):
        ax.annotate(name, (pts[i, 0], pts[i, 1]),
                    textcoords="offset points", xytext=(10, 8),
                    fontsize=14, fontweight="bold", color=cv.INK,
                    fontfamily=cv.MONO, zorder=5)

    ax.set_xlabel(xlabel, fontsize=13, color=cv.INK, fontfamily=cv.SANS)
    ax.set_ylabel(ylabel, fontsize=13, color=cv.INK, fontfamily=cv.SANS)
    ax.margins(0.20)

    # distance table (ASCII). equal-aspect (standardized) narrows the axes,
    # so anchor the panel in the left margin; raw sits over empty plot space.
    tx = 0.135 if state == "raw" else 0.030
    lines = ["pairwise euclidean distance:"]
    for (i, j), d in dists.items():
        tag = "  <- near" if (i, j) == near else ""
        lines.append("d({},{}) = {}{}".format(IDS[i], IDS[j], dfmt.format(d), tag))
    for k, ln in enumerate(lines):
        col = cv.ORANGE if "near" in ln else cv.INK
        cv.fig_note(fig, tx, 0.80 - k * 0.045, ln, color=col, size=11.5,
                    ha="left", weight="bold", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("raw", "standardized"):
    render(st)
