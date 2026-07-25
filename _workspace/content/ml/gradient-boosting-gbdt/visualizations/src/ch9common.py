#!/usr/bin/env python3
"""ch9common — 9장 Gradient Boosting/GBDT frames 공용 렌더 헬퍼 (content-schema §6.1).

- 전 프레임 1280x720 고정: figsize=(12.8,7.2), dpi=100, full-bleed axes(add_axes[0,0,1,1]),
  xlim(0,128)·ylim(0,72). 상태 간 크기 흔들림 없음(bbox tight 미사용).
- 프레임 안 한글 절대 금지 — ASCII 라벨 + mathtext $...$만. 클래스는 M/B, 축은 English.
- Paper & Ink 팔레트: 화이트 캔버스·잉크·단일 블루(강조 orange 보조)·각진 모서리·굵은 테두리.
사용: sys.path.insert(0, <이 파일이 있는 src 디렉토리>) 후 `from ch9common import *`.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"      # 볼드 지원 · 프레임 내 한글 미사용
plt.rcParams["font.monospace"] = ["DejaVu Sans Mono"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"; FAINT_FILL = "#eef1f5"

W, H = 128.0, 72.0
_SRC = Path(__file__).resolve().parent
_FRAMES = _SRC.parent / "frames"


def new_fig():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H)
    ax.axis("off")
    return f, ax


def save(f, viz_id, state):
    out = _FRAMES / viz_id
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{state}.webp"
    f.savefig(p, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", viz_id, state)


def box(ax, x, y, w, h, face=CANVAS, edge=INK, lw=2.6, dashed=False, z=2, alpha=1.0):
    r = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                  zorder=z, joinstyle="miter", alpha=alpha,
                  linestyle=(0, (5, 3)) if dashed else "solid")
    ax.add_patch(r)
    return r


def text(ax, x, y, s, size=20, color=INK, ha="center", va="center",
         weight="bold", mono=False, italic=False, z=4):
    ax.text(x, y, s, ha=ha, va=va, fontsize=size, color=color,
            fontweight=weight, zorder=z,
            family="DejaVu Sans Mono" if mono else "DejaVu Sans",
            style="italic" if italic else "normal")


def title(ax, s, sub=None):
    ax.text(W / 2, H - 5.5, s, ha="center", va="center", fontsize=27,
            color=INK, fontweight="bold", zorder=5)
    if sub:
        ax.text(W / 2, H - 11.5, sub, ha="center", va="center", fontsize=17,
                color=MUTED, fontweight="normal", zorder=5)


def badge(ax, x, y, s, face=PRIMARY, tcol="#ffffff", size=17, pad_w=None):
    w = (pad_w if pad_w is not None else 0.62 * len(s) + 3.2)
    box(ax, x - w / 2, y - 2.4, w, 4.8, face=face, edge=face, lw=1.5, z=5)
    text(ax, x, y, s, size=size, color=tcol, z=6)


def arrow(ax, x1, y1, x2, y2, color=INK, lw=2.6, style="-|>", ms=16, z=3, dashed=False):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=ms,
                        color=color, lw=lw, zorder=z,
                        linestyle=(0, (4, 3)) if dashed else "solid",
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)


def hairline(ax, x1, y1, x2, y2, color=FAINT, lw=1.6, dashed=False):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, zorder=1,
            linestyle=(0, (4, 3)) if dashed else "solid")


def caption(ax, s, color=INK):
    """하단 관찰 캡션(ASCII/mathtext)."""
    ax.text(W / 2, 3.6, s, ha="center", va="center", fontsize=16,
            color=color, fontweight="bold", zorder=5)
