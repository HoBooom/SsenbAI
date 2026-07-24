#!/usr/bin/env python3
"""eigen-scale-arrows — A=[[2,1],[1,2]]의 두 고유방향에 붙은 배율(λ=3, λ=1) 1상태.

본문 7.2 "코드는 eig 한 줄...": 고유값이 "행렬 전체의 한 숫자"가 아니라
"각 고유방향마다 따로 붙은 배율"임을 구분하게 한다 — 왼쪽 패널은 [1, 1] 방향
(3배), 오른쪽 패널은 [1, -1] 방향(1배)을 나란히 비교. before(회색 점선)/
after(파랑) 화살표를 수직 오프셋으로 함께 보여 λ=1(길이 불변)도 눈에 보인다.
상태: scales (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/eigen-scale-arrows.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.patches import FancyArrowPatch

from vizstyle import (CANVAS, FAINT, INK, MUTED, PRIMARY, fig, recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "eigen-scale-arrows"
OUT.mkdir(parents=True, exist_ok=True)

f, ax = fig()

MUTED_ARROW = dict(arrowstyle="-|>", mutation_scale=22, color=MUTED, lw=3.0,
                   linestyle=(0, (5, 3)), zorder=3)
BLUE_ARROW = dict(arrowstyle="-|>", mutation_scale=24, color=PRIMARY, lw=3.6,
                  zorder=4)


def panel(cx, d, lam, dir_label, scale_label, sub_label):
    """한 고유방향 패널: 원점 cx, 단위 0.9, 방향 d(단위벡터), 배율 lam."""
    unit = 1.0
    o = np.array([cx, 0.0])
    n = np.array([-d[1], d[0]]) * 0.17          # 수직 오프셋
    # 방향 직선(옅게)
    lo, hi = o - 1.4 * unit * d, o + (lam * unit + 1.0) * d
    ax.plot(*zip(lo, hi), color=FAINT, lw=1.6, zorder=1)
    ax.plot(*o, "o", color=INK, ms=6, zorder=5)
    # before(회색 점선) / after(파랑)
    v, av = o + unit * d + n, o + lam * unit * d - n
    ax.add_patch(FancyArrowPatch(tuple(o + n), tuple(v), **MUTED_ARROW))
    ax.add_patch(FancyArrowPatch(tuple(o - n), tuple(av), **BLUE_ARROW))
    # 라벨
    tip = o + lam * unit * d
    ax.text(tip[0] + 0.75, tip[1] + 0.42, scale_label, fontsize=23,
            fontweight="bold", color=PRIMARY, ha="center", va="center")
    ax.text(cx, -2.05, dir_label, fontsize=19, fontweight="bold", color=INK,
            ha="center", va="center")
    ax.text(cx, -2.5, sub_label, fontsize=15.5, color=MUTED, ha="center",
            va="center")


d1 = np.array([1.0, 1.0]) / np.sqrt(2)
d2 = np.array([1.0, -1.0]) / np.sqrt(2)
panel(-3.4, d1, 3.0, "direction [1, 1]", "$\\lambda = 3$", "Av = 3v - three times longer")
panel(1.8, d2, 1.0, "direction [1, -1]", "$\\lambda = 1$", "Av = v - length unchanged")

# 범례(수동, 왼쪽 위)
lx, ly = -5.4, 1.9
ax.add_patch(FancyArrowPatch((lx, ly), (lx + 0.75, ly), **MUTED_ARROW))
ax.text(lx + 0.95, ly, "v (before)", fontsize=16, color=INK, ha="left",
        va="center")
ax.add_patch(FancyArrowPatch((lx, ly - 0.5), (lx + 0.75, ly - 0.5),
                             **BLUE_ARROW))
ax.text(lx + 0.95, ly - 0.5, "Av (after)", fontsize=16, color=INK, ha="left",
        va="center")

# 제목(그래픽 중심 x = -0.5)
ax.text(-0.5, 3.4, "A = [[2, 1], [1, 2]]", fontsize=25, fontweight="bold",
        color=INK, ha="center", va="center")
ax.text(-0.5, 2.95, "one matrix, two eigen-directions, two scale factors",
        fontsize=17, color=MUTED, ha="center", va="center")

recenter(f, ax)
save(f, str(OUT / "scales.webp"))
