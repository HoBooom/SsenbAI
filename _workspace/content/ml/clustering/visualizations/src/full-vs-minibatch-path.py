#!/usr/bin/env python3
"""full-vs-minibatch-path — 전체평균 갱신 vs 미니배치 갱신의 중심 이동 경로.

난점: 학습자는 MiniBatchKMeans가 "같은 목적함수를 근사"하되 매 스텝 부분표본으로
      중심을 갱신해 경로가 흔들리고 전체평균 경로와 정확히 일치하지 않을 수 있다는
      점을 감각하지 못한다. 결과만 보면 둘이 같아 보인다.
표현: 같은 축에 FULL 경로(실선+X)와 MB 경로(점선+사각형)를 겹쳐 그리고, step1..3로
      한 번에 한 이동씩 공개한다. MB는 흔들리며 FULL 최종점과 정확히 같지 않다.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.MiniBatchKMeans.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/full-vs-minibatch-path")

# 고정 author 점구름(배경 참고용)
CLOUD = [[2.0, 2.4], [2.6, 1.8], [3.1, 2.9], [1.7, 3.0], [2.9, 2.2],
         [5.4, 5.8], [6.1, 6.3], [5.8, 5.2], [6.4, 6.0], [5.1, 6.1],
         [4.0, 4.2], [4.6, 3.6], [3.6, 4.8], [4.8, 4.9], [4.2, 3.9]]

# 고정 중심 이동 경로(4점) — 같은 시작점, MB는 흔들리며 FULL과 정확히 불일치
FULL_PATH = [(1.5, 1.5), (2.6, 2.7), (3.6, 3.7), (4.30, 4.30)]
MB_PATH = [(1.5, 1.5), (2.9, 2.2), (3.2, 4.1), (4.05, 4.55)]

XLIM = (0.0, 8.0)
YLIM = (0.0, 8.0)


def base_axes():
    fig, ax = cv.scatter_fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xticks([0, 2, 4, 6, 8])
    ax.set_yticks([0, 2, 4, 6, 8])
    return fig, ax


def render(state):
    fig, ax = base_axes()
    # 배경 점구름
    xs = [p[0] for p in CLOUD]
    ys = [p[1] for p in CLOUD]
    ax.scatter(xs, ys, s=90, facecolor=cv.FAINT, edgecolor=cv.MUTED,
               linewidths=1.2, zorder=2)

    nseg = {"step1": 1, "step2": 2, "step3": 3}[state]
    full = FULL_PATH[:nseg + 1]
    mb = MB_PATH[:nseg + 1]

    # FULL: 실선 + X 마커
    ax.plot([p[0] for p in full], [p[1] for p in full], color=cv.PRIMARY,
            lw=2.8, ls="-", zorder=4)
    ax.scatter([p[0] for p in full], [p[1] for p in full], marker="X", s=240,
               color=cv.PRIMARY, edgecolor=cv.CANVAS, linewidths=1.2, zorder=6)
    # MB: 점선 + 사각형 마커
    ax.plot([p[0] for p in mb], [p[1] for p in mb], color=cv.ORANGE,
            lw=2.8, ls="--", zorder=4)
    ax.scatter([p[0] for p in mb], [p[1] for p in mb], marker="s", s=170,
               facecolor=cv.CANVAS, edgecolor=cv.ORANGE, linewidths=2.6, zorder=6)

    # 범례 라벨(최근 위치 옆)
    ax.text(full[-1][0] + 0.2, full[-1][1] - 0.35, "FULL", ha="left", va="center",
            fontsize=12, color=cv.PRIMARY, fontweight="bold", zorder=8)
    ax.text(mb[-1][0] - 0.2, mb[-1][1] + 0.35, "MB", ha="right", va="center",
            fontsize=12, color=cv.ORANGE, fontweight="bold", zorder=8)

    cv.fig_title(fig, "Center path: full mean vs mini-batch update")
    cv.fig_note(fig, 0.10, 0.045,
                "mini-batch approximates the same objective; "
                "path differs, need not equal full mean",
                color=cv.INK, size=12.5)
    cv.save(fig, OUT, state)


for st in ("step1", "step2", "step3"):
    render(st)
