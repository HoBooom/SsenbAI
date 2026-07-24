#!/usr/bin/env python3
"""bias-variance-ushape-states — 복잡도 축에서 bias/variance/합 U자 2상태.

본문 11.2 "과소적합과 과적합은 서로 다른 실패입니다" 직후: x축 모델 복잡도,
y축 오차 — bias^2 는 감소 곡선, variance 는 증가 곡선, 둘의 합(+노이즈)은
U자 곡선. 결정론 공식 곡선(난수 없음):
  bias2(c) = 2.6 * exp(-c/2.2),  var(c) = 0.06 * exp(c/2.8),  noise = 0.35
상태:
  two-curves : bias^2(파랑, 감소)와 variance(주황, 증가) 두 곡선만
  u-shape    : 합 total = bias^2 + variance + noise (잉크, U자) + 최저점 표시
2상태 공통 캔버스(동일 limits, bbox_inches 미사용). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/bias-variance-ushape-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "bias-variance-ushape-states"
OUT.mkdir(parents=True, exist_ok=True)

C = np.linspace(0, 10, 400)
BIAS2 = 2.6 * np.exp(-C / 2.2)
VAR = 0.06 * np.exp(C / 2.8)
NOISE = 0.35
TOTAL = BIAS2 + VAR + NOISE
IMIN = int(np.argmin(TOTAL))
CMIN, TMIN = float(C[IMIN]), float(TOTAL[IMIN])


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.09, right=0.96, top=0.90, bottom=0.11)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.1)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xticks([])
    ax.set_xlabel("model complexity  (simple  ->  complex)", fontsize=15,
                  color=INK)
    ax.set_ylabel("error", fontsize=15, color=INK)
    ax.grid(True, color=FAINT, lw=0.8, alpha=0.6)
    ax.plot(C, BIAS2, color=PRIMARY, lw=3.4, zorder=3)
    ax.plot(C, VAR, color=ORANGE, lw=3.4, zorder=3)
    ax.axhline(NOISE, color=MUTED, lw=2.0, linestyle=":", alpha=0.8, zorder=2)
    ax.text(0.35, 2.72, r"$\mathrm{bias}^2$", fontsize=17, color=PRIMARY,
            fontweight="bold")
    ax.text(8.55, 2.05, "variance", fontsize=17, color=ORANGE,
            fontweight="bold")
    ax.text(0.35, 0.41, r"irreducible noise $\sigma^2$", fontsize=13,
            color=MUTED)
    return f, ax


def state_two():
    f, ax = base()
    f.text(0.09, 0.955, "two opposite curves", fontsize=20, color=PRIMARY,
           fontweight="bold")
    f.text(0.40, 0.958, "more complexity: bias falls, variance rises",
           fontsize=13.5, color=MUTED)
    f.savefig(OUT / "two-curves.webp", format="webp", facecolor=CANVAS,
              dpi=100)
    plt.close(f)


def state_u():
    f, ax = base()
    ax.plot(C, TOTAL, color=INK, lw=4.2, zorder=4)
    ax.text(6.6, 2.55, "total error", fontsize=17, color=INK,
            fontweight="bold")
    ax.axvline(CMIN, color=INK, lw=2.0, linestyle="--", alpha=0.7, zorder=2)
    ax.plot([CMIN], [TMIN], "o", ms=13, color=ORANGE, zorder=6,
            markeredgecolor=INK, markeredgewidth=2.0)
    ax.text(CMIN, 0.08, "sweet spot", fontsize=14, color=INK, ha="center",
            fontweight="bold")
    f.text(0.09, 0.955, "the U-shaped sum", fontsize=20, color=PRIMARY,
           fontweight="bold")
    f.text(0.37, 0.958,
           r"total = bias$^2$ + variance + $\sigma^2$  is lowest in between",
           fontsize=13.5, color=MUTED)
    f.savefig(OUT / "u-shape.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


if __name__ == "__main__":
    state_two()
    state_u()
    print(f"rendered 2 states (sweet spot c={CMIN:.2f}, total={TMIN:.2f})")
