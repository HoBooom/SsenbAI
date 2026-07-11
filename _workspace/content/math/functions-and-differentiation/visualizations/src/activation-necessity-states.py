#!/usr/bin/env python3
"""activation-necessity-states — 활성화 함수 필요성 상태 프레임 렌더 (content-schema §6.1).

핵심 통찰: 활성화 함수가 없으면 선형층을 아무리 쌓아도 결국 '하나의 직선'으로
붕괴한다. 같은 2층 신경망에 ReLU를 끼우면 꺾인 곡선을 만들 수 있다.

상태: linear(활성화 없음 — 직선) / relu(ReLU 있음 — 꺾인 곡선) / compare(겹쳐 비교).
같은 가중치 W1,b1,W2를 두 경로에 그대로 쓴다 — 유일한 차이는 활성화의 유무.
실제 함수값을 계산해 그린다(가짜 데이터 아님).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 함수 플롯 — math-track.md §5 renderer 허용).
실행: python3 activation-necessity-states.py → ../frames/activation-necessity-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "activation-necessity-states"

# 입력 1개 -> 은닉 3개 -> 출력 1개, 아주 작은 2층 신경망 (code 블록과 동일 가중치)
W1 = np.array([1.0, 1.0, 1.0])
B1 = np.array([2.0, 0.0, -2.0])
W2 = np.array([1.0, -2.0, 1.3])

A = float(np.dot(W2, W1))   # 붕괴된 유효 기울기 = 0.3
B = float(np.dot(W2, B1))   # 붕괴된 유효 절편  = -0.6

XS = np.linspace(-4.0, 4.0, 400)


def y_linear(xs: np.ndarray) -> np.ndarray:
    # 활성화 없음: W2 @ (W1*x + b1) = (W2·W1)x + (W2·b1) — 하나의 직선
    z = W1[:, None] * xs[None, :] + B1[:, None]
    return W2 @ z


def y_relu(xs: np.ndarray) -> np.ndarray:
    # ReLU 있음: 음수 신호를 차단해 꺾인(piecewise-linear) 곡선을 만든다
    z = np.maximum(0.0, W1[:, None] * xs[None, :] + B1[:, None])
    return W2 @ z


def base_axes():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axhline(0, color=MUTED, linewidth=0.8, alpha=0.5, zorder=0)
    ax.axvline(0, color=MUTED, linewidth=0.8, alpha=0.5, zorder=0)
    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-2.6, 3.2)
    ax.set_xlabel("input  x", fontsize=14, color=INK)
    ax.set_ylabel("output  y", fontsize=14, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    return fig, ax


def save(fig, state: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_linear():
    fig, ax = base_axes()
    ax.plot(XS, y_linear(XS), color=PRIMARY, linewidth=3.0, zorder=3)
    ax.text(0.03, 0.95, "no activation: 3 layers stacked",
            transform=ax.transAxes, fontsize=19, color=INK, fontweight="bold",
            va="top")
    ax.text(0.03, 0.87, f"still ONE straight line:  y = {A:.1f}x - {abs(B):.1f}",
            transform=ax.transAxes, fontsize=16, color=PRIMARY, va="top")
    save(fig, "linear")


def render_relu():
    fig, ax = base_axes()
    yr = y_relu(XS)
    ax.plot(XS, yr, color=PRIMARY, linewidth=3.0, zorder=3)
    # 꺾이는 지점(kink) 표시 — ReLU 각 뉴런이 켜지는 x = -b1/W1 = {-2, 0, 2}
    for kx in [-2.0, 0.0, 2.0]:
        ky = float(y_relu(np.array([kx]))[0])
        ax.plot(kx, ky, marker="o", markersize=9, color=PRIMARY, zorder=4)
    ax.text(0.03, 0.95, "with ReLU between layers",
            transform=ax.transAxes, fontsize=19, color=INK, fontweight="bold",
            va="top")
    ax.text(0.03, 0.87, "bends into a curve (kinks where ReLU switches on)",
            transform=ax.transAxes, fontsize=16, color=PRIMARY, va="top")
    save(fig, "relu")


def render_compare():
    fig, ax = base_axes()
    ax.plot(XS, y_linear(XS), color=MUTED, linewidth=2.4, linestyle="--",
            zorder=2, label="no activation (a line)")
    ax.plot(XS, y_relu(XS), color=PRIMARY, linewidth=3.0, zorder=3,
            label="with ReLU (a curve)")
    ax.text(0.03, 0.95, "same weights, only difference = ReLU",
            transform=ax.transAxes, fontsize=19, color=INK, fontweight="bold",
            va="top")
    ax.legend(loc="lower right", fontsize=14, frameon=False)
    save(fig, "compare")


if __name__ == "__main__":
    print(f"effective collapsed line: y = {A:.1f}x + {B:.1f}")
    render_linear()
    render_relu()
    render_compare()
