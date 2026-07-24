#!/usr/bin/env python3
"""voronoi-boundary — 두 중심의 수직이등분선(등거리 경계)과 배정 규칙.

난점: "가장 가까운 중심에 배정"이 평면을 어떻게 두 영역으로 자르는지, 경계가
      왜 두 중심의 수직이등분선인지 학습자는 직관하지 못한다. 경계 위 점은
      두 중심에서 거리가 같다는 사실을 수치로 확인하지 못한다.
표현: 중심 A,B의 수직이등분선을 그어 영역 A/B를 옅게 칠하고, 표본점 3개를
      각각 강조해 두 중심까지의 제곱 유클리드 거리와 승자 영역을 ASCII로 표시.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/voronoi-boundary")

A = (0.667, 0.667)
B = (8.667, 8.667)
POINTS = {"point-1": (1.0, 1.0), "point-2": (5.0, 4.0), "point-3": (8.0, 9.0)}
XLIM = (-2.0, 12.0)
YLIM = (-2.0, 12.0)


def d2(p, c):
    return (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2


def base_axes():
    fig, ax = cv.scatter_fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xticks([0, 4, 8, 12])
    ax.set_yticks([0, 4, 8, 12])
    return fig, ax


def draw_regions(ax):
    # 경계: A,B 수직이등분선. midpoint (4.667,4.667), 방향 A->B 는 (1,1)이므로
    # 경계선 기울기 -1: x + y = 9.334  ->  y = 9.334 - x
    xs = [XLIM[0], XLIM[1]]
    ys = [9.334 - XLIM[0], 9.334 - XLIM[1]]
    # 영역 A(왼아래) 채우기: y < 9.334 - x
    ax.fill_between(xs, [YLIM[0], YLIM[0]], ys, color=cv.PRIMARY_FILL, zorder=0)
    ax.fill_between(xs, ys, [YLIM[1], YLIM[1]], color=cv.ORANGE_FILL, zorder=0)
    ax.plot(xs, ys, color=cv.INK, lw=2.6, zorder=3)
    # 영역 문자
    ax.text(0.5, 1.8, "A", ha="center", va="center", fontsize=30,
            color=cv.PRIMARY, fontweight="bold", zorder=2)
    ax.text(9.2, 8.2, "B", ha="center", va="center", fontsize=30,
            color=cv.ORANGE, fontweight="bold", zorder=2)
    # 중심 X 마커
    for c in (A, B):
        ax.scatter([c[0]], [c[1]], marker="X", s=340, color=cv.INK,
                   edgecolor=cv.CANVAS, linewidths=1.4, zorder=7)
    ax.text(A[0] + 0.3, A[1] - 0.9, "A=(0.667,0.667)", ha="left", va="center",
            fontsize=10.5, color=cv.INK, fontweight="bold", zorder=8)
    ax.text(B[0] - 0.3, B[1] + 0.9, "B=(8.667,8.667)", ha="right", va="center",
            fontsize=10.5, color=cv.INK, fontweight="bold", zorder=8)


def render(state):
    fig, ax = base_axes()
    draw_regions(ax)
    cv.fig_title(fig, "Voronoi boundary: nearest center wins")

    p = POINTS[state]
    da = d2(p, A)
    db = d2(p, B)
    win = "A" if da < db else "B"
    wcol = cv.PRIMARY if win == "A" else cv.ORANGE

    # 표본점 -> 두 중심 세그먼트
    ax.plot([p[0], A[0]], [p[1], A[1]], color=cv.MUTED, lw=1.8, ls="--", zorder=4)
    ax.plot([p[0], B[0]], [p[1], B[1]], color=cv.MUTED, lw=1.8, ls="--", zorder=4)
    ax.scatter([p[0]], [p[1]], s=240, facecolor=cv.CANVAS, edgecolor=wcol,
               linewidths=3.0, zorder=6)
    ax.text(p[0] + 0.35, p[1] + 0.35, "P", ha="left", va="bottom", fontsize=13,
            color=cv.INK, fontweight="bold", zorder=8)

    note = ("P=(%.0f,%.0f)  d2(A)=%.3f  d2(B)=%.3f  ->  region %s"
            % (p[0], p[1], da, db, win))
    cv.fig_note(fig, 0.10, 0.045, note, color=cv.INK, size=13)
    cv.save(fig, OUT, state)


for st in ("point-1", "point-2", "point-3"):
    render(st)
