#!/usr/bin/env python3
"""diffusion-training-flow-states — diffusion 학습도 손실 최소화 3상태 (4.6).

본문 "diffusion 모델도 결국 노이즈 예측 손실을 낮춥니다": diffusion을 신비한
생성 절차로만 보고 학습은 익숙한 손실 최소화라는 점을 놓치는 난점 해소 —
(1) 깨끗한 이미지에 노이즈를 섞고, (2) 모델이 그 노이즈를 예측하고,
(3) 실제-예측 노이즈 차이로 손실을 만들어 AdamW로 갱신하는 흐름을 단계 강조.
이미지·노이즈는 6x6 격자(결정론 패턴)로 표현. 상태마다 현재 단계만 진하게.
상태:
  add-noise : clean x0 + noise eps -> noisy x_t
  predict   : noisy x_t -> model -> predicted eps-hat
  update    : loss = |eps - eps-hat|^2 -> gradient -> AdamW step
3상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/diffusion-training-flow-states.py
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

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY,
                      PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "diffusion-training-flow-states"
OUT.mkdir(parents=True, exist_ok=True)

N, CELL = 6, 0.24
rng = np.random.default_rng(3)
CLEAN = np.zeros((N, N))
for i in range(N):          # 단순한 결정론 패턴(대각 그라데이션)
    for j in range(N):
        CLEAN[i, j] = (i + j) / (2 * N - 2)
EPS = rng.uniform(-1, 1, size=(N, N)).round(2)      # '실제 노이즈'
EPS_HAT = (EPS + rng.normal(0, 0.12, size=(N, N))).clip(-1, 1)  # 예측(거의 비슷)
NOISY = (CLEAN + 0.55 * EPS).clip(0, 1.3)


def canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def img(ax, x0, y0, data, label, active, noise=False):
    """6x6 격자 이미지 — active=False면 옅게. noise=True면 +/- 노이즈 셀."""
    for i in range(N):
        for j in range(N):
            v = data[i, j]
            if noise:  # 노이즈: 부호를 파랑/주황 옅은 채움으로
                face = PRIMARY if v > 0.35 else ("#ffffff" if v > -0.35 else ORANGE)
                alpha = (0.75 if active else 0.22)
            else:      # 이미지: 밝기를 블루 톤으로
                face = PRIMARY
                alpha = (0.15 + 0.7 * min(max(v, 0), 1)) if active else 0.12
            ax.add_patch(Rectangle((x0 + j * CELL, y0 + (N - 1 - i) * CELL),
                                   CELL, CELL, facecolor=face, alpha=alpha,
                                   edgecolor=INK if active else FAINT,
                                   linewidth=1.2, zorder=3,
                                   joinstyle="miter"))
    ax.text(x0 + N * CELL / 2, y0 - 0.22, label, ha="center", va="top",
            fontsize=13, color=INK if active else MUTED,
            fontweight="bold" if active else "normal")


def box(ax, cx, cy, w, h, text, active, fs=13):
    edge = PRIMARY if active else FAINT
    face = PRIMARY_FILL if active else "#ffffff"
    tcol = PRIMARY if active else MUTED
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=edge, linewidth=2.6, zorder=3,
                           joinstyle="miter"))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=tcol,
            fontweight="bold", zorder=4)


def arrow(ax, x0, y0, x1, y1, active, lw=2.8):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>",
                                color=INK if active else FAINT, lw=lw,
                                shrinkA=4, shrinkB=4, mutation_scale=20),
                zorder=4)


def op(ax, x, y, ch, active):
    ax.text(x, y, ch, ha="center", va="center", fontsize=26,
            color=INK if active else FAINT, fontweight="bold")


def render(name, title, sub, stage):
    f, ax = canvas()
    ax.text(0.55, 6.9, title, fontsize=19, color=PRIMARY, fontweight="bold",
            va="top")
    ax.text(0.55, 6.35, sub, fontsize=13.5, color=MUTED, va="top")

    a1 = stage >= 0  # row1은 항상 그려지되, 현재 단계만 진하게
    row1 = (stage == 0)
    row2 = (stage == 1)
    row3 = (stage == 2)

    # row 1: clean + eps = noisy   (y0 = 4.15)
    y1 = 4.15
    img(ax, 1.0, y1, CLEAN, "clean image  x0", row1)
    op(ax, 2.85, y1 + 0.72, "+", row1)
    img(ax, 3.25, y1, EPS, "noise  eps", row1, noise=True)
    op(ax, 5.1, y1 + 0.72, "=", row1)
    img(ax, 5.5, y1, NOISY, "noisy image  x_t", row1 or row2)

    # row 2: noisy -> model -> eps-hat  (y = 4.87 중심 오른쪽으로)
    arrow(ax, 7.05, y1 + 0.72, 7.85, y1 + 0.72, row2)
    box(ax, 8.85, y1 + 0.72, 1.85, 0.95, "model", row2, fs=15)
    arrow(ax, 9.8, y1 + 0.72, 10.6, y1 + 0.72, row2)
    img(ax, 10.75, y1, EPS_HAT, "predicted  eps-hat", row2, noise=True)

    # row 3: loss -> gradient -> AdamW step  (y = 1.5)
    y3 = 1.5
    box(ax, 3.1, y3, 4.0, 1.0, "loss = | eps - eps-hat |$^2$", row3, fs=15)
    arrow(ax, 5.15, y3, 5.95, y3, row3)
    box(ax, 7.0, y3, 1.9, 1.0, "gradient", row3, fs=14)
    arrow(ax, 8.0, y3, 8.8, y3, row3)
    box(ax, 9.95, y3, 2.2, 1.0, "AdamW step", row3, fs=14)
    # eps, eps-hat에서 loss로 내려오는 연결(3단계에서만 진하게)
    arrow(ax, 4.0, y1 - 0.45, 3.1, y3 + 0.55, row3, lw=2.2)
    arrow(ax, 11.45, y1 - 0.45, 4.6, y3 + 0.55, row3, lw=2.2)

    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("add-noise",
           "step 1  -  mix a known noise into a clean image",
           "we KNOW the answer eps, because we mixed it in ourselves",
           0)
    render("predict",
           "step 2  -  the model tries to guess that noise",
           "input: noisy image x_t   ->   output: predicted noise eps-hat",
           1)
    render("update",
           "step 3  -  a plain loss, a plain gradient, a plain AdamW step",
           "exactly the familiar loop: loss -> gradient -> optimizer step",
           2)
