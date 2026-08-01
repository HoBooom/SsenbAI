#!/usr/bin/env python3
"""llm-causal-attention-states — LLM에서 순서·마스크·문맥 참조가 한 표에 있음을 3상태로.

8.6 md 설계 메모: 문장 토큰 행렬, causal mask attention heatmap, 대명사 토큰이 이전
명사를 참고하는 히트맵.
설계: 문장 "cat ate fish then it slept"(6토큰, §4 head viz와 동일 문장 — 챕터 내 결속).
점수는 설명용 고정값(자기 2, 인접 1, it->cat 4, slept->it 3), causal mask 후 softmax는
numpy 실계산(각 행 합 = 1).
상태:
  tokens  : 토큰 시퀀스 + 위치 번호 — LLM의 입력
  mask    : causal mask가 적용된 attention weight 히트맵(미래 = 0)
  pronoun : 같은 히트맵에서 'it' 행 강조 — it이 과거의 cat을 참고
3상태 공통 캔버스(bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/llm-causal-attention-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "llm-causal-attention-states"
OUT.mkdir(parents=True, exist_ok=True)

TOK = ["cat", "ate", "fish", "then", "it", "slept"]
N = len(TOK)

S = np.full((N, N), 0.0)
for i in range(N):
    S[i, i] = 2.0
    if i > 0:
        S[i, i - 1] = 1.0
S[4, 0] = 4.0   # it -> cat
S[5, 4] = 3.0   # slept -> it
M = S.copy()
for i in range(N):
    for j in range(N):
        if j > i:
            M[i, j] = -np.inf
E = np.exp(np.where(np.isinf(M), -1e30, M))
W = E / E.sum(axis=1, keepdims=True)

CMAP = mcolors.LinearSegmentedColormap.from_list("blues", ["#ffffff", PRIMARY])
CELL = 0.74
X0, Y0 = 4.35, 0.65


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
    ax.text(6.4, 6.85, main, ha="center", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.34, sub, ha="center", va="center", fontsize=14.5, color=MUTED)


def render_tokens():
    f, ax = base()
    title(ax, "an LLM input:  a sequence of tokens",
          '"cat ate fish then it slept" — each with an embedding + its position')
    bw = 1.55
    x0 = 1.35
    for i, t in enumerate(TOK):
        x = x0 + i * (bw + 0.13)
        ax.add_patch(Rectangle((x, 3.3), bw, 1.0, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.6, zorder=2,
                               joinstyle="miter"))
        ax.text(x + bw / 2, 3.8, t, ha="center", va="center", fontsize=16,
                color=INK, fontweight="bold", zorder=3)
        ax.text(x + bw / 2, 2.85, f"pos {i}", ha="center", va="center",
                fontsize=12.5, color=MUTED, fontweight="bold")
    ax.annotate("", xy=(11.55, 2.3), xytext=(1.35, 2.3),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0))
    ax.text(6.4, 1.95, "generation order (left to right)", ha="center",
            va="center", fontsize=12.5, color=MUTED)
    ax.text(6.4, 1.1, "the model predicts the NEXT token from everything before it",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "tokens.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered tokens.webp")


def heat(ax, hl_row=None):
    for j, t in enumerate(TOK):
        ax.text(X0 + j * CELL + CELL / 2, Y0 + N * CELL + 0.24, t, ha="center",
                va="center", fontsize=12, color=MUTED, fontweight="bold")
        ax.text(X0 - 0.26, Y0 + (N - 1 - j) * CELL + CELL / 2, TOK[j],
                ha="right", va="center", fontsize=12,
                color=(ORANGE if hl_row == j else MUTED), fontweight="bold")
    for i in range(N):
        for j in range(N):
            if j > i:
                sq(ax, X0 + j * CELL, Y0 + (N - 1 - i) * CELL, "", s=CELL,
                   face="#f2f2f2", edge=FAINT, lw=1.2)
            else:
                w = W[i, j]
                face = CMAP(min(w / 0.8, 1.0))
                tcol = "#ffffff" if w > 0.45 else (INK if w >= 0.12 else MUTED)
                sq(ax, X0 + j * CELL, Y0 + (N - 1 - i) * CELL, f"{w:.2f}",
                   s=CELL, face=face, edge=FAINT, tcol=tcol, lw=1.2, fs=10.5,
                   bold=(w >= 0.12))
    if hl_row is not None:
        ax.add_patch(Rectangle((X0, Y0 + (N - 1 - hl_row) * CELL),
                               N * CELL, CELL, facecolor="none",
                               edgecolor=ORANGE, linewidth=3.2, zorder=6,
                               joinstyle="miter"))


def render_mask():
    f, ax = base()
    title(ax, "causal attention weights  (gray = future = 0)",
          "each row: where that token may look — only itself and the past")
    heat(ax)
    ax.text(9.6, 3.3, "upper triangle is\nmasked out:\nno peeking at\nfuture tokens",
            ha="left", va="center", fontsize=13, color=MUTED)
    f.savefig(OUT / "mask.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered mask.webp")


def render_pronoun():
    f, ax = base()
    title(ax, 'the "it" row:  a pronoun finds its noun',
          '"it" attends back to "cat" with weight 0.82 — long-range context')
    heat(ax, hl_row=4)
    ax.text(9.6, 3.3, '"it" may only look left,\nand it picks "cat" —\nthis is context reading\ninside the formula',
            ha="left", va="center", fontsize=13, color=MUTED)
    f.savefig(OUT / "pronoun.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered pronoun.webp")


if __name__ == "__main__":
    print("it row:", np.round(W[4], 2))
    render_tokens()
    render_mask()
    render_pronoun()
