#!/usr/bin/env python3
"""overfit-vs-trend-states — 같은 산점도, 암기 곡선 vs 추세 곡선 2상태 (4.5).

본문 "손실을 낮추기만 하면 왜 위험할까요": '훈련 손실이 낮은 곡선이 항상 좋다'는
오해 해소 — 노이즈 섞인 관측점 10개에 대해 (1) 모든 점을 정확히 지나가는
구불구불한 9차 보간 곡선(훈련 오차 0, 과적합)과 (2) 점 몇 개를 살짝 빗나가는
완만한 추세 직선을 같은 축에서 비교.
데이터: 완만한 추세 y = 0.5x 에 손으로 고른 결정론 노이즈를 더한 10점(코드 없음,
개념 그림 — 뒤의 weight decay viz/코드와는 별개 데이터).
상태:
  memorize : 9차 보간 — 모든 점 통과, 점 사이에서 요동
  trend    : 1차 추세 — 조금 틀리지만 부드러움
2상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/overfit-vs-trend-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "overfit-vs-trend-states"
OUT.mkdir(parents=True, exist_ok=True)

X = np.linspace(-1.0, 1.0, 10)
NOISE = np.array([0.14, -0.18, 0.12, -0.16, 0.17, -0.13, 0.15, -0.17, 0.12, -0.10])
Y = 0.5 * X + NOISE
XLIM = (-1.28, 1.28)
YLIM = (-1.55, 1.55)


def canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=12)
    ax.set_xlabel("x  (input)", fontsize=14, color=INK)
    ax.set_ylabel("y  (output)", fontsize=14, color=INK)
    return f, ax


def points(ax):
    ax.scatter(X, Y, s=110, facecolor="#ffffff", edgecolor=INK, linewidth=2.4,
               zorder=5)


def render_memorize():
    coef = np.polyfit(X, Y, 9)  # 10점 -> 9차 = 정확 보간
    t = np.linspace(-1.06, 1.06, 600)
    f, ax = canvas()
    points(ax)
    ax.plot(t, np.polyval(coef, t), color=PRIMARY, lw=3.6, zorder=4)
    ax.text(-0.85, 1.36, "memorizing : passes EVERY point exactly",
            fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text(-0.85, 1.16, "training error = 0,  but it wiggles wildly",
            fontsize=14, color=MUTED)
    ax.text(-0.58, -1.42, "a new x between two points  ->  wildly wrong",
            fontsize=13, color=MUTED)
    f.savefig(OUT / "memorize.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered memorize.webp")


def render_trend():
    coef = np.polyfit(X, Y, 1)  # 완만한 추세 직선
    t = np.linspace(-1.06, 1.06, 2)
    f, ax = canvas()
    points(ax)
    ax.plot(t, np.polyval(coef, t), color=PRIMARY, lw=3.6, zorder=4)
    ax.text(-1.2, 1.36, "learning the trend : misses a little, stays smooth",
            fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text(-1.2, 1.16, "training error > 0,  but the rule works for new data too",
            fontsize=14, color=MUTED)
    ax.text(-1.2, -1.42, "same 10 points  -  only the fitted curve changed",
            fontsize=13, color=MUTED)
    f.savefig(OUT / "trend.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered trend.webp")


if __name__ == "__main__":
    render_memorize()
    render_trend()
