#!/usr/bin/env python3
"""adam-adaptive-step-states — 파라미터별 gradient 기록과 Adam 보폭 조절 3상태 (4.3).

본문 "Adam은 파라미터마다 보폭을 조절합니다": Adam을 '더 좋은 SGD'로만 외우고
파라미터별 보폭 조절 원리를 놓치는 난점 해소 — 세 파라미터의 최근 gradient 8개
막대 기록을 보여주고, 흔들림이 큰 파라미터는 보폭이 줄고 안정적인 파라미터는
상대적으로 큰 보폭을 유지하는 것을 화살표 길이로 비교.
step 비율은 Adam 직관 그대로 mean/rms(= m-hat / sqrt(v-hat) 단순화) 실제 계산값:
  param A(크게 요동): step 0.01x   param B(작고 일정): step 1.00x
  param C(중간 요동): step 0.52x
상태:
  grad-history : 세 파라미터의 최근 gradient 기록만
  noisy-shrink : param A 강조 — 요동 큼 -> 보폭 축소
  stable-keep  : param B 강조 — 작지만 일정 -> 상대적으로 큰 보폭
3상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/adam-adaptive-step-states.py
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

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "adam-adaptive-step-states"
OUT.mkdir(parents=True, exist_ok=True)

GRADS = {
    "A": [1.6, -1.4, 1.2, -1.7, 1.5, -1.2, 1.6, -1.5],   # 크게 요동
    "B": [0.35, 0.30, 0.40, 0.32, 0.36, 0.30, 0.34, 0.38],  # 작지만 일정
    "C": [0.9, -0.3, 1.1, 0.2, -0.5, 1.0, 0.6, -0.2],    # 중간 요동
}
ROW_Y = {"A": 5.35, "B": 3.45, "C": 1.55}
BAR_X0, BAR_DX, BAR_W = 2.35, 0.46, 0.30
BAR_SCALE = 0.42
STEP_X0 = 7.9
STEP_SCALE = 3.3


def stats(g):
    g = np.array(g)
    mean = g.mean()
    rms = np.sqrt((g**2).mean())
    return mean, rms, abs(mean) / rms


def canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def draw_rows(ax, show_steps, highlight=None):
    ax.text(BAR_X0, 6.33, "recent gradients  (last 8 steps)", fontsize=13,
            color=MUTED, va="center")
    if show_steps:
        ax.text(STEP_X0, 6.33, "Adam step size  (relative)", fontsize=13,
                color=MUTED, va="center")
    for p, g in GRADS.items():
        y0 = ROW_Y[p]
        hl = (p == highlight)
        # 강조 배경 박스
        if hl:
            ax.add_patch(Rectangle((0.45, y0 - 0.82), 11.95, 1.64,
                                   facecolor=ORANGE_FILL, edgecolor=ORANGE,
                                   linewidth=2.6, zorder=1,
                                   joinstyle="miter"))
        ax.text(0.7, y0, f"param {p}", fontsize=16, color=INK,
                fontweight="bold", va="center")
        # 기준선 + gradient 막대
        ax.plot([BAR_X0 - 0.15, BAR_X0 + 7 * BAR_DX + BAR_W + 0.15],
                [y0, y0], color=FAINT, lw=1.4, zorder=2)
        for i, v in enumerate(g):
            x = BAR_X0 + i * BAR_DX
            h = v * BAR_SCALE
            col = PRIMARY if not hl else ORANGE
            ax.add_patch(Rectangle((x, y0 if h >= 0 else y0 + h), BAR_W,
                                   abs(h), facecolor=col, edgecolor=col,
                                   linewidth=0.8, zorder=3,
                                   joinstyle="miter"))
        if show_steps:
            mean, rms, ratio = stats(g)
            ln = max(ratio * STEP_SCALE, 0.10)
            col = ORANGE if hl else PRIMARY
            ax.annotate("", xy=(STEP_X0 + ln, y0), xytext=(STEP_X0, y0),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=4.0,
                                        shrinkA=0, shrinkB=0,
                                        mutation_scale=26), zorder=4)
            ax.text(STEP_X0 + max(ln, 0.55) + 0.25, y0, f"{ratio:.2f}x",
                    fontsize=15, color=col, fontweight="bold", va="center")


def render(name, title, sub, show_steps, highlight):
    f, ax = canvas()
    ax.text(0.7, 6.95, title, fontsize=20, color=PRIMARY, fontweight="bold",
            va="top")
    draw_rows(ax, show_steps, highlight)
    ax.text(0.7, 0.35, sub, fontsize=14, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("grad-history",
           "three parameters, three very different gradient histories",
           "same optimizer, same lr  -  should they all take the same step?",
           False, None)
    render("noisy-shrink",
           "param A swings wildly  ->  Adam shrinks its step",
           "big squared-average (rms) in the denominator  ->  tiny step 0.01x",
           True, "A")
    render("stable-keep",
           "param B is small but steady  ->  Adam keeps a big relative step",
           "consistent direction  ->  mean ~ rms  ->  step stays near 1.00x",
           True, "B")
