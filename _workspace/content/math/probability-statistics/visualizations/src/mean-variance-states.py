#!/usr/bin/env python3
"""mean-variance-states — 같은 평균, 다른 분산 2상태 프레임 렌더 (content-schema §6.1).

상태: low-variance(평균 주위에 촘촘) / high-variance(같은 평균, 넓게 퍼짐).
학습 포인트: 평균(무게중심)이 같아도 분산(퍼진 정도)이 다르면 완전히 다른 분포.

실제 정규분포 PDF를 계산해 그린다(가짜 데이터 아님). 두 프레임은 x/y 축을 공유해
"같은 평균, 다른 폭"이 한눈에 비교되게 한다. 이미지 내 텍스트는 영문/수식만(한글 금지).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 mean-variance-states.py  → ../frames/mean-variance-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "mean-variance-states"

MU = 0.0  # 두 상태 공통 평균(무게중심)
STATES = {
    "low-variance": {"sigma": 0.7, "note": "low variance   (sigma = 0.7)"},
    "high-variance": {"sigma": 2.1, "note": "high variance   (sigma = 2.1)"},
}

# 두 프레임이 공유하는 고정 축 — 폭 차이를 정직하게 비교하기 위함
XLIM = (-7.0, 7.0)
PEAK_LOW = 1.0 / (0.7 * np.sqrt(2 * np.pi))  # 낮은 분산의 봉우리 높이
YLIM = (0.0, PEAK_LOW * 1.12)


def normal_pdf(x: np.ndarray, mu: float, sigma: float) -> np.ndarray:
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def render(state: str, sigma: float, note: str) -> None:
    xs = np.linspace(XLIM[0], XLIM[1], 800)
    ys = normal_pdf(xs, MU, sigma)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 분포 곡선 + 채움
    ax.fill_between(xs, ys, color=PRIMARY, alpha=0.14, zorder=1)
    ax.plot(xs, ys, color=PRIMARY, linewidth=2.6, zorder=3)

    # 평균(무게중심) — 두 상태에서 같은 위치임을 강조
    peak = normal_pdf(np.array([MU]), MU, sigma)[0]
    ax.plot([MU, MU], [0, peak], color=INK, linewidth=1.8,
            linestyle="--", zorder=4)
    ax.plot(MU, 0, marker="v", markersize=13, color=INK, zorder=5)
    # 라벨은 비어 있는 우상단에 두고 봉우리로 화살표를 당겨 제목과 겹치지 않게
    ax.annotate("mean  mu = 0", xy=(MU, peak), xycoords="data",
                xytext=(0.63, 0.88), textcoords="axes fraction",
                ha="left", va="center", fontsize=15, color=INK,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.4), zorder=7)

    # 퍼진 정도(±1 sigma) — 폭을 이중 화살표로 표시
    y_arrow = peak * 0.42
    ax.annotate("", xy=(MU - sigma, y_arrow), xytext=(MU + sigma, y_arrow),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=2.0),
                zorder=6)
    ax.text(MU, y_arrow + YLIM[1] * 0.028, "spread  +/- 1 sigma", ha="center",
            va="bottom", fontsize=13, color=PRIMARY)
    for s in (-1, 1):
        ax.plot([MU + s * sigma, MU + s * sigma], [0, y_arrow],
                color=PRIMARY, linewidth=1.0, linestyle=":", alpha=0.7, zorder=2)

    # 상태 라벨
    ax.text(0.03, 0.94, note, transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "same mean, different variance", transform=ax.transAxes,
            fontsize=14, color=MUTED)

    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("probability density  p(x)", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (sigma={sigma})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["sigma"], cfg["note"])
