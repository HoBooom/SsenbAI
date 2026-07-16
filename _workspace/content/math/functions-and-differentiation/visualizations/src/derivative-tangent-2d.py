#!/usr/bin/env python3
"""derivative-tangent-2d — 미분 = 위치마다 다른 접선의 기울기, 3상태 프레임.

본문 3.2(derivative-and-tangent) "기하학적 의미(2D)": 곡선 f(x) = x^2 - 1 위
세 지점 x = -1.5 / 0 / +1.5 의 접선. 기울기는 해석적 미분 f'(x) = 2x 실계산:
  -3.0 / 0.0 / +3.0.  x = 0 의 수평 접선은 실제 최소점(0, -1)에 닿는다 —
"기울기 0 = 평평한 바닥"(AI 연결 복선).
3상태 공통 캔버스(고정 xlim/ylim). 프레임 안 한글 없음. 렌더: matplotlib(2D).
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/derivative-tangent-2d.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "derivative-tangent-2d"
OUT.mkdir(parents=True, exist_ok=True)


def f(x):
    return x**2 - 1.0


def df(x):
    return 2.0 * x


XLIM = (-2.75, 2.75)
YLIM = (-2.0, 5.2)
POINTS = [(-1.5, "neg"), (0.0, "zero"), (1.5, "pos")]
assert [df(p) for p, _ in POINTS] == [-3.0, 0.0, 3.0]


def base():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xlabel("$x$", fontsize=14, color=INK)
    ax.set_ylabel("$y$", fontsize=14, color=INK)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.axhline(0, color=FAINT, lw=1.1, zorder=1)
    ax.axvline(0, color=FAINT, lw=1.1, zorder=1)

    t = np.linspace(-2.45, 2.45, 300)
    ax.plot(t, f(t), color=PRIMARY, lw=3.6, zorder=3)
    ax.text(0.36, 0.94, r"$f(x) = x^2 - 1$", transform=ax.transAxes,
            fontsize=17, color=MUTED)
    return fig, ax


def render(x0, name):
    fig, ax = base()
    m = df(x0)
    y0 = f(x0)
    # 접선(± 0.85 구간)
    s = np.array([-0.85, 0.85])
    ax.plot(x0 + s, y0 + m * s, color=ORANGE, lw=3.6, zorder=4)
    ax.plot([x0], [y0], marker="o", markersize=11, color=INK, zorder=5)
    ax.text(0.36, 0.86, rf"$f'({x0:+.1f}) = {m:+.1f}$".replace("+0.0", "0.0"),
            transform=ax.transAxes, fontsize=20, color=ORANGE,
            fontweight="bold")
    if name == "zero":
        # 수평 접선 = 평평한 바닥(실제 최소점)
        ax.text(0.36, 0.78, "flat bottom (minimum)", transform=ax.transAxes,
                fontsize=14, color=MUTED)
        ax.plot(x0 + np.array([-1.4, 1.4]), [y0, y0], color=ORANGE, lw=1.4,
                ls="--", alpha=0.6, zorder=2)
    fig.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    for x0, name in POINTS:
        render(x0, name)
