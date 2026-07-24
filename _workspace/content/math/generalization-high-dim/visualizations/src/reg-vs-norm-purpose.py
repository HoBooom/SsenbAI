#!/usr/bin/env python3
"""reg-vs-norm-purpose — 정칙화 vs 정규화 목적 비교 다이어그램 1상태.

본문 11.3 "이름은 비슷하지만 목적은 다릅니다" 직후: 이름이 닮은 두 장치를
목적 기준으로 분리 — 왼쪽 regularization은 손실 옆에 penalty 항이 더해지는 흐름,
오른쪽 normalization은 퍼져 있던 activation 막대들이 평균 0·분산 1 근처로
맞춰지는 흐름. 정적 1상태(두 흐름의 대비 한 장이 핵심). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/reg-vs-norm-purpose.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL,
                      PRIMARY, PRIMARY_FILL, fig, recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "reg-vs-norm-purpose"
OUT.mkdir(parents=True, exist_ok=True)

RAW = np.array([5.2, -3.1, 8.4, 1.2, -6.0, 3.3, 7.1, -2.2])  # 예시 activation
NORM = (RAW - RAW.mean()) / RAW.std()


def box(ax, x, y, w, h, text, edge=INK, face="#ffffff", fs=15, tcol=None):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol or INK, fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", color=color,
                                 lw=3.0, mutation_scale=20, shrinkA=0,
                                 shrinkB=0))


def bars(ax, x0, y0, vals, scale=0.11, color=PRIMARY):
    """작은 activation 막대 그룹 — y0 기준선 위·아래."""
    w = 0.30
    ax.plot([x0 - 0.15, x0 + len(vals) * 0.42 + 0.02], [y0, y0], color=INK,
            lw=1.8, zorder=2)
    for i, v in enumerate(vals):
        h = v * scale
        ax.add_patch(Rectangle((x0 + i * 0.42, min(y0, y0 + h)), w, abs(h),
                               facecolor=color, edgecolor=INK, linewidth=1.4,
                               zorder=3, joinstyle="miter"))


def main():
    f, ax = fig()

    # ------- 왼쪽 패널: regularization -------
    ax.text(2.6, 6.1, "regularization", fontsize=19, color=PRIMARY,
            ha="center", fontweight="bold")
    ax.text(2.6, 5.55, "add a penalty to the loss", fontsize=12.5,
            color=MUTED, ha="center")
    box(ax, 0.0, 4.0, 2.2, 1.0, r"$L_{\mathrm{data}}(w)$", edge=INK)
    ax.text(2.45, 4.5, "+", fontsize=22, color=INK, ha="center", va="center",
            fontweight="bold")
    box(ax, 2.7, 4.0, 2.2, 1.0, r"$\lambda\,\Omega(w)$", edge=ORANGE,
        face=ORANGE_FILL)
    arrow(ax, (2.6, 3.85), (2.6, 3.15))
    box(ax, 1.35, 2.1, 2.5, 1.0, r"$L_{\mathrm{total}}(w)$", edge=PRIMARY,
        face=PRIMARY_FILL)
    ax.text(2.6, 1.55, "goal: stop memorizing noise", fontsize=12.5,
            color=INK, ha="center")
    ax.text(2.6, 1.05, "(smaller generalization gap)", fontsize=12,
            color=MUTED, ha="center")

    # 세로 구분선
    ax.plot([6.3, 6.3], [0.8, 6.3], color=FAINT, lw=2.0, zorder=1)

    # ------- 오른쪽 패널: normalization -------
    ax.text(10.1, 6.1, "normalization", fontsize=19, color=PRIMARY,
            ha="center", fontweight="bold")
    ax.text(10.1, 5.55, "rescale the signal between layers", fontsize=12.5,
            color=MUTED, ha="center")
    ax.text(8.35, 4.85, "spread out", fontsize=12.5, color=MUTED,
            ha="center")
    bars(ax, 7.0, 3.9, RAW, scale=0.10)
    arrow(ax, (8.35, 2.95), (8.35, 2.35), color=INK)
    ax.text(9.35, 2.65, r"$(x-\mu)\,/\,\sigma$", fontsize=14, color=INK,
            ha="left", va="center")
    ax.text(8.35, 1.95, "mean 0, std 1", fontsize=12.5, color=MUTED,
            ha="center")
    bars(ax, 7.0, 1.1, NORM, scale=0.32)
    ax.text(12.55, 1.55, "goal: stable training", fontsize=12.5, color=INK,
            ha="center")
    ax.text(12.55, 1.05, "(signals neither blow up\nnor vanish)", fontsize=12,
            color=MUTED, ha="center", va="top")

    # 2:1 고정 박스로 중앙 정렬(콘텐츠 x -0.3~13.8, y 0.6~6.4)
    recenter(f, ax, box=(-0.45, 0.05, 13.95, 7.25))
    save(f, str(OUT / "compare.webp"))


if __name__ == "__main__":
    main()
