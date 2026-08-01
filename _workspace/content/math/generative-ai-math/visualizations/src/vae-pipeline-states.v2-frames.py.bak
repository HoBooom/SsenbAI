#!/usr/bin/env python3
"""vae-pipeline-states — VAE 인코더/샘플/디코더 흐름, 3상태 프레임 (content-schema §6.1).

상태: encode(x -> 인코더 -> latent 분포 q(z|x) 타원)
      sample(그 분포 안에서 z 하나를 뽑음)
      decode(z -> 디코더 -> 복원 x_hat, 원본 x 옆에)
학습 포인트: VAE 인코더의 출력은 "점 하나"가 아니라 "분포"이며,
그 분포에서 뽑은 z를 디코더가 데이터로 되살린다. (9.2 memo ①)

렌더 도구: matplotlib(vizstyle) 다이어그램. 다중 상태 — 고정 캔버스 1280x720
(conversion-spec §6.1), 모든 상태 동일 limits·동일 배치(요소 누적). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/vae-pipeline-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "vae-pipeline-states"
OUT.mkdir(parents=True, exist_ok=True)

# 고정 배치 (xlim 0..16, ylim 0..9)
DATA_BOX = (0.9, 2.1, 5.0, 4.9)      # data space 패널 (x, y, w, h)
LAT_BOX = (10.1, 2.1, 5.0, 4.9)      # latent space 패널
X_PT = (3.0, 4.9)                     # 원본 x
XHAT_PT = (3.75, 4.15)                # 복원 x_hat
MU = (12.6, 4.55)                     # q(z|x) 평균
Z_PT = (13.35, 5.05)                  # 샘플 z
SIG = (1.75, 1.05)                    # 1-sigma 타원 지름(가로, 세로)


def panel(ax, box, label):
    x, y, w, h = box
    ax.add_patch(Rectangle((x, y), w, h, facecolor=CANVAS, edgecolor=INK,
                           linewidth=2.4, joinstyle="miter", zorder=1))
    ax.text(x + w / 2, y - 0.42, label, ha="center", va="top",
            fontsize=15, color=MUTED)


def arrow(ax, p0, p1, color, label=None, above=True, lw=3.2, ls="-", curve=0.0):
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=26,
                        color=color, linewidth=lw, linestyle=ls, zorder=4,
                        connectionstyle=f"arc3,rad={curve}")
    ax.add_patch(a)
    if label:
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        dy = 0.38 if above else -0.52
        ax.text(mx, my + dy + (1.2 * curve * 4), label, ha="center",
                fontsize=15.5, color=color, fontweight="bold")


def q_ellipse(ax, emph=True):
    for k, alpha in [(2, 0.35), (1, 0.8)]:
        e = Ellipse(MU, k * SIG[0], k * SIG[1], facecolor=PRIMARY_FILL,
                    edgecolor=PRIMARY, linewidth=2.8 if emph else 2.0,
                    alpha=alpha, zorder=2)
        ax.add_patch(e)
    ax.plot(*MU, "o", color=PRIMARY, markersize=11, zorder=5)
    ax.text(MU[0] - 0.15, MU[1] - 0.55, r"$\mu$", fontsize=17, color=INK,
            fontweight="bold", ha="center")
    ax.text(MU[0], MU[1] + 1.45, r"$q(z\,|\,x)$", fontsize=17, color=PRIMARY,
            fontweight="bold", ha="center")


def base(title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(8.0, 8.45, title, ha="center", fontsize=25, color=PRIMARY, fontweight="bold")
    ax.text(8.0, 7.85, subtitle, ha="center", fontsize=15.5, color=MUTED)
    panel(ax, DATA_BOX, "data space")
    panel(ax, LAT_BOX, "latent space")
    ax.plot(*X_PT, "s", color=INK, markersize=13, zorder=5)
    ax.text(X_PT[0], X_PT[1] + 0.5, r"$x$", fontsize=18, color=INK,
            fontweight="bold", ha="center")
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name)


# 상태 1 — encode: x -> q(z|x) 분포(점이 아니라 타원)
f, ax = base("1.  encode:  x  ->  q(z | x)",
             "the encoder outputs a distribution, not a single point")
arrow(ax, (6.1, 5.6), (9.9, 5.6), PRIMARY, "encoder", curve=-0.25)
q_ellipse(ax)
save(f, "encode")

# 상태 2 — sample: 분포 안에서 z 하나를 뽑는다
f, ax = base("2.  sample:  z ~ q(z | x)",
             "one draw from the ellipse — a nearby z is also plausible")
arrow(ax, (6.1, 5.6), (9.9, 5.6), FAINT, None, curve=-0.25)
q_ellipse(ax)
ax.plot(*Z_PT, "o", color=ORANGE, markersize=13, zorder=6,
        markeredgecolor=INK, markeredgewidth=1.4)
ax.text(Z_PT[0] + 0.42, Z_PT[1] + 0.3, r"$z$", fontsize=18, color=INK, fontweight="bold")
save(f, "sample")

# 상태 3 — decode: z -> x_hat 복원
f, ax = base("3.  decode:  z  ->  x_hat",
             "the decoder maps the sampled z back to data space")
arrow(ax, (6.1, 5.6), (9.9, 5.6), FAINT, None, curve=-0.25)
q_ellipse(ax, emph=False)
ax.plot(*Z_PT, "o", color=ORANGE, markersize=13, zorder=6,
        markeredgecolor=INK, markeredgewidth=1.4)
ax.text(Z_PT[0] + 0.42, Z_PT[1] + 0.3, r"$z$", fontsize=18, color=INK, fontweight="bold")
arrow(ax, (9.9, 3.0), (6.1, 3.0), PRIMARY, "decoder", above=False, curve=-0.25)
ax.plot(*XHAT_PT, "s", color=CANVAS, markersize=13, zorder=5,
        markeredgecolor=PRIMARY, markeredgewidth=2.6)
ax.text(XHAT_PT[0] + 0.05, XHAT_PT[1] - 0.75, r"$\hat{x}$", fontsize=18,
        color=PRIMARY, fontweight="bold", ha="center")
save(f, "decode")
