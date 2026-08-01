#!/usr/bin/env python3
"""head-split-concat-states — reshape/concat이 텐서 축을 접고 펴는 조작임을 4상태로.

8.4 md 설계 메모(2.5D): 프레임1 (seq=3, d_model=4) 입력 블록, 프레임2 head=2 축으로
접혀 (heads=2, seq=3, d_head=2)가 되는 모습, 프레임3 head별 attention 결과,
프레임4 concat으로 다시 (seq=3, d_model=4) 복원되는 모습.
본문 결속: §4 code 블록과 동일한 X = np.arange(12).reshape(3, 4) — 값 0..11.
상태:
  input  : (3, 4) 입력 블록 — 앞 2열/뒤 2열이 곧 head 조각
  split  : head 축 생성 -> head 0 (3,2) + head 1 (3,2)
  attend : 각 head가 자기 조각으로 독립 attention -> (3,2) 출력 유지
  concat : 두 출력을 옆으로 이어붙여 (3, 4) 복원
4상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/head-split-concat-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle
from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, sq)

OUT = Path(__file__).resolve().parent.parent / "frames" / "head-split-concat-states"
OUT.mkdir(parents=True, exist_ok=True)

X = np.arange(12).reshape(3, 4)
S = 0.85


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


def grid(ax, x0, y0, m, faces, edge=INK, lw=2.4, fs=15, tcol=INK, s=S):
    rows, cols = m.shape
    for r in range(rows):
        for c in range(cols):
            sq(ax, x0 + c * s, y0 + (rows - 1 - r) * s, f"{m[r, c]:g}", s=s,
               face=faces[c], edge=edge, tcol=tcol, lw=lw, fs=fs)


def shadow(ax, x0, y0, w, h, off=0.18):
    ax.add_patch(Rectangle((x0 + off, y0 + off), w, h, facecolor="none",
                           edgecolor=FAINT, linewidth=1.6, zorder=1,
                           joinstyle="miter"))


def render_input():
    f, ax = base()
    title(ax, "1)  input  X : (seq=3, d_model=4)",
          "front 2 dims / back 2 dims will become the two head slices")
    x0, y0 = 4.7, 2.0
    grid(ax, x0, y0, X, [PRIMARY_FILL, PRIMARY_FILL, ORANGE_FILL, ORANGE_FILL])
    ax.text(x0 + 2 * S, y0 - 0.5, "d_model = 4", ha="center", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    ax.text(x0 - 0.55, y0 + 1.5 * S, "seq = 3", ha="right", va="center",
            fontsize=14, color=MUTED, fontweight="bold", rotation=90)
    ax.text(x0 + S, y0 + 3 * S + 0.32, "dims 0-1", ha="center", va="center",
            fontsize=13, color=PRIMARY, fontweight="bold")
    ax.text(x0 + 3 * S, y0 + 3 * S + 0.32, "dims 2-3", ha="center", va="center",
            fontsize=13, color=ORANGE, fontweight="bold")
    f.savefig(OUT / "input.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered input.webp")


def render_split():
    f, ax = base()
    title(ax, "2)  reshape:  (3, 4)  ->  (heads=2, seq=3, d_head=2)",
          "no numbers change — a new 'heads' axis is folded out")
    for x0, cols, face, name, col in [
            (2.6, (0, 2), PRIMARY_FILL, "head 0", PRIMARY),
            (8.1, (2, 4), ORANGE_FILL, "head 1", ORANGE)]:
        y0 = 2.2
        shadow(ax, x0, y0, 2 * S, 3 * S)
        grid(ax, x0, y0, X[:, cols[0]:cols[1]], [face, face])
        ax.text(x0 + S, y0 + 3 * S + 0.35, f"{name}  (3, 2)", ha="center",
                va="center", fontsize=14.5, color=col, fontweight="bold")
    ax.text(6.4, 3.5, "heads\naxis", ha="center", va="center", fontsize=13.5,
            color=MUTED, fontweight="bold")
    ax.add_patch(FancyArrowPatch((5.6, 3.0), (7.2, 3.0), arrowstyle="-|>",
                                 mutation_scale=18, color=MUTED, lw=2.0,
                                 zorder=5))
    ax.text(6.4, 1.15, "same 12 numbers, new shape — that is all reshape does",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "split.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered split.webp")


def render_attend():
    f, ax = base()
    title(ax, "3)  each head runs attention on its own slice",
          "independent scaled dot-product attention per head — shapes stay (3, 2)")
    for x0, cols, face, name, col in [
            (1.7, (0, 2), PRIMARY_FILL, "head 0", PRIMARY),
            (7.4, (2, 4), ORANGE_FILL, "head 1", ORANGE)]:
        y0 = 2.2
        grid(ax, x0, y0, X[:, cols[0]:cols[1]], ["#fff", "#fff"], edge=FAINT,
             lw=1.6, tcol=MUTED)
        ax.add_patch(FancyArrowPatch((x0 + 2 * S + 0.15, y0 + 1.5 * S),
                                     (x0 + 2 * S + 1.15, y0 + 1.5 * S),
                                     arrowstyle="-|>", mutation_scale=18,
                                     color=col, lw=2.6, zorder=5))
        ax.text(x0 + 2 * S + 0.65, y0 + 1.5 * S + 0.42, "attn", ha="center",
                va="center", fontsize=12.5, color=col, fontweight="bold")
        ox = x0 + 2 * S + 1.3
        for r in range(3):
            for c in range(2):
                sq(ax, ox + c * S, y0 + (2 - r) * S, "", s=S, face=face,
                   edge=col, lw=2.6)
        ax.text(ox + S, y0 + 3 * S + 0.35, f"{name} out  (3, 2)", ha="center",
                va="center", fontsize=13.5, color=col, fontweight="bold")
    ax.text(6.4, 1.15, "heads never mix here — each sees only its own d_head dims",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "attend.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered attend.webp")


def render_concat():
    f, ax = base()
    title(ax, "4)  concat:  (3, 2) + (3, 2)  ->  (seq=3, d_model=4)",
          "head outputs side by side — d_model restored, then mixed once by $W^O$")
    x0, y0 = 4.7, 2.0
    for r in range(3):
        for c in range(4):
            face = PRIMARY_FILL if c < 2 else ORANGE_FILL
            edge = PRIMARY if c < 2 else ORANGE
            sq(ax, x0 + c * S, y0 + (2 - r) * S, "", s=S, face=face, edge=edge,
               lw=2.4)
    ax.plot([x0 + 2 * S] * 2, [y0 - 0.15, y0 + 3 * S + 0.15], color=INK,
            lw=2.4, ls=(0, (5, 3)), zorder=4)
    ax.text(x0 + S - 0.55, y0 + 3 * S + 0.35, "from head 0", ha="center",
            va="center", fontsize=13.5, color=PRIMARY, fontweight="bold")
    ax.text(x0 + 3 * S + 0.55, y0 + 3 * S + 0.35, "from head 1", ha="center",
            va="center", fontsize=13.5, color=ORANGE, fontweight="bold")
    ax.text(x0 + 2 * S, y0 - 0.5, "(3, 4) = original d_model", ha="center",
            va="center", fontsize=14, color=MUTED, fontweight="bold")
    f.savefig(OUT / "concat.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered concat.webp")


if __name__ == "__main__":
    render_input()
    render_split()
    render_attend()
    render_concat()
