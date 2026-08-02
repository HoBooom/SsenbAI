#!/usr/bin/env python3
"""likelihood-complexity-review — 12.3 GMM 성분 수 K 선택의 정성적 트레이드오프.

난점: 학습자는 log-likelihood가 K에 따라 계속 오른다는 이유로 K를 키우려 하고,
      AIC/BIC의 U자 최소점과 '작은 유효 support' 경고를 균형 있게 못 읽는다.
      또 BIC 최소만으로 실행 가능한 프로파일이 자동 생성된다고 오해한다.
표현: K=1..5 축 위에 4개의 도식 곡선(log-likelihood 단조상승 / AIC U자 / BIC U자 /
      minimum effective support 단조하강)을 벤치마크 수치 없이 정성적으로만 그린다.
      선택된 K를 수직 가이드로 표시하고 트레이드오프 메모를 ASCII로 붙인다.
      상태 k2/k3/k4.
출처: https://scikit-learn.org/stable/modules/mixture.html#model-selection
"""
import sys
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/likelihood-complexity-review")

K = np.array([1, 2, 3, 4, 5])
# 정성적(도식) 곡선 — 벤치마크 수치 아님, 0..1 임의 단위
LOGLIK = np.array([0.18, 0.55, 0.75, 0.87, 0.93])   # 단조 상승, higher better
AIC = np.array([0.82, 0.52, 0.36, 0.47, 0.66])       # U자, 최소 K=3, lower better
BIC = np.array([0.68, 0.42, 0.50, 0.66, 0.80])       # U자, 최소 K=2, lower better
SUPPORT = np.array([0.95, 0.72, 0.52, 0.36, 0.24])   # 단조 하강, watch small support

MEMO = {
    2: ["K=2 : simplest split", "high support, may underfit structure"],
    3: ["K=3 : AIC minimum here", "balanced fit vs complexity"],
    4: ["K=4 : richer fit", "support shrinks, overfit risk rises"],
}


def render(state):
    ksel = {"k2": 2, "k3": 3, "k4": 4}[state]

    fig = cv.plt.figure(figsize=(cv.W, cv.H), dpi=cv.DPI)
    fig.patch.set_facecolor(cv.CANVAS)
    ax = fig.add_axes((0.065, 0.20, 0.55, 0.62))
    ax.set_facecolor(cv.CANVAS)
    for s in ax.spines.values():
        s.set_edgecolor(cv.INK)
        s.set_linewidth(2.0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    kk = np.linspace(1, 5, 200)

    def smooth(y):
        return np.interp(kk, K, y)

    # 선택 K 수직 가이드
    ax.axvline(ksel, color=cv.INK, lw=2.4, alpha=0.30, zorder=1)

    ax.plot(kk, smooth(LOGLIK), color=cv.PRIMARY, lw=3.0, zorder=4)
    ax.plot(kk, smooth(AIC), color=cv.ORANGE, lw=3.0, ls="--", zorder=4)
    ax.plot(kk, smooth(BIC), color=cv.INK, lw=3.0, ls="-.", zorder=4)
    ax.plot(kk, smooth(SUPPORT), color=cv.MUTED, lw=3.0, ls=":", zorder=4)

    ax.set_xlim(1, 5)
    ax.set_ylim(0, 1.05)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_yticks([])
    ax.tick_params(colors=cv.INK, labelsize=13, width=1.6)
    ax.set_xlabel("K  (number of components)", fontsize=13, color=cv.INK,
                  fontweight="bold")
    ax.text(0.01, 1.02, "qualitative only  ( no benchmark numbers )",
            transform=ax.transAxes, ha="left", va="bottom", fontsize=11,
            color=cv.MUTED, fontweight="bold", family=cv.MONO)

    cv.fig_title(fig, f"choosing K: likelihood vs complexity   (K = {ksel})")

    # ---- 오른쪽 범례 패널(색 = 곡선, 방향 표기)
    lx = 0.645
    fig.text(lx, 0.80, "curves (direction)", ha="left", va="center", fontsize=13,
             color=cv.INK, fontweight="bold", family=cv.SANS)
    legend = [
        (0.735, cv.PRIMARY, "-", "log-likelihood : higher better"),
        (0.675, cv.ORANGE, "--", "AIC : lower better"),
        (0.615, cv.INK, "-.", "BIC : lower better"),
        (0.555, cv.MUTED, ":", "min support : watch small"),
    ]
    for y, col, ls, txt in legend:
        ln = cv.plt.Line2D([lx, lx + 0.045], [y, y], color=col, lw=3.0, ls=ls,
                           transform=fig.transFigure)
        fig.add_artist(ln)
        fig.text(lx + 0.058, y, txt, ha="left", va="center", fontsize=11.5,
                 color=col, fontweight="bold", family=cv.MONO)

    # ---- 트레이드오프 메모
    memo = MEMO[ksel]
    fig.text(lx, 0.46, memo[0], ha="left", va="center", fontsize=13,
             color=cv.INK, fontweight="bold", family=cv.MONO)
    fig.text(lx, 0.405, memo[1], ha="left", va="center", fontsize=11.5,
             color=cv.MUTED, fontweight="bold", family=cv.MONO)

    # ---- BIC 최소 경고
    fig.add_artist(cv.Rectangle((lx, 0.10), 0.325, 0.20, transform=fig.transFigure,
                                facecolor=cv.ORANGE_FILL, edgecolor=cv.ORANGE,
                                lw=2.4, joinstyle="miter"))
    fig.text(lx + 0.015, 0.245, "caution", ha="left", va="center", fontsize=12,
             color=cv.ORANGE, fontweight="bold", family=cv.SANS)
    fig.text(lx + 0.015, 0.185, "BIC min alone does NOT", ha="left", va="center",
             fontsize=11.5, color=cv.INK, fontweight="bold", family=cv.MONO)
    fig.text(lx + 0.015, 0.145, "auto-create an", ha="left", va="center",
             fontsize=11.5, color=cv.INK, fontweight="bold", family=cv.MONO)
    fig.text(lx + 0.015, 0.115, "action-ready profile", ha="left", va="center",
             fontsize=11.5, color=cv.INK, fontweight="bold", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("k2", "k3", "k4"):
    render(st)
