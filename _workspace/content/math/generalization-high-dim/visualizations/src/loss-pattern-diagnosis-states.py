#!/usr/bin/env python3
"""loss-pattern-diagnosis-states — 학습 로그 패턴 → 처방 연결 2상태.

본문 11.6 "두 번째 질문 — 틀림의 원인은 편향입니까, 분산입니까?" 직후:
train/val 손실 곡선 패턴(왼쪽 미니 그래프)과 엔지니어의 다음 행동(오른쪽 처방
박스)을 화살표로 연결.
상태:
  high-bias     : 둘 다 높게 붙어 정체 → bigger model / better features
  high-variance : train은 낮고 val만 높음 → more data / weight decay /
                  dropout / early stopping
곡선은 결정론 공식(난수 없음). 2상태 공통 캔버스(bbox_inches 미사용). 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/loss-pattern-diagnosis-states.py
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
                      PRIMARY, PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "loss-pattern-diagnosis-states"
OUT.mkdir(parents=True, exist_ok=True)

E = np.linspace(0, 30, 200)
CURVES = {
    "high-bias": {
        "train": 0.95 + 0.55 * np.exp(-E / 6),
        "val": 1.02 + 0.55 * np.exp(-E / 6),
        "title": "pattern 1: both stay high",
        "diag": "high bias  (underfitting)",
        "rx": ["bigger model", "better features", "train longer"],
        "note": "train and val flat and high,\nsmall gap",
    },
    "high-variance": {
        "train": 0.12 + 1.38 * np.exp(-E / 5),
        "val": 0.45 + 1.30 * np.exp(-E / 6) + 0.0011 * E**2,
        "title": "pattern 2: train low, val high",
        "diag": "high variance  (overfitting)",
        "rx": ["more data / augmentation", "weight decay, dropout",
               "early stopping"],
        "note": "train near zero, val rises -\nlarge gap",
    },
}


def render(name, cfg):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)

    # 왼쪽: 미니 손실 곡선
    ax = f.add_axes([0.08, 0.14, 0.44, 0.68])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 1.9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=11, width=1.2)
    ax.set_xlabel("epoch", fontsize=13, color=INK)
    ax.set_ylabel("loss", fontsize=13, color=INK)
    ax.grid(True, color=FAINT, lw=0.8, alpha=0.6)
    ax.plot(E, cfg["train"], color=MUTED, lw=3.2)
    ax.plot(E, cfg["val"], color=PRIMARY, lw=3.2)
    tr_end = float(cfg["train"][-1])
    va_end = float(cfg["val"][-1])
    tr_y = tr_end + 0.07 if tr_end < 0.3 else tr_end - 0.16
    ax.text(28.2, tr_y, "train", fontsize=13, color=MUTED,
            fontweight="bold", ha="right")
    ax.text(28.2, va_end + 0.08, "val", fontsize=13, color=PRIMARY,
            fontweight="bold", ha="right")
    ax.text(1.2, 1.72, cfg["note"], fontsize=12, color=INK, va="top")

    # 오른쪽: 진단 + 처방 박스 (figure 좌표 axes)
    ax2 = f.add_axes([0.55, 0.10, 0.43, 0.76])
    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.add_patch(Rectangle((0.6, 7.0), 8.8, 1.9, facecolor=ORANGE_FILL,
                            edgecolor=ORANGE, linewidth=3.0, zorder=2,
                            joinstyle="miter"))
    ax2.text(5.0, 7.95, cfg["diag"], ha="center", va="center", fontsize=17,
             color=INK, fontweight="bold", zorder=3)
    ax2.add_patch(FancyArrowPatch((5.0, 6.85), (5.0, 5.65),
                                  arrowstyle="-|>", color=INK, lw=3.0,
                                  mutation_scale=24))
    ax2.add_patch(Rectangle((0.6, 1.6), 8.8, 4.0, facecolor="#ffffff",
                            edgecolor=INK, linewidth=2.8, zorder=2,
                            joinstyle="miter"))
    ax2.text(5.0, 5.0, "what to try", ha="center", fontsize=13, color=MUTED,
             fontweight="bold", zorder=3)
    for i, rx in enumerate(cfg["rx"]):
        ax2.text(1.2, 4.3 - i * 0.95, f"- {rx}", fontsize=14.5, color=INK,
                 zorder=3)

    f.text(0.08, 0.90, cfg["title"], fontsize=21, color=PRIMARY,
           fontweight="bold")
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    for n, c in CURVES.items():
        render(n, c)
