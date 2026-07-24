#!/usr/bin/env python3
"""layer-norm-activation-states — 층을 지나는 activation 정규화 3상태.

본문 11.3 "정규화 — 층 사이 신호를 안정시킵니다" 직후: 8개 유닛의 activation
막대가 (1) 넓게 퍼지고 (2) 평균까지 위로 밀려났다가 (3) 정규화 후 평균 0·분산 1
근처로 맞춰지는 세 장면. 값은 고정 배열(결정론):
  spread  : raw = [5.2, -3.1, 8.4, 1.2, -6.0, 3.3, 7.1, -2.2]
  shifted : raw * 0.6 + 9  (스케일 눌리고 평균이 +9로 이동)
  normed  : (shifted - mean) / std  (평균 0, 분산 1)
3상태 공통 캔버스(동일 limits, bbox_inches 미사용). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/layer-norm-activation-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "layer-norm-activation-states"
OUT.mkdir(parents=True, exist_ok=True)

RAW = np.array([5.2, -3.1, 8.4, 1.2, -6.0, 3.3, 7.1, -2.2])
SHIFTED = RAW * 0.6 + 9.0
NORMED = (SHIFTED - SHIFTED.mean()) / SHIFTED.std()

STATES = {
    "spread": (RAW, "wide spread", "activations at one layer - scales all over"),
    "shifted": (SHIFTED, "mean drift", "a later layer - the whole signal drifted up"),
    "normed": (NORMED, "after normalization", r"$(x-\mu)/\sigma$ - centered at 0, std 1"),
}


def render(name, vals, title, sub):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.09, right=0.96, top=0.90, bottom=0.11)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-0.8, 7.8)
    ax.set_ylim(-8.5, 14.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(INK)
    ax.spines["left"].set_linewidth(2.0)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xticks(range(8))
    ax.set_xticklabels([f"u{i}" for i in range(8)])
    ax.set_ylabel("activation value", fontsize=15, color=INK)
    ax.grid(True, axis="y", color=FAINT, lw=0.8, alpha=0.6)
    ax.axhline(0, color=INK, lw=2.0, zorder=2)

    for i, v in enumerate(vals):
        ax.add_patch(Rectangle((i - 0.32, min(0, v)), 0.64, abs(v),
                               facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                               linewidth=2.6, zorder=3, joinstyle="miter"))
    m, s = float(vals.mean()), float(vals.std())
    ax.axhline(m, color=ORANGE, lw=2.6, linestyle="--", zorder=4)
    ax.text(7.55, m + 0.45, f"mean = {m:.1f}", fontsize=14, color=ORANGE,
            ha="right", fontweight="bold")
    ax.text(7.55, 12.9, f"std = {s:.2f}", fontsize=14, color=INK, ha="right",
            fontweight="bold")

    f.text(0.09, 0.955, title, fontsize=20, color=PRIMARY, fontweight="bold")
    f.text(0.40, 0.958, sub, fontsize=13.5, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp (mean={m:.2f}, std={s:.2f})")


if __name__ == "__main__":
    for n, (v, t, s) in STATES.items():
        render(n, v, t, s)
