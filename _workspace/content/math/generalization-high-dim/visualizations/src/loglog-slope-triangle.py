#!/usr/bin/env python3
"""loglog-slope-triangle — log-log 좌표의 네 점과 직선, 기울기 -alpha 삼각형 1상태.

본문 11.5 "왜 log-log 그래프에서 직선이 될까요?" 코드 블록 직후: 본문 코드와
같은 데이터 N=[1e3,1e4,1e5,1e6], L=[1.60,1.15,0.83,0.60]을 log10 좌표에 찍고
np.polyfit 직선을 겹친 뒤, rise/run 삼각형으로 기울기 = -alpha = -0.142를
표시 — 로그를 취하면 거듭제곱이 직선 기울기 문제로 바뀐다는 중간 논리.
정적 1상태. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/loglog-slope-triangle.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "loglog-slope-triangle"
OUT.mkdir(parents=True, exist_ok=True)

N = np.array([1e3, 1e4, 1e5, 1e6])
L = np.array([1.60, 1.15, 0.83, 0.60])
X = np.log10(N)
Y = np.log10(L)
slope, intercept = np.polyfit(X, Y, 1)      # slope = -0.1418 (본문 alpha=0.142)


def main():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.10, right=0.95, top=0.88, bottom=0.12)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(2.7, 6.3)
    ax.set_ylim(-0.32, 0.30)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xlabel(r"$\log_{10} N$", fontsize=16, color=INK)
    ax.set_ylabel(r"$\log_{10} L$", fontsize=16, color=INK)
    ax.grid(True, color=FAINT, lw=0.8, alpha=0.6)

    xs = np.array([2.8, 6.2])
    ax.plot(xs, slope * xs + intercept, color=INK, lw=2.6, zorder=2)
    ax.plot(X, Y, "o", ms=13, color=PRIMARY, zorder=4,
            markeredgecolor=CANVAS, markeredgewidth=1.6)
    for xi, ni in zip(X, ("10^3", "10^4", "10^5", "10^6")):
        ax.annotate(f"N = {ni}", (xi, slope * xi + intercept),
                    xytext=(xi - 0.06, slope * xi + intercept + 0.045),
                    fontsize=11.5, color=MUTED)

    # rise/run 삼각형: x=4.4 -> 5.4
    x0, x1 = 4.4, 5.4
    y0, y1 = slope * x0 + intercept, slope * x1 + intercept
    ax.plot([x0, x1], [y0, y0], color=ORANGE, lw=3.0, zorder=3)
    ax.plot([x1, x1], [y0, y1], color=ORANGE, lw=3.0, zorder=3)
    ax.text((x0 + x1) / 2, y0 + 0.018, "run = 1", fontsize=14, color=ORANGE,
            ha="center", fontweight="bold")
    ax.text(x1 + 0.06, (y0 + y1) / 2, f"rise = {slope:.3f}", fontsize=14,
            color=ORANGE, va="center", fontweight="bold")
    ax.text(3.05, -0.235,
            f"slope = rise / run = {slope:.3f}   ->   " r"$\alpha$ = 0.142",
            fontsize=16, color=INK, fontweight="bold")

    f.text(0.10, 0.935, "a power law becomes a straight line in log-log",
           fontsize=20, color=INK, fontweight="bold")
    f.savefig(OUT / "triangle.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered triangle.webp (slope={slope:.4f})")


if __name__ == "__main__":
    main()
