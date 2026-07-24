#!/usr/bin/env python3
"""head-loop-vs-parallel-states — 수학의 head 나열 표기와 코드의 병렬 텐서 연산을 2상태로.

8.4 md 설계 메모: 프레임1 head_1부터 head_h까지 줄줄이 계산하는 수학식 도식,
프레임2 heads 축이 있는 4D 텐서에서 모든 head의 행렬곱이 동시에 처리되는 도식 —
Concat 표기와 reshape 구현이 같은 연산임을 연결.
상태:
  math-loop : head_r = Attention(QW_r, KW_r, VW_r) 을 하나씩 나열 -> Concat -> W^O
  parallel  : (batch, heads, seq, d_head) 4D 텐서 한 번의 배치 행렬곱
2상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/head-loop-vs-parallel-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "head-loop-vs-parallel-states"
OUT.mkdir(parents=True, exist_ok=True)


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


def box(ax, x, y, w, h, text, edge=INK, face="#fff", tcol=INK, fs=15, lw=2.4):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold", zorder=3)


def render_math_loop():
    f, ax = base()
    title(ax, "math notation:  heads written one by one",
          "$\\mathrm{head}_r = \\mathrm{Attention}(QW_r^Q,\\; KW_r^K,\\; VW_r^V)$")
    rows = ["$\\mathrm{head}_1 = \\mathrm{Attention}(QW_1^Q, KW_1^K, VW_1^V)$",
            "$\\mathrm{head}_2 = \\mathrm{Attention}(QW_2^Q, KW_2^K, VW_2^V)$",
            "$\\cdots$",
            "$\\mathrm{head}_h = \\mathrm{Attention}(QW_h^Q, KW_h^K, VW_h^V)$"]
    y = 5.15
    for i, r in enumerate(rows):
        box(ax, 2.6, y - 0.85, 5.9, 0.85, r, edge=MUTED, tcol=INK, fs=14, lw=2.0)
        if i < len(rows) - 1:
            ax.add_patch(FancyArrowPatch((5.55, y - 0.9), (5.55, y - 1.18),
                                         arrowstyle="-|>", mutation_scale=13,
                                         color=MUTED, lw=1.8, zorder=5))
        y -= 1.03
    ax.add_patch(FancyArrowPatch((8.55, 3.6), (9.35, 3.6), arrowstyle="-|>",
                                 mutation_scale=18, color=PRIMARY, lw=2.6,
                                 zorder=5))
    box(ax, 9.45, 3.0, 2.75, 1.2, "$\\mathrm{Concat}(\\cdot)\\,W^O$",
        edge=PRIMARY, face=PRIMARY_FILL, fs=15, lw=2.6)
    ax.text(6.4, 0.75, "reads like a loop:  compute head 1, then head 2, ... then join",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "math-loop.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered math-loop.webp")


def render_parallel():
    f, ax = base()
    title(ax, "code:  one 4D tensor, all heads at once",
          "Q, K, V : (batch, heads, seq, d_head)   —   no Python loop over heads")
    # stacked panels = heads axis
    for i in range(3, -1, -1):
        off = i * 0.28
        edge = PRIMARY if i == 0 else FAINT
        lw = 2.8 if i == 0 else 1.6
        ax.add_patch(Rectangle((2.2 + off, 2.4 + off), 3.3, 2.1,
                               facecolor="#fff" if i else PRIMARY_FILL,
                               edgecolor=edge, linewidth=lw, zorder=2 + (3 - i),
                               joinstyle="miter"))
    ax.text(3.85, 3.45, "(seq, d_head)", ha="center", va="center", fontsize=14,
            color=INK, fontweight="bold", zorder=9)
    ax.text(4.6, 5.0, "heads axis", ha="center", va="center", fontsize=13,
            color=MUTED, fontweight="bold")
    ax.add_patch(FancyArrowPatch((3.6, 4.62), (4.4, 5.4 - 0.55),
                                 arrowstyle="-|>", mutation_scale=14,
                                 color=MUTED, lw=1.8, zorder=8))
    ax.add_patch(FancyArrowPatch((5.95, 3.45), (7.05, 3.45), arrowstyle="-|>",
                                 mutation_scale=20, color=PRIMARY, lw=2.8,
                                 zorder=5))
    box(ax, 7.15, 2.85, 4.4, 1.2, "Q @ K.transpose(-2, -1)", edge=PRIMARY,
        face=PRIMARY_FILL, fs=15, lw=2.6)
    ax.text(9.35, 2.35, "one batched matmul — GPU runs every head in parallel",
            ha="center", va="center", fontsize=13, color=MUTED)
    ax.text(6.4, 0.75, "same computation as the math — just folded into tensor axes",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "parallel.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered parallel.webp")


if __name__ == "__main__":
    render_math_loop()
    render_parallel()
