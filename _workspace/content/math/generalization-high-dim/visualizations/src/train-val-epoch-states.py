#!/usr/bin/env python3
"""train-val-epoch-states — epoch에 따른 train/val 손실 곡선 3상태 (content-schema §6.1).

본문 11.1 "문제의 시작": epoch가 늘어날 때 train loss는 계속 내려가고 val loss는
내려가다 반등하는 두 곡선. 결정론 공식 곡선(난수 없음):
  train(e) = 0.15 + 2.0 * exp(-e/5)
  val(e)   = 0.30 + 2.0 * exp(-e/5) + 0.0016 * e^2
상태:
  early   : 학습 초반(0~6 epoch) 강조 — 두 손실이 함께 내려감
  best    : val 최저점(epoch 12, val=0.71) 강조 — 최적 지점
  overfit : 최저점 이후 구간 음영 — train은 계속 내려가고 val은 반등, gap 벌어짐
3상태 공통 캔버스(동일 limits, bbox_inches 미사용 — 다중 상태 크기 고정).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/train-val-epoch-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "train-val-epoch-states"
OUT.mkdir(parents=True, exist_ok=True)

E = np.linspace(0, 30, 301)
TRAIN = 0.15 + 2.0 * np.exp(-E / 5)
VAL = 0.30 + 2.0 * np.exp(-E / 5) + 0.0016 * E**2
IBEST = int(np.argmin(VAL))
EBEST, VBEST = float(E[IBEST]), float(VAL[IBEST])   # epoch 12.2, val 0.712


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.09, right=0.96, top=0.90, bottom=0.11)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 2.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xlabel("epoch", fontsize=15, color=INK)
    ax.set_ylabel("loss", fontsize=15, color=INK)
    ax.grid(True, color=FAINT, lw=0.8, alpha=0.6)
    ax.plot(E, TRAIN, color=MUTED, lw=3.4, zorder=3)
    ax.plot(E, VAL, color=PRIMARY, lw=3.4, zorder=4)
    ax.text(26.2, 0.15, "train", fontsize=16, color=MUTED, fontweight="bold",
            ha="left", va="bottom")
    ax.text(26.2, 1.75, "val", fontsize=16, color=PRIMARY, fontweight="bold",
            ha="left", va="bottom")
    return f, ax


def title(f, main, sub):
    f.text(0.09, 0.955, main, fontsize=21, color=PRIMARY, fontweight="bold")
    f.text(0.42, 0.958, sub, fontsize=13.5, color=MUTED)


def state_early():
    f, ax = base()
    ax.axvspan(0, 6, color=PRIMARY_FILL, alpha=0.55, zorder=1)
    ax.text(3.0, 2.42, "both falling", fontsize=14, color=INK,
            ha="center", fontweight="bold")
    title(f, "early training", "train and val both decrease - model learns real patterns")
    f.savefig(OUT / "early.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


def state_best():
    f, ax = base()
    ax.axvline(EBEST, color=INK, lw=2.0, linestyle="--", alpha=0.8, zorder=2)
    ax.plot([EBEST], [VBEST], "o", ms=13, color=ORANGE, zorder=6,
            markeredgecolor=INK, markeredgewidth=2.0)
    ax.text(EBEST, 2.42, f"best epoch = {EBEST:.0f}", fontsize=14, color=INK,
            ha="center", fontweight="bold")
    ax.annotate(f"val min = {VBEST:.2f}", xy=(EBEST, VBEST),
                xytext=(EBEST + 4.2, VBEST + 0.45), fontsize=13.5, color=INK,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.0))
    title(f, "sweet spot", "val loss reaches its minimum - save this model")
    f.savefig(OUT / "best.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


def state_overfit():
    f, ax = base()
    ax.axvspan(EBEST, 30, color=FAINT, alpha=0.45, zorder=1)
    ax.axvline(EBEST, color=INK, lw=2.0, linestyle="--", alpha=0.8, zorder=2)
    # gap 화살표: epoch 27에서 train-val 사이
    e0 = 27.0
    t0 = 0.15 + 2.0 * np.exp(-e0 / 5)
    v0 = 0.30 + 2.0 * np.exp(-e0 / 5) + 0.0016 * e0**2
    ax.annotate("", xy=(e0, v0 - 0.03), xytext=(e0, t0 + 0.03),
                arrowprops=dict(arrowstyle="<|-|>", color=ORANGE, lw=3.0))
    ax.text(e0 - 0.6, (t0 + v0) / 2, "gap", fontsize=15, color=ORANGE,
            ha="right", va="center", fontweight="bold")
    ax.text((EBEST + 30) / 2, 2.42, "overfitting", fontsize=14, color=INK,
            ha="center", fontweight="bold")
    title(f, "past the sweet spot", "train keeps falling but val rises again - the gap widens")
    f.savefig(OUT / "overfit.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


if __name__ == "__main__":
    state_early()
    state_best()
    state_overfit()
    print(f"rendered 3 states (best epoch={EBEST:.1f}, val min={VBEST:.3f}, "
          f"train at best={0.15 + 2.0 * np.exp(-EBEST / 5):.3f})")
