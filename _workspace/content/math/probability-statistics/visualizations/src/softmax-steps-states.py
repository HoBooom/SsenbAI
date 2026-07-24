#!/usr/bin/env python3
"""softmax-steps-states — logit → 지수 변환 → 정규화 3상태 프레임.

상태: logits([4.5,1.5,1.0] — 아직 확률 아님) / exp(e^z = [90.0,4.5,2.7] — 모두 양수,
간격 증폭) / normalize(합으로 나눠 [0.926,0.046,0.028] — 합 1인 분포).
학습 포인트: softmax를 '그냥 확률로 바꾸는 함수'로 외우지 않고 양수화·총합 1 정규화
두 단계로 읽기. 상태별 y 스케일이 다른 것이 내용의 핵심(값의 크기 변화)이므로
각 상태 개별 ylim + 고정 캔버스 저장.

실행: tools/viz/.venv/bin/python softmax-steps-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "softmax-steps-states"
OUT.mkdir(parents=True, exist_ok=True)

Z = np.array([4.5, 1.5, 1.0])
E = np.exp(Z)                 # [90.02, 4.48, 2.72]
P = E / E.sum()               # [0.926, 0.046, 0.028]
NAMES = ["cat", "dog", "bird"]
X = np.arange(3)


def base_axes(ylabel):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=12)
    ax.set_xticks(X)
    ax.set_xticklabels(NAMES, fontsize=14)
    ax.set_xlim(-0.8, 2.8)
    ax.set_ylabel(ylabel, fontsize=13, color=INK)
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name + ".webp")


def render_logits():
    f, ax = base_axes("logit  z")
    ax.bar(X, Z, width=0.5, color=PRIMARY, edgecolor=INK, linewidth=2.4)
    for i, v in enumerate(Z):
        ax.text(i, v + 0.1, f"{v:.1f}", ha="center", va="bottom",
                fontsize=16, color=INK, fontweight="bold")
    ax.text(0.03, 0.94, "step 0 - raw scores (logits):  not probabilities",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "sum = 7.0 (not 1),  could even be negative",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_ylim(0, 5.6)
    save(f, "logits")


def render_exp():
    f, ax = base_axes("e^z")
    ax.bar(X, E, width=0.5, color=PRIMARY, edgecolor=INK, linewidth=2.4)
    for i, v in enumerate(E):
        ax.text(i, v + 2.0, f"{v:.2f}", ha="center", va="bottom",
                fontsize=16, color=INK, fontweight="bold")
    ax.annotate("exp keeps order,\nmakes everything positive,\nwidens the gaps",
                xy=(0.28, 60), xytext=(1.0, 62),
                fontsize=14, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    ax.text(0.03, 0.94, "step 1 - exponentiate:  e^z",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "sum = 90.02 + 4.48 + 2.72 = 97.22",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_ylim(0, 125)
    save(f, "exp")


def render_normalize():
    f, ax = base_axes("P(class)")
    ax.bar(X, P, width=0.5, color=PRIMARY, edgecolor=INK, linewidth=2.4)
    for i, v in enumerate(P):
        ax.text(i, v + 0.02, f"{v:.3f}", ha="center", va="bottom",
                fontsize=16, color=INK, fontweight="bold")
    ax.axhline(1.0, color=FAINT, linewidth=1.6, linestyle="--")
    ax.text(2.65, 1.015, "1.0", ha="right", va="bottom", fontsize=12, color=MUTED)
    ax.text(0.03, 0.94, "step 2 - divide by the sum:  a distribution",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87,
            "each e^z / 97.22  ->  all >= 0  and  0.926 + 0.046 + 0.028 = 1",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_ylim(0, 1.30)
    save(f, "normalize")


if __name__ == "__main__":
    render_logits()
    render_exp()
    render_normalize()
