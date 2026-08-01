#!/usr/bin/env python3
"""fused-qkv-states — 세 번의 투영과 한 번의 큰 투영이 같은 계산임을 2상태로.

8.2 md 설계 메모: 프레임1 W_Q, W_K, W_V를 따로 곱하는 세 갈래 구조, 프레임2 세 가중치를
옆으로 붙인 큰 행렬을 한 번 곱하고 결과를 세 조각으로 자르는 구조 — 수학 표기와
실제 코드 구현이 다르게 보이지만 같은 계산임을 보여줌.
상태:
  separate : X -> W_Q / W_K / W_V 세 갈래 -> Q, K, V  (3 matmuls)
  fused    : X -> [W_Q | W_K | W_V] 한 번 -> [Q | K | V] -> 세 조각으로 split  (1 matmul)
2상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/fused-qkv-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "fused-qkv-states"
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


def box(ax, x, y, w, h, text, edge=INK, face="#fff", tcol=INK, fs=16, lw=2.6):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=20,
                                 color=color, lw=lw, zorder=5))


def render_separate():
    f, ax = base()
    ax.text(6.4, 6.7, "math view:  three separate projections", ha="center",
            va="center", fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.15, "$Q = XW_Q$      $K = XW_K$      $V = XW_V$",
            ha="center", va="center", fontsize=16, color=MUTED)
    box(ax, 1.1, 2.9, 1.7, 1.1, "X", fs=22)
    ys = [4.45, 2.9, 1.35]
    names = ["Q", "K", "V"]
    for y, n in zip(ys, names):
        box(ax, 5.4, y, 2.0, 1.1, f"$W_{n}$", edge=MUTED, tcol=MUTED, lw=2.2)
        arrow(ax, (2.85, 3.45), (5.3, y + 0.55))
        box(ax, 9.6, y, 1.7, 1.1, n, edge=PRIMARY, face=PRIMARY_FILL, tcol=INK, fs=20)
        arrow(ax, (7.45, y + 0.55), (9.5, y + 0.55), color=PRIMARY)
    ax.text(6.4, 0.55, "3 matmuls, one per role", ha="center", va="center",
            fontsize=15, color=MUTED)
    f.savefig(OUT / "separate.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered separate.webp")


def render_fused():
    f, ax = base()
    ax.text(6.4, 6.7, "code view:  one big fused projection, then split",
            ha="center", va="center", fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.15, "$X\\,[W_Q\\;W_K\\;W_V] = [Q\\;K\\;V]$   (e.g.  qkv_proj / c_attn)",
            ha="center", va="center", fontsize=16, color=MUTED)
    box(ax, 0.7, 2.9, 1.7, 1.1, "X", fs=22)
    # fused weight: one wide box with internal dividers
    wx, wy, ww, wh = 3.4, 2.9, 3.6, 1.1
    box(ax, wx, wy, ww, wh, "", edge=MUTED, lw=2.2)
    for i, n in enumerate(["$W_Q$", "$W_K$", "$W_V$"]):
        ax.text(wx + ww / 6 + i * ww / 3, wy + wh / 2, n, ha="center", va="center",
                fontsize=15, color=MUTED, fontweight="bold")
        if i:
            ax.plot([wx + i * ww / 3] * 2, [wy, wy + wh], color=MUTED, lw=1.6,
                    ls=(0, (4, 3)), zorder=3)
    arrow(ax, (2.45, 3.45), (3.3, 3.45))
    # fused result
    rx, ry, rw, rh = 8.0, 2.9, 3.0, 1.1
    box(ax, rx, ry, rw, rh, "", edge=PRIMARY, face=PRIMARY_FILL, lw=2.8)
    for i, n in enumerate(["Q", "K", "V"]):
        ax.text(rx + rw / 6 + i * rw / 3, ry + rh / 2, n, ha="center", va="center",
                fontsize=18, color=INK, fontweight="bold")
        if i:
            ax.plot([rx + i * rw / 3] * 2, [ry, ry + rh], color=PRIMARY, lw=1.6,
                    ls=(0, (4, 3)), zorder=3)
    arrow(ax, (7.1, 3.45), (7.9, 3.45), color=PRIMARY)
    ax.text(rx + rw / 2, ry + rh + 0.35, "one matmul", ha="center", va="center",
            fontsize=13.5, color=PRIMARY, fontweight="bold")
    # split arrows down to three chunks
    for i, n in enumerate(["Q", "K", "V"]):
        cx = rx + rw / 6 + i * rw / 3
        tx = 8.0 + i * 1.55
        arrow(ax, (cx, 2.8), (tx + 0.5, 1.85), color=INK, lw=2.2)
        box(ax, tx, 0.75, 1.0, 1.0, n, edge=INK, fs=17, lw=2.2)
    ax.text(9.5, 0.35, "split into 3 chunks — same math, fewer calls",
            ha="center", va="center", fontsize=13.5, color=MUTED)
    ax.text(2.9, 0.55, "GPU likes one big matmul", ha="center", va="center",
            fontsize=13.5, color=MUTED)
    f.savefig(OUT / "fused.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered fused.webp")


if __name__ == "__main__":
    render_separate()
    render_fused()
