#!/usr/bin/env python3
"""vit-patch-states — 이미지도 토큰화하면 attention에 들어간다는 도메인 변환을 4상태로.

8.6 md 설계 메모: 이미지가 패치 격자로 잘리고, 패치가 벡터 토큰이 되고, 위치 embedding이
더해지고, 패치 간 attention heatmap이 생기는 과정.
설계: 4x4 = 16 패치의 추상 이미지(왼쪽 위 해(원) + 오른쪽 아래 반사(작은 원)).
상태:
  patches   : 이미지를 4x4 패치 격자로 자름 (patch 0..15)
  tokens    : 패치를 일렬로 펼쳐 16개 벡터 토큰으로
  position  : 각 패치 토큰에 위치 embedding을 더함
  attention : 16x16 patch attention — patch 15(반사)가 멀리 있는 해 패치(0,1,4,5)를 참고
4상태 공통 캔버스(bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/vit-patch-states.py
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
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "vit-patch-states"
OUT.mkdir(parents=True, exist_ok=True)

SUN = {0, 1, 4, 5}
REF = {15}
CMAP = mcolors.LinearSegmentedColormap.from_list("blues", ["#ffffff", PRIMARY])

# designed attention for the reflection patch (row 15): looks at sun patches
W15 = np.full(16, 0.01)
for p in SUN:
    W15[p] = 0.17
W15[15] = 0.20
W15[14] = 0.04
W15[11] = 0.04
W15 = W15 / W15.sum()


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


def draw_image(ax, x0, y0, s=1.05, ids=True, faint=False):
    """4x4 patch grid with an abstract picture: sun top-left, reflection bottom-right."""
    ec = FAINT if faint else INK
    # picture elements first (clipped visually by cells drawn after? draw shapes, then grid lines)
    ax.add_patch(Rectangle((x0, y0), 4 * s, 4 * s, facecolor="#f7fafd",
                           edgecolor="none", zorder=1))
    ax.add_patch(Circle((x0 + 1.0 * s, y0 + 3.0 * s), 0.75 * s,
                        facecolor=ORANGE_FILL, edgecolor=ORANGE, linewidth=2.6,
                        zorder=2))
    ax.add_patch(Circle((x0 + 3.5 * s, y0 + 0.45 * s), 0.32 * s,
                        facecolor=ORANGE_FILL, edgecolor=ORANGE, linewidth=2.2,
                        zorder=2))
    ax.plot([x0, x0 + 4 * s], [y0 + 1.1 * s, y0 + 1.1 * s], color=PRIMARY,
            lw=2.4, zorder=2)  # water line
    for k in range(5):
        ax.plot([x0 + k * s] * 2, [y0, y0 + 4 * s], color=ec, lw=2.0, zorder=3)
        ax.plot([x0, x0 + 4 * s], [y0 + k * s] * 2, color=ec, lw=2.0, zorder=3)
    if ids:
        for r in range(4):
            for c in range(4):
                p = r * 4 + c
                ax.text(x0 + c * s + 0.16, y0 + (3 - r) * s + s - 0.16, str(p),
                        ha="center", va="center", fontsize=10.5,
                        color=ORANGE if (p in SUN or p in REF) else MUTED,
                        fontweight="bold", zorder=4)


def token_row(ax, x0, y0, s=0.62, pos=False):
    for p in range(16):
        r = p // 8
        c = p % 8
        x = x0 + c * (s + 0.08)
        y = y0 - r * (s + 0.55)
        face = ORANGE_FILL if (p in SUN or p in REF) else PRIMARY_FILL
        edge = ORANGE if (p in SUN or p in REF) else PRIMARY
        sq(ax, x, y, str(p), s=s, face=face, edge=edge, tcol=INK, lw=2.0, fs=11)
        if pos:
            ax.text(x + s / 2, y - 0.27, f"+p{p}", ha="center", va="center",
                    fontsize=9.5, color=MUTED, fontweight="bold")


def render_patches():
    f, ax = base()
    title(ax, "1)  cut the image into patches",
          "a 4 x 4 grid -> 16 patches — sun top-left, its reflection bottom-right")
    draw_image(ax, 4.3, 0.95)
    ax.text(9.15, 3.05, "patch = one square\npiece of the image\n\norange numbers:\nsun (0,1,4,5),\nreflection (15)",
            ha="left", va="center", fontsize=13, color=MUTED)
    f.savefig(OUT / "patches.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered patches.webp")


def render_tokens():
    f, ax = base()
    title(ax, "2)  flatten:  16 patches -> 16 vector tokens",
          "each patch is embedded to a vector — an image becomes a 'sentence' of 16 tokens")
    draw_image(ax, 1.0, 1.35, s=0.8, faint=True)
    ax.add_patch(FancyArrowPatch((4.5, 2.95), (5.6, 2.95), arrowstyle="-|>",
                                 mutation_scale=20, color=PRIMARY, lw=2.8,
                                 zorder=5))
    token_row(ax, 5.9, 3.3)
    ax.text(8.65, 1.5, "same 16 pieces, now a token sequence",
            ha="center", va="center", fontsize=13.5, color=MUTED)
    f.savefig(OUT / "tokens.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered tokens.webp")


def render_position():
    f, ax = base()
    title(ax, "3)  add position embeddings",
          "patch 0 (top-left) and patch 15 (bottom-right) must not look interchangeable")
    token_row(ax, 3.35, 3.5, s=0.68, pos=True)
    ax.text(6.4, 1.55, "content vector + where-it-was vector — exactly like words in a sentence",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "position.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered position.webp")


def render_attention():
    f, ax = base()
    title(ax, "4)  patch attention:  reflection finds the sun",
          "row = patch 15's attention weights — strong on distant patches 0, 1, 4, 5")
    draw_image(ax, 1.15, 1.5, s=0.85)
    # attention row for patch 15 as a 1x16 strip
    s = 0.62
    x0, y0 = 5.9, 3.15
    ax.text(x0 - 0.25, y0 + s / 2, "patch 15\nattends to:", ha="right",
            va="center", fontsize=12.5, color=ORANGE, fontweight="bold")
    for p in range(16):
        r = p // 8
        c = p % 8
        x = x0 + c * (s + 0.06)
        y = y0 - r * (s + 0.5)
        w = W15[p]
        face = CMAP(min(w / 0.22, 1.0))
        tcol = "#ffffff" if w > 0.12 else MUTED
        sq(ax, x, y, f"{w:.2f}".lstrip("0"), s=s, face=face,
           edge=ORANGE if p in SUN else FAINT, lw=2.6 if p in SUN else 1.2,
           tcol=tcol, fs=9, bold=(w > 0.05))
        ax.text(x + s / 2, y + s + 0.16, str(p), ha="center", va="center",
                fontsize=9, color=MUTED)
    ax.text(8.6, 1.35, "far apart in pixels, close in meaning —\nattention connects them in one step",
            ha="center", va="center", fontsize=13, color=MUTED)
    f.savefig(OUT / "attention.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered attention.webp")


if __name__ == "__main__":
    print("W15:", np.round(W15, 3), W15.sum())
    render_patches()
    render_tokens()
    render_position()
    render_attention()
