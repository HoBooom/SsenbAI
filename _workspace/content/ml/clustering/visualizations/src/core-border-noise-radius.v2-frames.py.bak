#!/usr/bin/env python3
"""VIZ 1 — core-border-noise-radius (12.4 DBSCAN/HDBSCAN).

난점: DBSCAN의 core/border/noise 구분과 eps 이웃 반경을 한 화면에서 직관적으로 보이기.
     noise(-1)를 "나쁜 고객/오류"로 오해하는 학습자 오개념을 정면으로 차단해야 함.
표현: eps=0.25 원을 core 점 둘레에 그려 밀집 판정을, noise 점은 INK 'x'로 분리 표시.
      cluster0=PRIMARY, cluster1=ORANGE(값 순서 램프 아님). 등거리 축으로 원을 둥글게.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html
"""
import sys
from pathlib import Path

sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src")
import clusterviz as cv
from matplotlib.patches import Circle

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/core-border-noise-radius")

# 결정론 고정 fixture (프롬프트 명시)
PTS = [[0.0, 0.0], [0.1, 0.0], [0.0, 0.1], [0.1, 0.1], [0.2, 0.05],
       [2.0, 2.0], [2.1, 2.0], [2.0, 2.1], [2.1, 2.1], [1.9, 2.05],
       [1.0, 1.0], [4.0, 0.0]]
LABELS = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, -1, -1]
CORE_IDX = list(range(10))      # 0..9 모두 core
NOISE_IDX = [10, 11]
EPS = 0.25


def color_for(i):
    return cv.PRIMARY if LABELS[i] == 0 else cv.ORANGE


def fill_for(i):
    return cv.PRIMARY_FILL if LABELS[i] == 0 else cv.ORANGE_FILL


def base_axes():
    fig, ax = cv.scatter_fig(rect=(0.08, 0.11, 0.60, 0.72))
    ax.set_xlim(-0.6, 4.7)
    ax.set_ylim(-0.7, 2.9)
    ax.set_xlabel("x", fontsize=13, color=cv.INK)
    ax.set_ylabel("y", fontsize=13, color=cv.INK)
    return fig, ax


def draw_circles(ax, faint=False):
    for i in CORE_IDX:
        x, y = PTS[i]
        edge = cv.FAINT if faint else color_for(i)
        ax.add_patch(Circle((x, y), EPS, facecolor="none", edgecolor=edge,
                            linewidth=1.4 if faint else 2.0, alpha=0.9, zorder=2))


def draw_points(ax, show_noise_x=False):
    # core / cluster 점
    for i in CORE_IDX:
        x, y = PTS[i]
        ax.scatter([x], [y], s=170, marker="s", facecolor=fill_for(i),
                   edgecolor=color_for(i), linewidth=2.4, zorder=4)
    # noise 점
    for i in NOISE_IDX:
        x, y = PTS[i]
        if show_noise_x:
            ax.scatter([x], [y], s=210, marker="x", color=cv.INK, linewidth=3.4, zorder=5)
        else:
            ax.scatter([x], [y], s=150, marker="o", facecolor="none",
                       edgecolor=cv.MUTED, linewidth=2.2, zorder=4)


def badge(fig, letter):
    fig.text(0.632, 0.905, letter, ha="right", va="center", fontsize=22,
             color=cv.INK, fontweight="bold", family=cv.MONO)


def side_lines(fig, rows):
    y = 0.78
    for text, col, wt in rows:
        fig.text(0.72, y, text, ha="left", va="center", fontsize=13.5,
                 color=col, fontweight=wt, family=cv.MONO)
        y -= 0.052


def render_core():
    fig, ax = base_axes()
    draw_circles(ax, faint=False)
    draw_points(ax, show_noise_x=False)
    cv.fig_title(fig, "DBSCAN: core / border / noise    eps=0.25  min_samples=3")
    badge(fig, "CORE")
    side_lines(fig, [
        ("state: CORE", cv.INK, "bold"),
        ("cluster 0 = PRIMARY (5 pts)", cv.PRIMARY, "bold"),
        ("cluster 1 = ORANGE  (5 pts)", cv.ORANGE, "bold"),
        ("", cv.INK, "normal"),
        ("min_samples=3 met -> core", cv.INK, "bold"),
        ("(self included in count)", cv.MUTED, "normal"),
        ("core indices: 0..9", cv.MUTED, "normal"),
    ])
    cv.fig_note(fig, 0.08, 0.045,
                "eps circle = neighborhood radius around each core point", cv.MUTED, 12)
    cv.save(fig, OUT, "core")


def render_border():
    fig, ax = base_axes()
    draw_circles(ax, faint=True)
    draw_points(ax, show_noise_x=False)
    cv.fig_title(fig, "DBSCAN: core / border / noise    eps=0.25  min_samples=3")
    badge(fig, "BORDER")
    side_lines(fig, [
        ("state: BORDER", cv.INK, "bold"),
        ("", cv.INK, "normal"),
        ("no border points in", cv.INK, "bold"),
        ("this fixture", cv.INK, "bold"),
        ("", cv.INK, "normal"),
        ("border = non-core point", cv.MUTED, "normal"),
        ("within eps of a core", cv.MUTED, "normal"),
        ("here: every dense pt", cv.MUTED, "normal"),
        ("is already core", cv.MUTED, "normal"),
    ])
    cv.fig_note(fig, 0.08, 0.045,
                "core circles shown faint; no point sits on a cluster edge", cv.MUTED, 12)
    cv.save(fig, OUT, "border")


def render_noise():
    fig, ax = base_axes()
    draw_circles(ax, faint=True)
    draw_points(ax, show_noise_x=True)
    # noise 라벨
    for i in NOISE_IDX:
        x, y = PTS[i]
        ax.annotate(f"idx {i} = -1", (x, y), textcoords="offset points",
                    xytext=(10, 12), fontsize=12, color=cv.INK,
                    fontweight="bold", family=cv.MONO, zorder=6)
    cv.fig_title(fig, "DBSCAN: core / border / noise    eps=0.25  min_samples=3")
    badge(fig, "NOISE")
    side_lines(fig, [
        ("state: NOISE", cv.INK, "bold"),
        ("", cv.INK, "normal"),
        ("noise idx 10 = (1.0,1.0)", cv.INK, "bold"),
        ("noise idx 11 = (4.0,0.0)", cv.INK, "bold"),
        ("", cv.INK, "normal"),
        ("-1: not in any", cv.INK, "bold"),
        ("     dense set", cv.INK, "bold"),
        ("NOT an error /", cv.MUTED, "normal"),
        ("    bad customer", cv.MUTED, "normal"),
    ])
    cv.fig_note(fig, 0.08, 0.045,
                "labels = [0,0,0,0,0, 1,1,1,1,1, -1,-1]", cv.MUTED, 12)
    cv.save(fig, OUT, "noise")


if __name__ == "__main__":
    render_core()
    render_border()
    render_noise()
