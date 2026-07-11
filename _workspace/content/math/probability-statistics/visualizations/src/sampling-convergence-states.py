#!/usr/bin/env python3
"""sampling-convergence-states — 표본 수렴 3상태 프레임 렌더 (content-schema §6.1).

상태: n10(표본 10개 — 들쭉날쭉) / n100(표본 100개 — 모양이 드러남) /
      n1000(표본 1000개 — 참 분포 곡선과 거의 일치).
표준정규분포 N(0,1)에서 실제로 표본을 뽑아(고정 시드) 히스토그램을 그리고,
참 분포의 확률밀도 곡선을 겹쳐 대수의 법칙(표본이 많아질수록 분포 모양이 드러남)을 보인다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
한글 미사용(렌더 이미지 폰트 안전). 실행: python3 sampling-convergence-states.py
  → ../frames/sampling-convergence-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "sampling-convergence-states"

STATES = {
    "n10": {"n": 10, "note": "n = 10 samples"},
    "n100": {"n": 100, "note": "n = 100 samples"},
    "n1000": {"n": 1000, "note": "n = 1000 samples"},
}
SEED = 7
BINS = np.linspace(-4.0, 4.0, 33)  # 고정 구간 — 상태 간 히스토그램 비교 가능


def true_pdf(x: np.ndarray) -> np.ndarray:
    # 표준정규분포 N(0,1)의 확률밀도
    return np.exp(-0.5 * x**2) / np.sqrt(2 * np.pi)


def render(state: str, n: int, note: str) -> None:
    # 상태마다 같은 시드에서 앞쪽 표본을 취한다(n10 ⊂ n100 ⊂ n1000 — 표본이 '쌓이는' 인상).
    rng = np.random.default_rng(SEED)
    sample = rng.standard_normal(1000)[:n]

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 표본 히스토그램(밀도 정규화) — 블루 막대
    ax.hist(sample, bins=BINS, density=True, color=PRIMARY, alpha=0.55,
            edgecolor=CANVAS, linewidth=0.8, zorder=2, label="sample histogram")

    # 참 분포 확률밀도 곡선 — 잉크색 실선
    xs = np.linspace(-4.0, 4.0, 400)
    ax.plot(xs, true_pdf(xs), color=INK, linewidth=2.6, zorder=3,
            label="true distribution")

    ax.text(0.03, 0.94, note, transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, f"sample mean = {sample.mean():+.3f}   (true = 0.000)",
            transform=ax.transAxes, fontsize=14, color=MUTED)

    ax.set_xlim(-4.0, 4.0)
    ax.set_ylim(0.0, 0.85)
    ax.set_xlabel("value", fontsize=13, color=INK)
    ax.set_ylabel("density", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    leg = ax.legend(loc="upper right", frameon=False, fontsize=13)
    for text in leg.get_texts():
        text.set_color(INK)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (n={n}, mean={sample.mean():+.4f})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["n"], cfg["note"])
