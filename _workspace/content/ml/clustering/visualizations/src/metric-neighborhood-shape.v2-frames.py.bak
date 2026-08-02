#!/usr/bin/env python3
"""VIZ 3 — metric-neighborhood-shape (12.4 거리 metric에 따른 이웃 정의).

난점: 같은 eps 숫자라도 metric이 다르면 "이웃"의 모양과 집합이 달라진다는 점.
     euclidean 원 vs manhattan 다이아몬드가 서로 다른 점을 이웃으로 잡음을 대비로 보여야 함.
표현: 중심 c=(0,0) + 고정 8점. eps=1.0 경계 도형을 실제로 그리고 내부 점만 PRIMARY 강조.
      내부 집합이 상태마다 달라짐을 id 목록으로 명시. 등거리 축.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise_distances.html
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src")
import clusterviz as cv
from matplotlib.patches import Circle, Polygon

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/metric-neighborhood-shape")

CENTER = np.array([0.0, 0.0])
EPS = 1.0
# 고정 8점 (p1..p8). 일부는 원 안/다이아몬드 밖에 위치해 metric 차이를 드러낸다.
PTS = np.array([
    [0.90, 0.00],   # p1
    [0.00, -0.85],  # p2
    [0.60, 0.60],   # p3  (원 안, 다이아 밖)
    [-0.55, 0.55],  # p4  (원 안, 다이아 밖)
    [0.70, -0.50],  # p5  (원 안, 다이아 밖)
    [1.10, 0.20],   # p6  (둘 다 밖)
    [-0.30, 0.40],  # p7
    [0.95, 0.55],   # p8  (둘 다 밖)
])
IDS = [f"p{i+1}" for i in range(len(PTS))]


def euclid_in(p):
    return p[0] ** 2 + p[1] ** 2 <= EPS + 1e-9


def manhattan_in(p):
    return abs(p[0]) + abs(p[1]) <= EPS + 1e-9


def render(state):
    inside_fn = euclid_in if state == "euclidean" else manhattan_in
    inside = [i for i, p in enumerate(PTS) if inside_fn(p)]
    ids_in = [IDS[i] for i in inside]

    fig, ax = cv.scatter_fig(rect=(0.07, 0.11, 0.58, 0.72))
    ax.set_xlim(-1.5, 1.6)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("x", fontsize=13, color=cv.INK)
    ax.set_ylabel("y", fontsize=13, color=cv.INK)

    # 경계 도형
    if state == "euclidean":
        ax.add_patch(Circle((0, 0), EPS, facecolor=cv.PRIMARY_FILL, edgecolor=cv.PRIMARY,
                            linewidth=2.6, alpha=0.55, zorder=1))
        eq = "x^2 + y^2 <= 1"
    else:
        dia = Polygon([(EPS, 0), (0, EPS), (-EPS, 0), (0, -EPS)], closed=True,
                      facecolor=cv.PRIMARY_FILL, edgecolor=cv.PRIMARY, linewidth=2.6,
                      alpha=0.55, zorder=1)
        ax.add_patch(dia)
        eq = "|x| + |y| <= 1"

    # 중심
    ax.scatter([0], [0], s=230, marker="D", facecolor=cv.INK, edgecolor=cv.INK,
               linewidth=2.0, zorder=6)
    ax.annotate("c", (0, 0), textcoords="offset points", xytext=(9, 7),
                fontsize=13, color=cv.INK, fontweight="bold", family=cv.MONO, zorder=7)

    # 점
    for i, p in enumerate(PTS):
        if i in inside:
            ax.scatter([p[0]], [p[1]], s=180, marker="s", facecolor=cv.PRIMARY_FILL,
                       edgecolor=cv.PRIMARY, linewidth=2.6, zorder=5)
        else:
            ax.scatter([p[0]], [p[1]], s=150, marker="o", facecolor="none",
                       edgecolor=cv.MUTED, linewidth=2.2, zorder=5)
        ax.annotate(IDS[i], (p[0], p[1]), textcoords="offset points", xytext=(8, 8),
                    fontsize=11.5, color=cv.INK if i in inside else cv.MUTED,
                    fontweight="bold", family=cv.MONO, zorder=7)

    cv.fig_title(fig, f"Same eps=1.0, neighborhood by metric: {state.upper()}")

    y = 0.80
    lines = [
        (f"state: {state.upper()}", cv.INK, "bold"),
        (f"eps = {EPS:.1f}", cv.INK, "bold"),
        (f"boundary: {eq}", cv.PRIMARY, "bold"),
        ("", cv.INK, "normal"),
        (f"neighbors = {len(inside)}", cv.INK, "bold"),
        ("inside ids:", cv.MUTED, "normal"),
        ("  " + ", ".join(ids_in), cv.PRIMARY, "bold"),
        ("", cv.INK, "normal"),
        ("(center c excluded", cv.MUTED, "normal"),
        (" from the count)", cv.MUTED, "normal"),
    ]
    for text, col, wt in lines:
        fig.text(0.69, y, text, ha="left", va="center", fontsize=13.5,
                 color=col, fontweight=wt, family=cv.MONO)
        y -= 0.052

    cv.fig_note(fig, 0.07, 0.045,
                "same eps number, different neighborhood by metric", cv.MUTED, 12)
    cv.save(fig, OUT, state)
    print(f"  {state}: neighbors={len(inside)} ids={ids_in}")


if __name__ == "__main__":
    render("euclidean")
    render("manhattan")
