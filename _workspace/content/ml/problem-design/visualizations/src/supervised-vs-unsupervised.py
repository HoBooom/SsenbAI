#!/usr/bin/env python3
"""supervised-vs-unsupervised — 정답이 있으면 지도, 없으면 비지도 (frames, 2 states).

학습 포인트: 완전히 같은 점(같은 데이터)이라도, 각 점에 정답 라벨이 함께 주어지면
지도학습(라벨을 예측하는 경계를 배움)이고, 라벨이 없으면 비지도학습(가까운 점끼리
스스로 묶어 구조를 찾음)이 된다. 데이터가 아니라 "정답의 유무"가 갈래를 정한다.

레이아웃: 두 특징 축의 산점도. supervised 상태는 두 클래스를 색·모양으로 구분하고
결정 경계를 그린다. unsupervised 상태는 같은 점을 모두 회색으로 바꾸고 알고리즘이
찾은 두 묶음을 점선 타원으로 감싼다. 프레임 안 한글 없음 — 영문/기호만.
두 상태 모두 정확히 1280x720(set_position 전체 채움 + bbox_inches 미사용).

상태:
  supervised:   라벨 주어짐 → 클래스 색·모양 + 결정 경계.
  unsupervised: 라벨 없음 → 회색 점 + 발견한 두 묶음.

실행: ../../../../tools/viz/.venv/bin/python src/supervised-vs-unsupervised.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse, RegularPolygon, Circle
from matplotlib.lines import Line2D

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"; FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "supervised-vs-unsupervised"

# plot region in frame coords
PX0, PX1, PY0, PY1 = 1.35, 8.55, 0.95, 5.95
SX = (PX1 - PX0) / 10.0
SY = (PY1 - PY0) / 10.0

# class 0 (lower-left blob) and class 1 (upper-right blob) — data coords in [0,10]
CLASS0 = [(2.6, 3.6), (3.0, 4.6), (3.6, 3.9), (2.9, 4.9), (3.8, 4.7), (2.4, 4.3), (3.4, 3.2)]
CLASS1 = [(6.2, 5.4), (6.9, 6.4), (7.3, 5.7), (6.4, 6.6), (7.1, 6.9), (6.0, 6.0), (7.5, 6.2)]

STATES = ["supervised", "unsupervised"]


def fx(d):
    return PX0 + d * SX


def fy(d):
    return PY0 + d * SY


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # title
    if state == "supervised":
        t = "Supervised learning: labels are given, learn to predict them"
    else:
        t = "Unsupervised learning: no labels, find the structure"
    ax.text(0.4, 6.82, t, ha="left", va="center", fontsize=20,
            color=INK, fontweight="bold")

    # plot frame + axes
    ax.add_patch(Rectangle((PX0, PY0), PX1 - PX0, PY1 - PY0, facecolor=CANVAS,
                           edgecolor=INK, lw=2.2, zorder=1, joinstyle="miter"))
    ax.text((PX0 + PX1) / 2, PY0 - 0.35, "feature 1", ha="center", va="center",
            fontsize=12.5, color=MUTED, fontweight="bold")
    ax.text(PX0 - 0.35, (PY0 + PY1) / 2, "feature 2", ha="center", va="center",
            fontsize=12.5, color=MUTED, fontweight="bold", rotation=90)

    if state == "unsupervised":
        # enclosing groups discovered by clustering (drawn under points)
        for (cx, cy, r) in [(3.1, 4.2, 1.35), (6.8, 6.1, 1.25)]:
            ax.add_patch(Ellipse((fx(cx), fy(cy)), 2 * r * SX, 2 * r * SY,
                                 facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.4,
                                 linestyle=(0, (5, 3)), alpha=0.9, zorder=1))
        ax.text(fx(3.1), fy(4.2) - 1.35 * SY - 0.22, "group 1", ha="center",
                va="center", fontsize=12.5, color=PRIMARY, fontweight="bold")
        ax.text(fx(6.8), fy(6.1) + 1.25 * SY + 0.22, "group 2", ha="center",
                va="center", fontsize=12.5, color=PRIMARY, fontweight="bold")

    # points
    if state == "supervised":
        for (dx, dy) in CLASS0:
            ax.add_patch(Circle((fx(dx), fy(dy)), 0.11, facecolor=PRIMARY,
                                edgecolor=INK, lw=1.2, zorder=3))
        for (dx, dy) in CLASS1:
            ax.add_patch(RegularPolygon((fx(dx), fy(dy)), numVertices=3, radius=0.15,
                                        orientation=0, facecolor=ORANGE,
                                        edgecolor=INK, lw=1.2, zorder=3))
        # decision boundary line (data (1.5,6.8) -> (8.5,3.0))
        ax.add_line(Line2D([fx(1.5), fx(8.5)], [fy(6.8), fy(3.0)], color=INK,
                           lw=2.6, linestyle=(0, (6, 3)), zorder=2))
        ax.text(fx(7.7), fy(1.55), "decision boundary", ha="center", va="center",
                fontsize=11.5, color=INK, fontweight="bold", zorder=4)
    else:
        for (dx, dy) in CLASS0 + CLASS1:
            ax.add_patch(Circle((fx(dx), fy(dy)), 0.11, facecolor=MUTED,
                                edgecolor=INK, lw=1.0, zorder=3))

    # ---- right legend / annotation panel ----
    lx = 9.05
    ax.add_patch(Rectangle((lx, 0.95), 3.35, 5.0, facecolor=CANVAS,
                           edgecolor=FAINT, lw=1.5, zorder=1, joinstyle="miter"))
    if state == "supervised":
        ax.text(lx + 0.2, 5.55, "Each point has a label", ha="left", va="center",
                fontsize=13.5, color=INK, fontweight="bold")
        # legend swatches
        ax.add_patch(Circle((lx + 0.42, 4.95), 0.12, facecolor=PRIMARY,
                            edgecolor=INK, lw=1.2, zorder=3))
        ax.text(lx + 0.72, 4.95, "class A", ha="left", va="center",
                fontsize=12.5, color=INK)
        ax.add_patch(RegularPolygon((lx + 0.42, 4.45), numVertices=3, radius=0.16,
                                    facecolor=ORANGE, edgecolor=INK, lw=1.2, zorder=3))
        ax.text(lx + 0.72, 4.45, "class B", ha="left", va="center",
                fontsize=12.5, color=INK)
        ax.add_line(Line2D([lx + 0.28, lx + 0.58], [3.95, 3.95], color=INK,
                           lw=2.6, linestyle=(0, (6, 3)), zorder=3))
        ax.text(lx + 0.72, 3.95, "boundary", ha="left", va="center",
                fontsize=12.5, color=INK)
        goal = ("Goal: learn a rule that\n"
                "predicts the label of a\n"
                "NEW point.\n\n"
                "e.g. classification,\n"
                "regression")
        ax.text(lx + 0.2, 2.6, goal, ha="left", va="top", fontsize=12,
                color=MUTED)
    else:
        ax.text(lx + 0.2, 5.55, "No labels are given", ha="left", va="center",
                fontsize=13.5, color=INK, fontweight="bold")
        ax.add_patch(Circle((lx + 0.42, 4.95), 0.12, facecolor=MUTED,
                            edgecolor=INK, lw=1.0, zorder=3))
        ax.text(lx + 0.72, 4.95, "one data point", ha="left", va="center",
                fontsize=12.5, color=INK)
        ax.add_patch(Ellipse((lx + 0.42, 4.4), 0.5, 0.34, facecolor=PRIMARY_FILL,
                             edgecolor=PRIMARY, lw=2.0, linestyle=(0, (4, 2)),
                             zorder=3))
        ax.text(lx + 0.82, 4.4, "found group", ha="left", va="center",
                fontsize=12.5, color=INK)
        goal = ("Goal: discover structure\n"
                "the data already has\n"
                "(nearby points cluster).\n\n"
                "e.g. clustering,\n"
                "dimensionality reduction,\n"
                "anomaly detection")
        ax.text(lx + 0.2, 3.7, goal, ha="left", va="top", fontsize=12,
                color=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in STATES:
        render(s)
