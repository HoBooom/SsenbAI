#!/usr/bin/env python3
"""bias-variance-fits-states — bias-variance tradeoff 2상태 프레임 렌더 (content-schema §6.1).

상태:
  high-bias     : 저차 다항식(degree 1). 여러 리샘플 데이터셋의 fit이 서로 비슷하지만(low
                  variance) 참 함수에서 체계적으로 벗어남(high bias).
  high-variance : 고차 다항식(degree 9). fit들이 서로 크게 요동침(high variance)지만
                  평균적으로는 참 함수에 붙음(low bias).

참 함수 f(x)=sin(2*pi*x) 위에서 실제로 노이즈 데이터셋을 여러 번 리샘플해 다항식 fit을
겹쳐 그린다(가짜 곡선 아님). 고정 시드로 재현 가능.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 bias-variance-fits-states.py  → ../frames/bias-variance-fits-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "bias-variance-fits-states"

N = 20          # 데이터셋 하나의 점 개수
N_FITS = 18     # 겹쳐 그릴 fit(리샘플 데이터셋) 개수
NOISE = 0.3     # 관측 노이즈 표준편차
X0 = 0.7        # 코드 블록이 bias/variance를 재는 지점 (표시용 세로 안내선)

STATES = {
    "high-bias": {"degree": 1, "note": "degree 1  -  high bias, low variance"},
    "high-variance": {"degree": 9, "note": "degree 9  -  low bias, high variance"},
}


def true_f(x: np.ndarray) -> np.ndarray:
    return np.sin(2 * np.pi * x)


def render(state: str, degree: int, note: str) -> None:
    rng = np.random.default_rng(0)          # 고정 시드 — 두 상태가 같은 데이터셋을 본다
    xs = np.linspace(0.0, 1.0, 300)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 여러 리샘플 데이터셋에 각각 fit 한 곡선을 반투명으로 겹쳐 그린다
    first_data = None
    for i in range(N_FITS):
        x = rng.uniform(0, 1, N)
        y = true_f(x) + rng.normal(0, NOISE, N)
        if i == 0:
            first_data = (x, y)
        coef = np.polyfit(x, y, degree)
        ax.plot(xs, np.polyval(coef, xs), color=PRIMARY, linewidth=1.4,
                alpha=0.22, zorder=2)

    # 대표 데이터셋 한 벌을 옅은 점으로 표시(데이터가 어떻게 생겼는지)
    ax.scatter(first_data[0], first_data[1], s=26, color=MUTED, alpha=0.55,
               zorder=3, edgecolors="none")

    # 참 함수 — 굵은 검은 선
    ax.plot(xs, true_f(xs), color=INK, linewidth=3.2, zorder=4)

    # bias/variance를 재는 지점 x0 세로 안내선
    ax.axvline(X0, color=MUTED, linewidth=1.0, linestyle=(0, (4, 4)), alpha=0.8, zorder=1)
    ax.text(X0 + 0.008, 2.28, "x0 = 0.7", fontsize=12, color=MUTED)

    ax.text(0.03, 0.95, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.885, "thin blue = fits on resampled data   |   thick black = true function",
            transform=ax.transAxes, fontsize=13, color=MUTED)

    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-2.5, 2.5)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("prediction", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (degree={degree})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["degree"], cfg["note"])
