#!/usr/bin/env python3
"""VIZ 4 — density-tree-persistence (12.4 HDBSCAN 응축 트리·지속성).

난점: HDBSCAN이 "고정 eps 하나"가 아니라 여러 밀도 높이에서 지속되는 군집을 고른다는 개념.
     응축 트리의 cut 높이가 결과(미세분할 / 두 지속군집 / 병합+noise)를 바꾼다는 걸 보여야 함.
표현: 좌측 소형 산점도(dense=PRIMARY 조밀, sparse=ORANGE 넓게, outlier 3=INK 'x') +
      우측 도식 merge/condensed 트리(정확 덴드로그램 아님). 수평 cut 선이 상태별로 이동.
      정확 덴드로그램이 아니라 지지도(n) 라벨을 붙인 스키매틱 가지 구조.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.HDBSCAN.html
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src")
import clusterviz as cv
from matplotlib.patches import Rectangle

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/density-tree-persistence")

# 결정론 fixture 재현
rng = np.random.default_rng(12)
dense = rng.normal([0, 0], [0.05, 0.05], (30, 2))
sparse = rng.normal([1, 1], [0.20, 0.20], (30, 2))
outliers = np.array([[2, 0], [-1, 1], [0.5, 2]], dtype=float)

# ----- 산점도 좌표 → 캔버스 박스 매핑 -----
SBX = (6.0, 40.0)   # canvas x
SBY = (22.0, 70.0)  # canvas y
XDOM = (-1.35, 2.35)
YDOM = (-0.45, 2.35)


def sx(dx):
    return SBX[0] + (dx - XDOM[0]) / (XDOM[1] - XDOM[0]) * (SBX[1] - SBX[0])


def sy(dy):
    return SBY[0] + (dy - YDOM[0]) / (YDOM[1] - YDOM[0]) * (SBY[1] - SBY[0])


def draw_scatter(ax):
    # 산점 박스 테두리
    ax.add_patch(Rectangle((SBX[0] - 2, SBY[0] - 4), (SBX[1] - SBX[0]) + 6,
                           (SBY[1] - SBY[0]) + 12, facecolor=cv.CANVAS,
                           edgecolor=cv.FAINT, linewidth=1.8, zorder=1))
    cv.note(ax, (SBX[0] + SBX[1]) / 2, SBY[1] + 6, "63 points", cv.INK, 13, ha="center")
    ax.scatter([sx(p[0]) for p in dense], [sy(p[1]) for p in dense], s=26, marker="s",
               facecolor=cv.PRIMARY_FILL, edgecolor=cv.PRIMARY, linewidth=1.0, zorder=4)
    ax.scatter([sx(p[0]) for p in sparse], [sy(p[1]) for p in sparse], s=30, marker="o",
               facecolor=cv.ORANGE_FILL, edgecolor=cv.ORANGE, linewidth=1.0, zorder=4)
    ax.scatter([sx(p[0]) for p in outliers], [sy(p[1]) for p in outliers], s=90,
               marker="x", color=cv.INK, linewidth=2.6, zorder=5)
    cv.note(ax, sx(0), sy(-0.35), "dense", cv.PRIMARY, 11, ha="center")
    cv.note(ax, sx(1.0), sy(1.55), "sparse", cv.ORANGE, 11, ha="center")
    cv.note(ax, sx(2.0), sy(0.0) - 3.2, "noise", cv.INK, 10.5, ha="center")


# ----- 도식 트리 정의 (canvas 좌표) -----
# 세로축 = 밀도 높이(위=고밀도). 막대는 지지도(cluster)를 뜻한다.
BAR_W = 2.2
# (x, y_top, y_bot)
SUB_A = (57.0, 80.0, 60.0)   # dense 미세 하위군집 A
SUB_B = (63.0, 80.0, 60.0)   # dense 미세 하위군집 B
DENSE = (60.0, 60.0, 30.0)   # dense (n=30)
SPARSE = (80.0, 52.0, 30.0)  # sparse (n=30)
ROOT = (70.0, 30.0, 18.0)    # 전체 병합
NOISE_X = 90.0

CUTS = {"high-cut": 70.0, "mid-cut": 45.0, "low-cut": 25.0}


def bar(ax, spec, color, fill, lw=2.6, highlight=False):
    x, yt, yb = spec
    ax.add_patch(Rectangle((x - BAR_W / 2, yb), BAR_W, yt - yb,
                           facecolor=fill, edgecolor=color, linewidth=lw,
                           zorder=4 if highlight else 3, joinstyle="miter"))


def connector(ax, x0, x1, y, color=cv.INK, lw=2.4):
    ax.plot([x0, x1], [y, y], color=color, linewidth=lw, solid_capstyle="butt", zorder=3)


def draw_tree(ax, selected):
    # selected: set of keys among {'subs','dense','sparse','root'}
    def col(key, base):
        return base if key in selected else cv.MUTED
    def fill(key, base):
        return base if key in selected else cv.CANVAS

    # 미세 하위군집 A/B (dense가 고밀도에서 둘로 갈림)
    hl = "subs" in selected
    bar(ax, SUB_A, col("subs", cv.PRIMARY), fill("subs", cv.PRIMARY_FILL), highlight=hl)
    bar(ax, SUB_B, col("subs", cv.PRIMARY), fill("subs", cv.PRIMARY_FILL), highlight=hl)
    connector(ax, SUB_A[0], SUB_B[0], 60.0, cv.INK)
    connector(ax, DENSE[0], DENSE[0], 60.0)  # no-op point

    # dense (n=30)
    hl = "dense" in selected
    bar(ax, DENSE, col("dense", cv.PRIMARY), fill("dense", cv.PRIMARY_FILL), highlight=hl)
    # sparse (n=30)
    hl = "sparse" in selected
    bar(ax, SPARSE, col("sparse", cv.ORANGE), fill("sparse", cv.ORANGE_FILL), highlight=hl)
    # 하단 병합 connector + root
    connector(ax, DENSE[0], SPARSE[0], 30.0, cv.INK)
    hl = "root" in selected
    bar(ax, ROOT, col("root", cv.INK), fill("root", cv.FAINT if "root" in selected else cv.CANVAS),
        highlight=hl)

    # noise leaf (3 outliers) — 지속 군집에 결코 속하지 않음
    for dy in (24.0, 21.0, 18.0):
        ax.scatter([NOISE_X], [dy], s=70, marker="x", color=cv.INK, linewidth=2.4, zorder=5)

    # 라벨
    cv.note(ax, 60.0, 82.5, "fine sub-clusters", cv.PRIMARY, 11, ha="center")
    cv.note(ax, DENSE[0] - 8.5, 45.0, "dense", cv.PRIMARY, 12, ha="right")
    cv.note(ax, DENSE[0] - 8.5, 41.5, "(n=30)", cv.PRIMARY, 11, ha="right")
    cv.note(ax, SPARSE[0] + 5.5, 42.0, "sparse", cv.ORANGE, 12, ha="left")
    cv.note(ax, SPARSE[0] + 5.5, 38.5, "(n=30)", cv.ORANGE, 11, ha="left")
    cv.note(ax, NOISE_X, 14.0, "noise", cv.INK, 11, ha="center")
    cv.note(ax, NOISE_X, 10.8, "(n=3)", cv.INK, 10.5, ha="center")

    # 밀도 높이 축 화살표
    cv.arrow(ax, (49.5, 18.0), (49.5, 82.0), cv.MUTED, lw=2.0)
    cv.note(ax, 48.0, 80.0, "high", cv.MUTED, 11, ha="right")
    cv.note(ax, 48.0, 20.0, "low", cv.MUTED, 11, ha="right")
    cv.note(ax, 46.0, 50.0, "density", cv.MUTED, 11, ha="right")


SELECTED = {
    "high-cut": {"subs"},
    "mid-cut": {"dense", "sparse"},
    "low-cut": {"root"},
}
NOTES = {
    "high-cut": ("cut high -> splits into", "fine sub-clusters"),
    "mid-cut": ("cut mid -> selects the two", "persistent clusters (30/30)"),
    "low-cut": ("cut low -> branches merge,", "3 outliers left as noise"),
}


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "HDBSCAN: clusters that persist across density heights")
    draw_scatter(ax)
    draw_tree(ax, SELECTED[state])

    # cut 선
    cy = CUTS[state]
    ax.plot([50.5, 97.0], [cy, cy], color=cv.INK, linewidth=2.6,
            linestyle=(0, (5, 3)), zorder=6)
    cv.note(ax, 97.0, cy + 3.2, f"cut: {state}", cv.INK, 11.5, ha="right")

    # 하단 설명
    l1, l2 = NOTES[state]
    cv.note(ax, 6.0, 12.5, l1, cv.INK, 12.5, ha="left")
    cv.note(ax, 6.0, 8.5, l2, cv.INK, 12.5, ha="left")
    cv.note(ax, 6.0, 4.2,
            "HDBSCAN picks sets that persist across density heights, not one fixed eps",
            cv.MUTED, 11, ha="left")
    cv.save(fig, OUT, state)


if __name__ == "__main__":
    render("high-cut")
    render("mid-cut")
    render("low-cut")
