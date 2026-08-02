#!/usr/bin/env python3
"""responsibility-vs-density — 12.3 GMM 책임(responsibility)과 전체 밀도의 분리.

난점: 학습자는 "책임이 높으면 그 데이터는 정상 범위 안"이라 착각한다. 분포에서
      멀리 떨어진 점도 어느 한 성분에 책임이 몰릴 수 있어(둘 다 거의 0이지만 비율은
      한쪽으로) 책임=in-distribution 이 아님을 못 본다.
표현: x축을 공유하는 두 패널 — 위: max responsibility, 아래: total mixture density.
      means[-1,1] var1 weights[0.5,0.5] 두 가우시안으로 in-range/boundary/far-out 세
      위치를 표시한다. far-out은 책임은 높지만 밀도는 매우 낮음을 대비. 상태 3종.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.mixture.GaussianMixture.html
"""
import sys
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/responsibility-vs-density")

MU = np.array([-1.0, 1.0])
VAR = np.array([1.0, 1.0])
WT = np.array([0.5, 0.5])

STATES = {
    "in-range": 1.0,
    "boundary": 0.0,
    "far-out": 8.0,
}
NOTE = {
    "in-range": ("typical point: high resp", "and solid density agree"),
    "boundary": ("boundary point: resp ~0.5,", "density still solid"),
    "far-out": ("high responsibility", "!= in-distribution"),
}


def gauss(x, mu, var):
    return np.exp(-0.5 * (x - mu) ** 2 / var) / np.sqrt(2 * np.pi * var)


def total_density(x):
    return WT[0] * gauss(x, MU[0], VAR[0]) + WT[1] * gauss(x, MU[1], VAR[1])


def max_resp(x):
    d0 = WT[0] * gauss(x, MU[0], VAR[0])
    d1 = WT[1] * gauss(x, MU[1], VAR[1])
    s = d0 + d1
    return np.maximum(d0, d1) / s


def render(state):
    xsel = STATES[state]
    mr = float(max_resp(np.array([xsel]))[0])
    td = float(total_density(np.array([xsel]))[0])

    fig = cv.plt.figure(figsize=(cv.W, cv.H), dpi=cv.DPI)
    fig.patch.set_facecolor(cv.CANVAS)

    xs = np.linspace(-4, 10, 700)

    # ---- 상단: max responsibility
    axt = fig.add_axes((0.155, 0.55, 0.52, 0.30))
    # ---- 하단: total mixture density (x축 공유)
    axb = fig.add_axes((0.155, 0.15, 0.52, 0.30), sharex=axt)

    for ax in (axt, axb):
        ax.set_facecolor(cv.CANVAS)
        for s in ax.spines.values():
            s.set_edgecolor(cv.INK)
            s.set_linewidth(2.0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(colors=cv.INK, labelsize=11, width=1.6)
        ax.axvline(xsel, color=cv.INK, lw=2.4, alpha=0.30, zorder=2)

    axt.plot(xs, max_resp(xs), color=cv.PRIMARY, lw=3.0, zorder=4)
    axt.plot([xsel], [mr], marker="o", ms=11, mfc=cv.PRIMARY, mec=cv.INK,
             mew=2.0, zorder=6)
    axt.set_ylim(0.45, 1.03)
    axt.set_yticks([0.5, 0.75, 1.0])
    axt.set_ylabel("max\nresp.", fontsize=12, color=cv.PRIMARY,
                   fontweight="bold", rotation=0, ha="right", va="center", labelpad=10)
    cv.plt.setp(axt.get_xticklabels(), visible=False)

    axb.plot(xs, total_density(xs), color=cv.ORANGE, lw=3.0, zorder=4)
    axb.plot([xsel], [td], marker="o", ms=11, mfc=cv.ORANGE, mec=cv.INK,
             mew=2.0, zorder=6)
    axb.set_ylim(0, 0.26)
    axb.set_yticks([0.0, 0.1, 0.2])
    axb.set_ylabel("total\ndensity", fontsize=12, color=cv.ORANGE,
                   fontweight="bold", rotation=0, ha="right", va="center", labelpad=10)
    axb.set_xlim(-4, 10)
    axb.set_xlabel("x", fontsize=13, color=cv.INK, fontweight="bold")

    # 위치 라벨
    for ax in (axt, axb):
        ax.text(xsel, ax.get_ylim()[1], f" x={xsel:g}", ha="left", va="top",
                fontsize=11, color=cv.INK, fontweight="bold", family=cv.MONO)

    cv.fig_title(fig, f"responsibility vs density   ({state})")

    # ---- 오른쪽 수치 카드
    rx = 0.72
    fig.text(rx, 0.80, "at this x", ha="left", va="center", fontsize=13,
             color=cv.INK, fontweight="bold", family=cv.SANS)
    fig.add_artist(cv.Rectangle((rx, 0.58), 0.235, 0.16, transform=fig.transFigure,
                                facecolor=cv.PRIMARY_FILL, edgecolor=cv.PRIMARY,
                                lw=2.4, joinstyle="miter"))
    fig.text(rx + 0.015, 0.70, "max responsibility", ha="left", va="center",
             fontsize=11.5, color=cv.PRIMARY, fontweight="bold", family=cv.MONO)
    fig.text(rx + 0.015, 0.635, f"{mr:.3f}", ha="left", va="center",
             fontsize=20, color=cv.PRIMARY, fontweight="bold", family=cv.MONO)

    fig.add_artist(cv.Rectangle((rx, 0.38), 0.235, 0.16, transform=fig.transFigure,
                                facecolor=cv.ORANGE_FILL, edgecolor=cv.ORANGE,
                                lw=2.4, joinstyle="miter"))
    fig.text(rx + 0.015, 0.50, "total density", ha="left", va="center",
             fontsize=11.5, color=cv.ORANGE, fontweight="bold", family=cv.MONO)
    fig.text(rx + 0.015, 0.435, f"{td:.3f}", ha="left", va="center",
             fontsize=20, color=cv.ORANGE, fontweight="bold", family=cv.MONO)

    # 노트
    note_col = cv.INK if state == "far-out" else cv.MUTED
    l1, l2 = NOTE[state]
    fig.text(rx, 0.24, l1, ha="left", va="center", fontsize=12.5,
             color=note_col, fontweight="bold", family=cv.MONO)
    fig.text(rx, 0.195, l2, ha="left", va="center", fontsize=12.5,
             color=note_col, fontweight="bold", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("in-range", "boundary", "far-out"):
    render(st)
