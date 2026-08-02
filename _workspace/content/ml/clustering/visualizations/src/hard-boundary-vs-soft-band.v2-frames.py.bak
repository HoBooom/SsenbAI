#!/usr/bin/env python3
"""hard-boundary-vs-soft-band — 12.3 GMM 하드 경계 vs 소프트 책임(responsibility) 밴드.

난점: 학습자는 GMM을 "경계선 하나로 자르는" k-means 식 하드 배정으로 오해한다.
      경계 근처(x=2)에서 두 성분의 책임이 0.5/0.5로 갈리는 '애매 구간'을 못 본다.
표현: 두 1D 가우시안 밀도 곡선(성분0=파랑 mean0, 성분1=주황 mean4) 위에 x=2의
      얇은 하드 경계선을 겹치고, 선택된 x의 책임을 파랑/주황 누적 막대로 나란히 보여
      "경계는 한 줄이지만 책임은 연속 밴드"임을 대비한다. 상태 x1/x2/x3로 이동.
출처: https://scikit-learn.org/stable/modules/mixture.html
"""
import sys
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/hard-boundary-vs-soft-band")

# 공유 모델: 두 1D 가우시안 means[0,4] var[1.44,1.44] weights[0.5,0.5]
MU = np.array([0.0, 4.0])
VAR = np.array([1.44, 1.44])
W = np.array([0.5, 0.5])

# 명세가 준 행-정규화 책임 값(하드코딩 검증용)
RESP = {
    1: (0.941, 0.059),
    2: (0.500, 0.500),
    3: (0.059, 0.941),
}
SAMPLES = [-1, 0, 1, 2, 3, 4, 5]


def gauss(x, mu, var):
    return np.exp(-0.5 * (x - mu) ** 2 / var) / np.sqrt(2 * np.pi * var)


def render(state):
    xsel = {"x1": 1, "x2": 2, "x3": 3}[state]
    r0, r1 = RESP[xsel]

    fig = cv.plt.figure(figsize=(cv.W, cv.H), dpi=cv.DPI)
    fig.patch.set_facecolor(cv.CANVAS)

    # ---- 메인 밀도 곡선 축
    ax = fig.add_axes((0.075, 0.13, 0.60, 0.66))
    ax.set_facecolor(cv.CANVAS)
    for s in ax.spines.values():
        s.set_edgecolor(cv.INK)
        s.set_linewidth(2.0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=cv.INK, labelsize=12, width=1.6)

    xs = np.linspace(-3, 7, 500)
    y0 = gauss(xs, MU[0], VAR[0])
    y1 = gauss(xs, MU[1], VAR[1])
    ax.fill_between(xs, 0, y0, color=cv.PRIMARY_FILL, zorder=1)
    ax.fill_between(xs, 0, y1, color=cv.ORANGE_FILL, zorder=1)
    ax.plot(xs, y0, color=cv.PRIMARY, lw=3.0, zorder=3)
    ax.plot(xs, y1, color=cv.ORANGE, lw=3.0, zorder=3)

    ax.text(0.0, gauss(0.0, 0, VAR[0]) + 0.012, "component0", color=cv.PRIMARY,
            ha="center", va="bottom", fontsize=12.5, fontweight="bold", family=cv.MONO)
    ax.text(4.0, gauss(4.0, 4, VAR[1]) + 0.012, "component1", color=cv.ORANGE,
            ha="center", va="bottom", fontsize=12.5, fontweight="bold", family=cv.MONO)

    # 하드 경계 x=2 (얇은 INK 수직선)
    ax.axvline(2.0, color=cv.INK, lw=1.4, ls=(0, (5, 3)), zorder=4)
    ax.text(2.0, 0.36, "hard boundary\nx = 2", color=cv.INK, ha="center", va="bottom",
            fontsize=11.5, fontweight="bold", family=cv.MONO)

    # 7개 표본점 x축 표시
    for sx in SAMPLES:
        sel = (sx == xsel)
        ax.plot([sx], [0.0], marker="s", ms=13 if sel else 8,
                mfc=cv.INK if sel else cv.CANVAS, mec=cv.INK,
                mew=2.2, zorder=6, clip_on=False)
        ax.text(sx, -0.028, f"{sx}", color=cv.INK if sel else cv.MUTED,
                ha="center", va="top", fontsize=11.5,
                fontweight="bold" if sel else "normal", family=cv.MONO)

    # 선택 x 강조 수직 마커
    ax.axvline(xsel, color=cv.INK, lw=2.6, alpha=0.28, zorder=2)

    ax.set_xlim(-3, 7)
    ax.set_ylim(0, 0.42)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.set_xlabel("x", fontsize=13, color=cv.INK, fontweight="bold")

    # ---- 누적 책임 막대 축
    bx = fig.add_axes((0.80, 0.17, 0.11, 0.52))
    bx.set_facecolor(cv.CANVAS)
    bx.add_patch(cv.Rectangle((0, 0), 1, r0, facecolor=cv.PRIMARY_FILL,
                              edgecolor=cv.PRIMARY, lw=2.6, joinstyle="miter"))
    bx.add_patch(cv.Rectangle((0, r0), 1, r1, facecolor=cv.ORANGE_FILL,
                              edgecolor=cv.ORANGE, lw=2.6, joinstyle="miter"))
    bx.text(0.5, r0 / 2, f"{r0:.3f}", ha="center", va="center", fontsize=13,
            color=cv.PRIMARY, fontweight="bold", family=cv.MONO)
    bx.text(0.5, r0 + r1 / 2, f"{r1:.3f}", ha="center", va="center", fontsize=13,
            color=cv.ORANGE, fontweight="bold", family=cv.MONO)
    bx.set_xlim(0, 1)
    bx.set_ylim(0, 1)
    bx.set_xticks([])
    bx.set_yticks([])
    for s in bx.spines.values():
        s.set_edgecolor(cv.INK)
        s.set_linewidth(2.0)
    bx.set_title("responsibility", fontsize=12.5, color=cv.INK, fontweight="bold",
                 family=cv.MONO, pad=8)
    bx.text(0.5, -0.10, f"[{r0:.3f}, {r1:.3f}]", ha="center", va="top",
            fontsize=12.5, color=cv.INK, fontweight="bold", family=cv.MONO,
            transform=bx.transAxes)

    # ---- 타이틀 / 노트
    cv.fig_title(fig, f"hard boundary vs soft responsibility band   (x = {xsel})")
    if state == "x2":
        cv.fig_note(fig, 0.075, 0.055,
                    "ambiguous: neither component is certain", color=cv.INK, size=14)
    else:
        cv.fig_note(fig, 0.075, 0.055,
                    "the boundary is one line, but responsibility is a smooth band",
                    color=cv.MUTED, size=13)
    cv.fig_note(fig, 0.80, 0.86,
                "blue = component0\norange = component1", color=cv.MUTED, size=11)

    cv.save(fig, OUT, state)


for st in ("x1", "x2", "x3"):
    render(st)
