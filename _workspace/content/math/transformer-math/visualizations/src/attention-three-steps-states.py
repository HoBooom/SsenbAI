#!/usr/bin/env python3
"""attention-three-steps-states — attention 공식 한 줄이 세 단계 행렬 흐름임을 3상태로.

8.3 md 설계 메모: 프레임1 Q와 K^T 행렬곱으로 점수표 생성, 프레임2 점수표 각 행에
softmax를 적용해 확률표 생성, 프레임3 확률표와 V 행렬을 곱해 출력 행렬 생성.
본문 결속: §3 code 블록과 동일한 Q(2x2)·K(3x2)·V(3x2) — scores/√2 = [[0.707,0.707,0],
[0,0.707,0.707]], weights = [[0.401,0.401,0.198],[0.198,0.401,0.401]],
output = [[6.017,3.983],[3.983,6.017]] (실측 출력과 동일 수치).
상태:
  scores       : Q @ K^T / sqrt(d) -> 관련도 점수표(2x3)
  softmax      : 각 행 softmax -> 확률표(행 합 = 1)
  weighted-sum : 확률표 @ V -> 출력(2x2) 가중평균
3상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/attention-three-steps-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "attention-three-steps-states"
OUT.mkdir(parents=True, exist_ok=True)

Q = np.array([[1., 0.], [0., 1.]])
K = np.array([[1., 0.], [1., 1.], [0., 1.]])
V = np.array([[10., 0.], [5., 5.], [0., 10.]])
S = Q @ K.T / np.sqrt(Q.shape[1])
E = np.exp(S - S.max(axis=1, keepdims=True))
W = E / E.sum(axis=1, keepdims=True)
O = W @ V

CELL = 1.0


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
    ax.text(6.4, 6.72, main, ha="center", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.18, sub, ha="center", va="center", fontsize=15, color=MUTED)


def mat(ax, x0, y0, m, fmt="{:g}", face="#fff", edge=INK, lw=2.4, fs=14,
        tcol=INK, bold=True, s=CELL):
    rows = len(m)
    for r in range(rows):
        for c in range(len(m[0])):
            sq(ax, x0 + c * s, y0 + (rows - 1 - r) * s, fmt.format(m[r][c]),
               s=s, face=face, edge=edge, tcol=tcol, lw=lw, fs=fs, bold=bold)


def label(ax, x, y, text, color=MUTED, fs=14, bold=False):
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=color,
            fontweight="bold" if bold else "normal")


def op(ax, x, y, text, fs=20):
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold")


def render_scores():
    f, ax = base()
    title(ax, "step 1)   scores  =  Q @ K$^T$ / $\\sqrt{d}$",
          "every query x every key  ->  one relevance score per pair")
    yc = 2.6
    mat(ax, 1.3, yc + 0.5, Q, fs=16)
    label(ax, 2.3, yc - 0.05, "Q  (2 queries)", INK, 14, True)
    op(ax, 3.75, yc + 1.5, "@")
    mat(ax, 4.25, yc + 0.5, K.T, fs=16)
    label(ax, 5.75, yc - 0.05, "K$^T$  (3 keys)", INK, 14, True)
    op(ax, 8.0, yc + 1.5, "/ $\\sqrt{2}$  =")
    mat(ax, 9.1, yc + 0.5, S, fmt="{:.3f}", face=PRIMARY_FILL, edge=PRIMARY,
        fs=12, lw=2.8)
    label(ax, 10.6, yc - 0.05, "scores  (2 x 3)", PRIMARY, 14, True)
    label(ax, 6.4, 1.15, "score[i, j] = how well query i matches key j  (dot product = direction match)")
    f.savefig(OUT / "scores.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered scores.webp")


def render_softmax():
    f, ax = base()
    title(ax, "step 2)   weights  =  softmax(scores, per row)",
          "raw scores  ->  ratios that are positive and sum to 1 in each row")
    yc = 2.6
    mat(ax, 1.7, yc + 0.5, S, fmt="{:.3f}", face="#fff", edge=FAINT, fs=12,
        lw=1.8, tcol=MUTED, bold=False)
    label(ax, 3.2, yc - 0.05, "scores", MUTED, 14)
    ax.add_patch(FancyArrowPatch((5.1, yc + 1.5), (7.0, yc + 1.5),
                                 arrowstyle="-|>", mutation_scale=24,
                                 color=PRIMARY, lw=3.0, zorder=5))
    label(ax, 6.05, yc + 2.05, "softmax", PRIMARY, 15, True)
    mat(ax, 7.4, yc + 0.5, W, fmt="{:.3f}", face=PRIMARY_FILL, edge=PRIMARY,
        fs=12, lw=2.8)
    label(ax, 8.9, yc - 0.05, "attention weights", PRIMARY, 14, True)
    for r in range(2):
        label(ax, 11.05, yc + 0.5 + (1 - r) * CELL + CELL / 2,
              "sum = 1", ORANGE, 13, True)
    label(ax, 6.4, 1.15, "each row now reads:  'refer to tok1 40.1%, tok2 40.1%, tok3 19.8%'")
    f.savefig(OUT / "softmax.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered softmax.webp")


def render_weighted_sum():
    f, ax = base()
    title(ax, "step 3)   output  =  weights @ V",
          "mix the value vectors by the ratios  ->  weighted average")
    yc = 2.6
    mat(ax, 1.6, yc + 0.5, W, fmt="{:.3f}", face="#fff", edge=FAINT, fs=12,
        lw=1.8, tcol=MUTED, bold=False)
    label(ax, 3.1, yc - 0.05, "weights", MUTED, 14)
    op(ax, 5.05, yc + 1.5, "@")
    mat(ax, 5.55, yc, V, fmt="{:g}", fs=15)
    label(ax, 6.55, yc - 0.55, "V  (3 values)", INK, 14, True)
    op(ax, 8.15, yc + 1.5, "=")
    mat(ax, 8.75, yc + 0.5, O, fmt="{:.3f}", face=ORANGE_FILL, edge=ORANGE,
        fs=12, lw=2.8)
    label(ax, 9.75, yc - 0.05, "output  (2 x 2)", ORANGE, 14, True)
    label(ax, 6.4, 1.15,
          "output row 1 = 0.401 x [10,0] + 0.401 x [5,5] + 0.198 x [0,10] = [6.017, 3.983]")
    f.savefig(OUT / "weighted-sum.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered weighted-sum.webp")


if __name__ == "__main__":
    render_scores()
    render_softmax()
    render_weighted_sum()
