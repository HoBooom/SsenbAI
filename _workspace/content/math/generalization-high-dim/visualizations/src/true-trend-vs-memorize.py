#!/usr/bin/env python3
"""true-trend-vs-memorize — 완만한 실제 추세선 vs 잡음까지 따라간 고차 다항식 1상태.

본문 11.1 "왜 학습을 오래 하면 검증 손실이 올라갈까요?": 같은 데이터 점 위에
완만한 실제 추세(회색)와 모든 점을 통과하려 구불거리는 9차 다항식(파랑)을 겹친다.
실측: true f(x)=1.5*sin(1.7x), x in [0,3], 12점 + 노이즈 0.25 (고정 시드 3),
9차 다항식은 np.polyfit으로 실제 적합(가짜 곡선 아님).
정적 1상태(대비 한 장이 핵심 — 상태 버튼 불요). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/true-trend-vs-memorize.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "true-trend-vs-memorize"
OUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(3)
X = np.sort(rng.uniform(0.05, 2.95, 12))
Y = 1.5 * np.sin(1.7 * X) + rng.normal(0, 0.25, 12)
XS = np.linspace(0, 3, 400)
TRUE = 1.5 * np.sin(1.7 * XS)
COEF = np.polyfit(X, Y, 9)
XF = np.linspace(X.min(), X.max(), 400)   # 데이터 범위 안에서만 fit을 그림
FIT = np.polyval(COEF, XF)


def main():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.09, right=0.96, top=0.90, bottom=0.11)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 3)
    ax.set_ylim(-2.6, 2.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xlabel("x", fontsize=15, color=INK)
    ax.set_ylabel("y", fontsize=15, color=INK)
    ax.grid(True, color=FAINT, lw=0.8, alpha=0.6)

    ax.plot(XS, TRUE, color=MUTED, lw=3.6, zorder=2)
    ax.plot(XF, FIT, color=PRIMARY, lw=3.2, zorder=3)
    ax.plot(X, Y, "o", ms=11, color=INK, zorder=4,
            markeredgecolor=CANVAS, markeredgewidth=1.6)

    ax.text(0.55, -1.15, "true trend", fontsize=16, color=MUTED,
            fontweight="bold")
    ax.text(2.42, 1.45, "degree-9 fit\n(follows the noise)", fontsize=16,
            color=PRIMARY, fontweight="bold", ha="left")
    f.text(0.09, 0.955, "learned the rule vs memorized the noise",
           fontsize=20, color=INK, fontweight="bold")
    f.savefig(OUT / "compare.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered compare.webp")


if __name__ == "__main__":
    main()
