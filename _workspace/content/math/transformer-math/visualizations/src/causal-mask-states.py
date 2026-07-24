#!/usr/bin/env python3
"""causal-mask-states — causal masking이 attention 공식에 끼어드는 위치와 효과를 3상태로.

8.3 md 설계 메모: n x n attention score 행렬, 대각선 위 미래 칸이 마스크되는 모습,
softmax 후 미래 칸 확률이 0이 되는 모습.
설계: 토큰 4개(t1..t4), 점수 S=[[2,1,0,1],[1,2,1,0],[0,1,2,1],[1,0,1,2]](설명용 고정값).
마스크 후 softmax는 스크립트에서 numpy로 실계산(행 합 = 1).
상태:
  scores  : 마스크 전 4x4 점수 행렬 — 미래 칸에도 점수가 있음
  masked  : 대각선 위(j > i) 칸을 -inf 로 덮음
  softmax : softmax 후 미래 칸 확률이 정확히 0 — 각 행 합은 여전히 1
3상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/causal-mask-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "causal-mask-states"
OUT.mkdir(parents=True, exist_ok=True)

S = np.array([[2., 1., 0., 1.],
              [1., 2., 1., 0.],
              [0., 1., 2., 1.],
              [1., 0., 1., 2.]])
M = S.copy()
for i in range(4):
    for j in range(4):
        if j > i:
            M[i, j] = -np.inf
E = np.exp(M - np.nanmax(np.where(np.isinf(M), np.nan, M), axis=1, keepdims=True))
E[np.isinf(M)] = 0.0
W = E / E.sum(axis=1, keepdims=True)

CELL = 1.02
X0, Y0 = 4.35, 1.05  # grid lower-left
TOK = ["t1", "t2", "t3", "t4"]


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def title(ax, main, sub):
    ax.text(6.4, 6.78, main, ha="center", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.26, sub, ha="center", va="center", fontsize=14.5, color=MUTED)


def axes_labels(ax):
    for i, t in enumerate(TOK):
        ax.text(X0 + i * CELL + CELL / 2, Y0 + 4 * CELL + 0.3, t, ha="center",
                va="center", fontsize=14, color=MUTED, fontweight="bold")
        ax.text(X0 - 0.35, Y0 + (3 - i) * CELL + CELL / 2, t, ha="right",
                va="center", fontsize=14, color=MUTED, fontweight="bold")
    ax.text(X0 + 2 * CELL, Y0 + 4 * CELL + 0.78, "key (attended to)",
            ha="center", va="center", fontsize=13, color=MUTED)
    ax.text(X0 - 1.15, Y0 + 2 * CELL, "query\n(from)", ha="center", va="center",
            fontsize=13, color=MUTED)


def cell(ax, i, j, txt, face, edge, tcol, lw=2.2, fs=15, bold=True):
    sq(ax, X0 + j * CELL, Y0 + (3 - i) * CELL, txt, s=CELL, face=face,
       edge=edge, tcol=tcol, lw=lw, fs=fs, bold=bold)


def render_scores():
    f, ax = base()
    title(ax, "1)  raw scores  Q K$^T$  (4 tokens)",
          "every cell has a score — including future positions")
    axes_labels(ax)
    for i in range(4):
        for j in range(4):
            cell(ax, i, j, f"{S[i, j]:g}", "#fff", INK, INK)
    ax.text(9.6, 3.4, "row i = token i's\nscores over all keys", ha="left",
            va="center", fontsize=13.5, color=MUTED)
    f.savefig(OUT / "scores.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered scores.webp")


def render_masked():
    f, ax = base()
    title(ax, "2)  mask the future:  cells with  j > i  ->  $-\\infty$",
          "applied to the scores right BEFORE softmax")
    axes_labels(ax)
    for i in range(4):
        for j in range(4):
            if j > i:
                cell(ax, i, j, "$-\\infty$", "#efefef", MUTED, MUTED, lw=2.0, fs=14)
            else:
                cell(ax, i, j, f"{S[i, j]:g}", "#fff", INK, INK)
    ax.text(9.6, 3.4, "gray = future tokens\n(not generated yet)", ha="left",
            va="center", fontsize=13.5, color=MUTED)
    f.savefig(OUT / "masked.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered masked.webp")


def render_softmax():
    f, ax = base()
    title(ax, "3)  after softmax:  future weights are exactly 0",
          "$e^{-\\infty} = 0$  ->  each token sees only itself and the past")
    axes_labels(ax)
    for i in range(4):
        for j in range(4):
            if j > i:
                cell(ax, i, j, "0", "#f6f6f6", FAINT, MUTED, lw=1.8, fs=14,
                     bold=False)
            else:
                cell(ax, i, j, f"{W[i, j]:.2f}", PRIMARY_FILL, PRIMARY, INK,
                     lw=2.4, fs=13.5)
    for i in range(4):
        ax.text(X0 + 4 * CELL + 0.35, Y0 + (3 - i) * CELL + CELL / 2,
                "sum = 1", ha="left", va="center", fontsize=12.5, color=ORANGE,
                fontweight="bold")
    f.savefig(OUT / "softmax.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered softmax.webp")


if __name__ == "__main__":
    render_scores()
    render_masked()
    render_softmax()
