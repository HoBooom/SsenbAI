#!/usr/bin/env python3
"""fd-error-ushape-states — 유한차분 오차의 U자형 곡선(h 크기 vs 오차) 3상태.

본문 3.6 "극한은 수학의 언어, 유한차분은 코드의 언어": "h는 무조건 작을수록 좋다"는
오해 해소 — f(x)=x^2, x=2에서 전방차분 (f(x+h)-f(x))/h 와 참값 4의 오차를
h = 1e0 ~ 1e-16 (10배씩 17점)에서 float64로 실측한 로그-로그 곡선.
실측: 큰 h 쪽은 오차 ~ h (근사 오차), h < 1e-8 쪽은 반올림 오차가 다시 커짐,
최저점은 h = 1e-8 (오차 2.4e-8). 실무 통용 범위 1e-4 ~ 1e-6 밴드 표시.
상태:
  big-h   : 오른쪽 가지 강조 — h가 크면 할선이 접선과 멀어짐 (근사 오차)
  small-h : 왼쪽 가지 강조 — h가 너무 작으면 부동소수점 반올림 오차가 지배
  full    : 전체 U자 곡선 + 최저점(1e-8) + 실무 범위(1e-4~1e-6) 밴드
3상태 공통 캔버스(동일 limits, bbox_inches 미사용). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/fd-error-ushape-states.py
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

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "fd-error-ushape-states")
OUT.mkdir(parents=True, exist_ok=True)

# ---- 실측 데이터 (float64) ----
X, TRUE = 2.0, 4.0
HS = np.array([10.0 ** (-k) for k in range(0, 17)])
ERR = np.abs(((X + HS) ** 2 - X**2) / HS - TRUE)
IMIN = int(np.argmin(ERR))            # h = 1e-8, err ≈ 2.43e-8
SPLIT = IMIN                          # 오른쪽 가지: k=0..8, 왼쪽 가지: k=8..16


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(3e-18, 3e0)
    ax.set_ylim(3e-9, 3e1)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xlabel(r"step size $h$  (log scale)", fontsize=15, color=INK)
    ax.set_ylabel(r"error of $\frac{f(x+h)-f(x)}{h}$  vs  $f'(x)=4$",
                  fontsize=15, color=INK)
    ax.grid(True, which="major", color=FAINT, lw=0.8, alpha=0.6)
    f.subplots_adjust(top=0.84)
    f.text(0.5, 0.885, r"$f(x) = x^2$ at $x = 2$, float64 (measured)",
           ha="center", fontsize=13, color=MUTED)
    return f, ax


def curve(ax, idx, color, lw, marker=True, z=3):
    ax.plot(HS[idx], ERR[idx], color=color, lw=lw, zorder=z)
    if marker:
        ax.plot(HS[idx], ERR[idx], "s", color=color, ms=7, zorder=z + 1)


ALL = np.arange(len(HS))
RIGHT = np.arange(0, SPLIT + 1)       # 큰 h 가지
LEFT = np.arange(SPLIT, len(HS))      # 작은 h 가지


def state_big_h():
    f, ax = base()
    curve(ax, ALL, FAINT, 2.0, marker=False, z=2)
    curve(ax, RIGHT, ORANGE, 3.6)
    f.text(0.5, 0.945, "h too BIG: secant drifts from tangent (error grows like h)",
           ha="center", fontsize=17, color=ORANGE, fontweight="bold")
    ax.annotate(r"error $\approx h$", xy=(1e-3, 1.3e-3), xytext=(1e-6, 3e-2),
                fontsize=16, color=ORANGE, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.2))
    f.savefig(OUT / "big-h.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered big-h.webp")


def state_small_h():
    f, ax = base()
    curve(ax, ALL, FAINT, 2.0, marker=False, z=2)
    curve(ax, LEFT, ORANGE, 3.6)
    f.text(0.5, 0.945, "h too SMALL: floating-point rounding takes over",
           ha="center", fontsize=17, color=ORANGE, fontweight="bold")
    ax.annotate("rounding noise", xy=(1e-13, 3.2e-3), xytext=(3e-11, 3e-1),
                fontsize=16, color=ORANGE, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.2))
    f.savefig(OUT / "small-h.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered small-h.webp")


def state_full():
    f, ax = base()
    ax.axvspan(1e-6, 1e-4, color=PRIMARY_FILL, alpha=0.55, zorder=1)
    ax.text(1e-5, 8e0, "commonly tried:\n$10^{-6}$ ~ $10^{-4}$", ha="center",
            va="top", fontsize=13, color=PRIMARY, fontweight="bold")
    curve(ax, ALL, PRIMARY, 3.2)
    ax.plot([HS[IMIN]], [ERR[IMIN]], "o", color=INK, ms=11, zorder=6)
    ax.annotate(r"best here: $h = 10^{-8}$, error $2.4 \times 10^{-8}$",
                xy=(HS[IMIN], ERR[IMIN]), xytext=(2e-15, 9e-9),
                fontsize=14, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.0))
    f.text(0.5, 0.945, "the U curve: both too big and too small hurt",
           ha="center", fontsize=17, color=INK, fontweight="bold")
    f.savefig(OUT / "full.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered full.webp")


if __name__ == "__main__":
    state_big_h()
    state_small_h()
    state_full()
