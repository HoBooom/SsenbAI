#!/usr/bin/env python3
"""ai-common-functions — AI가 주로 쓰는 함수 4상태 (ReLU/sigmoid/softmax/GELU).

3.1 "인공지능이 주로 쓰는 함수들" 신설 구간용(사용자 지시): 각 함수의 **수식을
프레임 안에** 크게 넣고(본문 텍스트의 수식 서술 최소화), 상태 버튼으로 전환해
공간을 아낀다. 언제/왜 쓰는지는 body_md가 담당 — 프레임에는 짧은 영문 태그만.

상태:
  relu    : ReLU(x)=max(0,x) 곡선 + 원점 꺾임 — "hidden layers default"
  sigmoid : sigma(x)=1/(1+e^-x) 곡선 + 0/1 점근선 — "binary probability"
  softmax : 실측 막대 변환 z=[2.0,1.0,0.1] → p=[0.66,0.24,0.10] (합 1) — "multi-class"
  gelu    : GELU(x)=x*Phi(x) 곡선 + ReLU 점선 대조 — "transformers / LLMs"

수치 전부 실계산(scipy 불사용 — erf는 math.erf 벡터화). 전 상태 동일 픽셀
캔버스(풀블리드 + bbox_inches 미사용). vizstyle 팔레트, 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/ai-common-functions.py
"""
import math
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "ai-common-functions"


def new_fig():
    f = plt.figure(figsize=(9.6, 6.4), dpi=110)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.02, 0.02, 0.96, 0.96])  # 풀블리드 — 상태 간 픽셀 크기 고정
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    return f, ax


def save(f, state):
    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=110)
    plt.close(f)
    print(f"rendered {state}.webp")


def curve_frame(state, formula, tag, fn, ylim, extras=None, sub_formula=None):
    """곡선형 상태 공통 — 상단 수식(+보조 수식)·중앙 곡선·하단 태그."""
    f, ax = new_fig()
    x0, x1 = -4.0, 4.0
    y0, y1 = ylim
    for gx in range(int(x0), int(x1) + 1):
        ax.plot([gx, gx], [y0, y1], color=FAINT, lw=1.0, zorder=0)
    ax.plot([x0 - 0.3, x1 + 0.3], [0, 0], color=MUTED, lw=1.8, zorder=1)
    ax.plot([0, 0], [y0, y1], color=MUTED, lw=1.8, zorder=1)

    xs = np.linspace(x0, x1, 601)
    ax.plot(xs, fn(xs), color=PRIMARY, lw=3.6, zorder=3)
    if extras:
        extras(ax, xs)

    head = y1 + (y1 - y0) * (0.42 if sub_formula else 0.30)
    ax.text((x0 + x1) / 2, head, formula, ha="center", va="top", fontsize=21,
            color=INK, fontweight="bold")
    if sub_formula:
        ax.text((x0 + x1) / 2, head - (y1 - y0) * 0.14, sub_formula,
                ha="center", va="top", fontsize=14.5, color=MUTED,
                fontweight="bold")
    ax.text((x0 + x1) / 2, y0 - (y1 - y0) * 0.13, tag, ha="center", va="top",
            fontsize=14, color=MUTED, fontweight="bold")
    ax.set_xlim(x0 - 0.5, x1 + 0.5)
    ax.set_ylim(y0 - (y1 - y0) * 0.22, head + (y1 - y0) * 0.06)
    save(f, state)


def relu():
    def extras(ax, xs):
        ax.plot(0, 0, marker="o", markersize=11, color=PRIMARY,
                markeredgecolor=INK, markeredgewidth=1.8, zorder=4)
    curve_frame("relu", r"$\mathrm{ReLU}(x) = \max(0,\, x)$",
                "hidden layers default - cheap, gradient flows",
                lambda x: np.maximum(0.0, x), (-1.2, 4.0), extras)


def sigmoid_fn(x):
    return 1.0 / (1.0 + np.exp(-x))


def sigmoid():
    def extras(ax, xs):
        for yv in (0.0, 1.0):
            ax.plot([-4, 4], [yv, yv], color=MUTED, lw=1.4, ls=(0, (5, 4)),
                    zorder=2)
        ax.text(3.85, 1.06, "1", fontsize=13, color=MUTED, fontweight="bold",
                ha="right")
        ax.plot(0, 0.5, marker="o", markersize=10, color=PRIMARY,
                markeredgecolor=INK, markeredgewidth=1.8, zorder=4)
    curve_frame("sigmoid", r"$\sigma(x) = \dfrac{1}{1 + e^{-x}}$",
                "squashes to 0~1 - binary probability output",
                sigmoid_fn, (-0.35, 1.35), extras)


def gelu():
    PHI = np.vectorize(lambda t: 0.5 * (1.0 + math.erf(t / math.sqrt(2.0))))

    def extras(ax, xs):
        ax.plot(xs, np.maximum(0.0, xs), color=MUTED, lw=2.0, ls=(0, (5, 4)),
                zorder=2)
        ax.text(2.15, 3.15, "ReLU", fontsize=13, color=MUTED, fontweight="bold")
        ax.text(3.1, 1.9, "GELU", fontsize=14, color=PRIMARY, fontweight="bold")
    curve_frame("gelu", r"$\mathrm{GELU}(x) = x \cdot \Phi(x)$",
                "smooth ReLU - transformers / LLMs",
                lambda x: x * PHI(x), (-1.2, 4.0), extras,
                sub_formula=(r"$\Phi(x) = P(Z \leq x),\;\; Z \sim \mathcal{N}(0,1)$"
                             "   (standard normal CDF)"))


def softmax():
    z = np.array([2.0, 1.0, 0.1])
    p = np.exp(z) / np.exp(z).sum()
    assert abs(p.sum() - 1.0) < 1e-12

    f, ax = new_fig()
    # 좌: 입력 로짓 막대 / 우: 확률 막대(합 1)
    def bars(cx, vals, color, labels, title, vmax):
        w = 0.62
        for i, v in enumerate(vals):
            x = cx + (i - 1) * 1.0
            ax.add_patch(Rectangle((x - w / 2, 0), w, v / vmax * 2.6,
                                   facecolor=color, edgecolor=INK, lw=1.8,
                                   joinstyle="miter", zorder=3))
            ax.text(x, v / vmax * 2.6 + 0.14, labels[i], ha="center",
                    fontsize=14, color=INK, fontweight="bold")
        ax.plot([cx - 1.8, cx + 1.8], [0, 0], color=INK, lw=2.0, zorder=2)
        ax.text(cx, -0.42, title, ha="center", fontsize=14, color=MUTED,
                fontweight="bold")

    bars(-2.6, z, "#ffffff", [f"{v:.1f}" for v in z], "logits  z", 2.0)
    bars(2.6, p, PRIMARY_FILL, [f"{v:.2f}" for v in p], "probabilities  (sum = 1)", 2.0 / 2.0)
    ax.annotate("", xy=(0.95, 1.3), xytext=(-0.95, 1.3),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=3.0), zorder=4)

    ax.text(0.0, 4.35, r"$\mathrm{softmax}(z)_i = \dfrac{e^{z_i}}{\sum_j e^{z_j}}$",
            ha="center", va="top", fontsize=21, color=INK, fontweight="bold")
    ax.text(0.0, -1.05, "multi-class probabilities - last layer",
            ha="center", va="top", fontsize=14, color=MUTED, fontweight="bold")
    ax.set_xlim(-4.7, 4.7)
    ax.set_ylim(-1.5, 4.5)
    save(f, "softmax")


if __name__ == "__main__":
    relu()
    sigmoid()
    softmax()
    gelu()
