#!/usr/bin/env python3
"""covariance-four-shapes — 12.3 GMM 공분산 유형 4종의 등밀도 타원 형태.

난점: covariance_type(full/tied/diag/spherical)이 성분 모양·자유 파라미터 수·필요
      데이터량을 어떻게 바꾸는지 감이 없다. 유연할수록 데이터가 더 든다는 균형을 놓친다.
표현: 상태마다 한 패널에 같은 중심의 2-sigma 등밀도 타원 하나를 고정 Sigma의
      고유분해(각도 + 2*sqrt(eigenvalue))로 그리고, 행렬 구조와 자유 파라미터 수를
      ASCII로 병기한다. 상태 full/tied/diag/spherical.
출처: https://scikit-learn.org/stable/modules/generated/sklearn.mixture.GaussianMixture.html
"""
import sys
from pathlib import Path

import numpy as np

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/covariance-four-shapes")

CENTER = (0.0, 0.0)
N_SIGMA = 2.0

SIGMAS = {
    "full": np.array([[1.0, 0.6], [0.6, 0.6]]),
    "tied": np.array([[1.0, 0.6], [0.6, 0.6]]),
    "diag": np.array([[1.0, 0.0], [0.0, 0.4]]),
    "spherical": np.array([[0.6, 0.0], [0.0, 0.6]]),
}

STRUCTURE = {
    "full": ["Sigma = [[ a , b ],", "         [ b , c ]]",
             "per-component full matrix", "free params: 3 per component"],
    "tied": ["Sigma = [[ a , b ],", "         [ b , c ]]",
             "all components share one Sigma", "free params: 3 shared by all"],
    "diag": ["Sigma = [[ a , 0 ],", "         [ 0 , c ]]",
             "off-diagonal = 0", "free params: 2 per component"],
    "spherical": ["Sigma = [[ s , 0 ],", "         [ 0 , s ]]",
                  "single variance per component", "free params: 1 per component"],
}


def render(state):
    sigma = SIGMAS[state]
    evals, evecs = np.linalg.eigh(sigma)
    # 가장 큰 고유값을 장축으로
    order = np.argsort(evals)[::-1]
    evals = evals[order]
    evecs = evecs[:, order]
    angle = np.degrees(np.arctan2(evecs[1, 0], evecs[0, 0]))
    # 2-sigma 반축 = N_SIGMA*sqrt(eig) -> Ellipse full width = 2*반축
    width = 2 * N_SIGMA * np.sqrt(evals[0])
    height = 2 * N_SIGMA * np.sqrt(evals[1])

    fig, ax = cv.scatter_fig(rect=(0.07, 0.10, 0.46, 0.74), equal=True)

    fill = cv.PRIMARY_FILL
    edge = cv.PRIMARY
    ell = cv.Ellipse(CENTER, width, height, angle=angle, facecolor=fill,
                     edgecolor=edge, lw=3.2, zorder=3, joinstyle="round")
    ax.add_patch(ell)
    ax.plot([CENTER[0]], [CENTER[1]], marker="+", ms=16, mew=2.6, color=cv.INK, zorder=5)

    # 축 눈금선(기준 격자)
    ax.axhline(0, color=cv.FAINT, lw=1.2, zorder=1)
    ax.axvline(0, color=cv.FAINT, lw=1.2, zorder=1)

    lim = 3.6
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_xticks([-3, -2, -1, 0, 1, 2, 3])
    ax.set_yticks([-3, -2, -1, 0, 1, 2, 3])
    ax.tick_params(labelsize=11)
    ax.text(0.02, 0.965, "2-sigma iso-density ellipse", transform=ax.transAxes,
            ha="left", va="top", fontsize=11.5, color=cv.MUTED, fontweight="bold",
            family=cv.MONO)

    cv.fig_title(fig, f"covariance_type = {state}")

    # 오른쪽 ASCII 구조 카드
    lines = STRUCTURE[state]
    tx = 0.60
    fig.text(tx, 0.78, "matrix structure", ha="left", va="center", fontsize=13.5,
             color=cv.INK, fontweight="bold", family=cv.SANS)
    fig.text(tx, 0.685, lines[0], ha="left", va="center", fontsize=15,
             color=cv.INK, fontweight="bold", family=cv.MONO)
    fig.text(tx, 0.625, lines[1], ha="left", va="center", fontsize=15,
             color=cv.INK, fontweight="bold", family=cv.MONO)
    fig.text(tx, 0.52, lines[2], ha="left", va="center", fontsize=13.5,
             color=cv.PRIMARY, fontweight="bold", family=cv.MONO)
    fig.text(tx, 0.44, lines[3], ha="left", va="center", fontsize=13.5,
             color=cv.ORANGE, fontweight="bold", family=cv.MONO)

    # 실제 Sigma 수치
    s = sigma
    fig.text(tx, 0.31, "this Sigma:", ha="left", va="center", fontsize=12,
             color=cv.MUTED, fontweight="bold", family=cv.SANS)
    fig.text(tx, 0.245, f"[[{s[0,0]:.1f}, {s[0,1]:.1f}], [{s[1,0]:.1f}, {s[1,1]:.1f}]]",
             ha="left", va="center", fontsize=13, color=cv.INK, fontweight="bold",
             family=cv.MONO)

    cv.fig_note(fig, 0.60, 0.15,
                "more flexible shape =>", color=cv.MUTED, size=12.5)
    cv.fig_note(fig, 0.60, 0.095,
                "more parameters + more data needed", color=cv.MUTED, size=12.5)

    cv.save(fig, OUT, state)


for st in ("full", "tied", "diag", "spherical"):
    render(st)
