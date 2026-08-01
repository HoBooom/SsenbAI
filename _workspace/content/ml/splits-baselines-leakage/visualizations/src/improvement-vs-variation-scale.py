#!/usr/bin/env python3
"""improvement-vs-variation-scale — mean diff vs variation vs business floor (single frame).

state: compare.
Three horizontal bars on one shared axis:
  model gain      = 0.003   (flagged: shortest)
  seed std        = 0.012
  business floor  = 0.010
gain < seed std  AND  gain < business threshold  ->  verdict "hold conclusion".
ORANGE flags the gain bar.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
단일 1280x720 프레임, bbox_inches 미사용.
실행: .venv/bin/python improvement-vs-variation-scale.py
     → ../frames/improvement-vs-variation-scale/compare.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "improvement-vs-variation-scale"

AXMAX = 0.014
PX0, PX1 = 5.2, 14.2            # bar axis start/end


def blen(v):
    return v / AXMAX * (PX1 - PX0)


BARS = [
    # label, value, y, fill, edge, txt, flag
    (L("모델 개선폭", "model gain"),     0.003, 6.0, ORANGE_FILL,  ORANGE,  ORANGE,  True),
    (L("seed 표준편차", "seed std"),      0.012, 4.35, PRIMARY_FILL, PRIMARY, PRIMARY, False),
    (L("현업 임계값", "biz threshold"),  0.010, 2.7, CANVAS,       INK,     INK,     False),
]
BH = 1.05


def render():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    # 제목
    ax.text(8.0, 8.45, L("개선폭 vs 변동 vs 현업 기준선",
                         "Improvement vs variation vs business floor"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(8.0, 7.82, L("개선폭이 잡음과 임계값보다 큽니까?",
                         "is the gain bigger than the noise and the threshold?"),
            ha="center", va="center", fontsize=13.5, color=MUTED, fontweight="bold")

    # axis baseline + ticks
    ybase = 1.85
    ax.plot([PX0, PX1], [ybase, ybase], color=INK, lw=2.2, zorder=3)
    t = 0.0
    while t <= AXMAX + 1e-9:
        xx = PX0 + t / AXMAX * (PX1 - PX0)
        ax.plot([xx, xx], [ybase, ybase - 0.14], color=INK, lw=1.8, zorder=3)
        ax.text(xx, ybase - 0.42, f"{t:.3f}", ha="center", va="center",
                fontsize=11, color=MUTED, fontweight="bold")
        t = round(t + 0.002, 3)
    ax.text((PX0 + PX1) / 2, ybase - 0.75, L("정확도 차이 (같은 축척)",
                                             "accuracy difference (same scale)"),
            ha="center", va="center", fontsize=13, color=INK, fontweight="bold")

    # bars
    for label, val, y, fill, edge, txt, flag in BARS:
        w = blen(val)
        lw = 3.4 if flag else 2.6
        ax.add_patch(Rectangle((PX0, y), w, BH, facecolor=fill, edgecolor=edge,
                               linewidth=lw, zorder=3, joinstyle="miter"))
        ax.text(PX0 - 0.3, y + BH / 2, label, ha="right", va="center",
                fontsize=16, color=edge, fontweight="bold")
        ax.text(PX0 + w + 0.25, y + BH / 2, f"{val:.3f}", ha="left", va="center",
                fontsize=16, color=txt, fontweight="bold")

    # reference verticals: std and threshold lines dropping through gain bar
    x_std = PX0 + blen(0.012)
    x_thr = PX0 + blen(0.010)
    ax.plot([x_thr, x_thr], [ybase, 7.3], color=INK, lw=1.4,
            linestyle=(0, (4, 3)), zorder=2)
    ax.text(x_thr, 7.42, L("임계값", "threshold"), ha="center", va="bottom",
            fontsize=11.5, color=INK, fontweight="bold")
    ax.plot([x_std, x_std], [ybase, 7.3], color=PRIMARY, lw=1.4,
            linestyle=(0, (4, 3)), zorder=2)
    ax.text(x_std, 7.42, "std", ha="center", va="bottom",
            fontsize=11.5, color=PRIMARY, fontweight="bold")

    # flags
    ax.text(8.0, 0.75, L("개선폭 < std   그리고   개선폭 < 임계값",
                         "gain < std   and   gain < threshold"),
            ha="center", va="center", fontsize=17, color=ORANGE, fontweight="bold")
    ax.text(8.0, 0.28, L("판정:  결론 보류", "verdict:  hold conclusion"),
            ha="center", va="center", fontsize=19, color=ORANGE, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "compare.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print("rendered compare.webp")


if __name__ == "__main__":
    render()
