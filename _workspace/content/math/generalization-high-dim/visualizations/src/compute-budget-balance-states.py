#!/usr/bin/env python3
"""compute-budget-balance-states — 고정 계산 예산에서 모델 크기·데이터 양 배분 3상태.

본문 11.5 "작은 예산 계획으로 생각하기" 직후: 가로축 모델 파라미터 수 N(십억),
세로축 학습 토큰 수 D(십억)의 log-log 평면. 계산 예산 C ∝ N·D 고정 →
log-log에서 기울기 -1 직선. 그 위의 세 조합과 손실 등고선:
  data-heavy  : N=0.5B, D=24B — 모델이 작아 손실 손해
  model-heavy : N=10B,  D=1.2B — 데이터가 부족해 손실 손해
  balanced    : N=3.46B, D=3.46B — 균형점, 등고선의 최저 지점
손실 모형 L = 0.5 + 1/N^0.3 + 1/D^0.3 (개념 설명용 단순 모형)로 등고선과
각 조합의 L을 실제 계산. 3상태 공통 캔버스(bbox_inches 미사용). 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/compute-budget-balance-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "compute-budget-balance-states"
OUT.mkdir(parents=True, exist_ok=True)

BUDGET = 12.0                    # N * D = 12 (B^2) 고정


def loss(n, d):
    return 0.5 + n ** -0.3 + d ** -0.3


POINTS = {
    "data-heavy": (0.5, 24.0),
    "model-heavy": (10.0, 1.2),
    "balanced": (np.sqrt(BUDGET), np.sqrt(BUDGET)),
}
STATES = {
    "data-heavy": ("data-heavy", "tiny model, huge data - the model is the bottleneck"),
    "model-heavy": ("model-heavy", "huge model, little data - the data is the bottleneck"),
    "balanced": ("balanced", "grow model and data together - lowest loss on this budget"),
}


def render(state, title, sub):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.10, right=0.95, top=0.88, bottom=0.12)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.28, 30)
    ax.set_ylim(0.28, 60)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=11, which="both")
    ax.set_xlabel("model parameters N  (billions, log)", fontsize=14,
                  color=INK)
    ax.set_ylabel("training tokens D  (billions, log)", fontsize=14,
                  color=INK)

    # 손실 등고선
    ns = np.logspace(np.log10(0.28), np.log10(30), 220)
    ds = np.logspace(np.log10(0.28), np.log10(60), 220)
    NN, DD = np.meshgrid(ns, ds)
    LL = loss(NN, DD)
    cs = ax.contour(NN, DD, LL, levels=[1.85, 1.95, 2.1, 2.3, 2.6, 3.0],
                    colors=FAINT, linewidths=1.6, zorder=1)
    ax.clabel(cs, fmt="L = %.2f", fontsize=10, colors=MUTED)

    # 고정 예산선 N*D = 12
    ax.plot(ns, BUDGET / ns, color=INK, lw=3.2, zorder=3)
    ax.text(1.05, 16.5, "fixed budget:  N x D = const", fontsize=14,
            color=INK, fontweight="bold", rotation=-24)

    for name, (n, d) in POINTS.items():
        on = name == state
        ax.plot([n], [d], "o", ms=16 if on else 11,
                color=ORANGE if on else PRIMARY, zorder=5,
                markeredgecolor=INK if on else CANVAS,
                markeredgewidth=2.0 if on else 1.4,
                alpha=1.0 if on else 0.75)
        dx = 1.13
        ax.text(n * dx, d * 1.12, name, fontsize=13.5,
                color=ORANGE if on else MUTED,
                fontweight="bold" if on else "normal")
        if on:
            ax.text(n * dx, d * 0.80, f"L = {loss(n, d):.2f}", fontsize=15,
                    color=INK, fontweight="bold")

    f.text(0.10, 0.935, title, fontsize=21, color=PRIMARY, fontweight="bold")
    f.text(0.32, 0.938, sub, fontsize=13.5, color=MUTED)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    n, d = POINTS[state]
    print(f"rendered {state}.webp (L={loss(n, d):.3f})")


if __name__ == "__main__":
    for s, (t, sub) in STATES.items():
        render(s, t, sub)
