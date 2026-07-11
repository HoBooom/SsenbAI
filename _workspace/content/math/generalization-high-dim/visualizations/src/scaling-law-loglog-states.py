#!/usr/bin/env python3
"""scaling-law-loglog-states — scaling law 축 스케일 2상태 프레임 렌더 (content-schema §6.1).

같은 (데이터 크기 N, 손실 L) 데이터를 좌표축 스케일만 바꿔 두 상태로 비교한다.
상태:
  - linear-axes : 선형 축 — 곡선이 빠르게 평평해져(plateau) 숨은 규칙이 잘 안 보인다.
  - loglog-axes : log-log 축 — 완벽한 직선으로 펴져 거듭제곱 법칙이 명확히 드러난다.

거듭제곱 법칙 L = a * N^(-alpha) 을 실제로 계산해 그린다(가짜 좌표 아님).
관측 노이즈는 고정 시드로 재현 가능하게 준다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 scaling-law-loglog-states.py  → ../frames/scaling-law-loglog-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "scaling-law-loglog-states"

A_TRUE = 8.0       # 계수 a
ALPHA_TRUE = 0.15  # 거듭제곱 지수 alpha


def make_data() -> tuple[np.ndarray, np.ndarray, float, float]:
    """거듭제곱 법칙 L = a * N^(-alpha) + 2% 관측 노이즈 (고정 시드)."""
    rng = np.random.default_rng(0)
    N = np.logspace(2, 7, 12)  # 데이터 크기 100 ~ 1000만, 12점
    L = A_TRUE * N ** (-ALPHA_TRUE)
    L = L * rng.lognormal(0.0, 0.02, size=N.size)  # 관측 노이즈
    # log-log 공간 선형회귀로 직선(=거듭제곱) 복원
    slope, intercept = np.polyfit(np.log(N), np.log(L), 1)
    return N, L, -slope, float(np.exp(intercept))


def _style_axes(ax) -> None:
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)


def render(state: str) -> None:
    N, L, alpha_hat, a_hat = make_data()
    Nfit = np.logspace(2, 7, 200)
    Lfit = a_hat * Nfit ** (-alpha_hat)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.plot(Nfit, Lfit, color=INK, linewidth=2.2, zorder=1, alpha=0.9)
    ax.scatter(N, L, s=90, color=PRIMARY, zorder=3, edgecolor=CANVAS, linewidth=1.2)

    if state == "loglog-axes":
        ax.set_xscale("log")
        ax.set_yscale("log")
        title = "log-log axes"
        sub = r"$\log L = \log a - \alpha \log N$  (straight line)"
    else:
        title = "linear axes"
        sub = r"$L = a\,N^{-\alpha}$  (looks like it flattens out)"

    ax.text(0.03, 0.94, title, transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, sub, transform=ax.transAxes, fontsize=14, color=MUTED)

    ax.set_xlabel("N  (dataset size)", fontsize=13, color=INK)
    ax.set_ylabel("L  (loss)", fontsize=13, color=INK)
    _style_axes(ax)
    ax.grid(True, which="both", color=MUTED, alpha=0.15, linewidth=0.8)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (alpha_hat={alpha_hat:.4f}, a_hat={a_hat:.4f})")


if __name__ == "__main__":
    for st in ["linear-axes", "loglog-axes"]:
        render(st)
