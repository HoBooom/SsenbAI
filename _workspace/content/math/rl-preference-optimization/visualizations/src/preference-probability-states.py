#!/usr/bin/env python3
"""preference-probability-states — Bradley-Terry 선호 확률 2상태 프레임 렌더 (content-schema §6.1).

상태:
  close  — 두 응답의 보상 차이가 작음(gap=0.2). P(A>B)=sigmoid(gap)≈0.55, 선호가 불확실.
  clear  — 두 응답의 보상 차이가 큼(gap=3.0). P(A>B)=sigmoid(gap)≈0.95, 선호가 확실.

한 장에 Bradley-Terry 시그모이드 곡선 P(A>B)=sigmoid(r(A)-r(B))를 그리고,
상태별로 그 곡선 위의 한 지점(보상 차이 gap)을 강조한다.
곡선·지점 모두 가짜 데이터가 아니라 아래 sigmoid로 실제 계산한 값이다.

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 preference-probability-states.py  → ../frames/preference-probability-states/{state}.webp
한글 금지(렌더 이미지에는 한글 폰트 미보장) — 모든 라벨은 영문/수식.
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "preference-probability-states"

# 상태별 보상 차이 gap = r(A) - r(B). code 블록의 pair1(0.2)·pair3(3.0)과 동일.
STATES = {
    "close": {"gap": 0.2, "note": "reward gap = 0.2  (small)"},
    "clear": {"gap": 3.0, "note": "reward gap = 3.0  (large)"},
}


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def render(state: str, gap: float, note: str) -> None:
    p = float(sigmoid(gap))

    xs = np.linspace(-6.0, 6.0, 400)
    ys = sigmoid(xs)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # Bradley-Terry 시그모이드 곡선
    ax.plot(xs, ys, color=INK, linewidth=2.4, zorder=2)
    # P=0.5 기준선 (선호가 완전히 불확실한 지점)
    ax.axhline(0.5, color=MUTED, linewidth=1.0, linestyle="--", zorder=1)
    ax.text(-5.8, 0.52, "P = 0.5  (toss-up)", color=MUTED, fontsize=12, va="bottom")

    # 강조 지점: (gap, P)
    ax.plot([gap, gap], [0.0, p], color=PRIMARY, linewidth=1.4,
            linestyle=":", zorder=3)
    ax.plot([-6.0, gap], [p, p], color=PRIMARY, linewidth=1.4,
            linestyle=":", zorder=3)
    ax.plot(gap, p, marker="o", markersize=15, color=PRIMARY, zorder=5)

    ax.annotate(
        f"P(A > B) = {p:.3f}",
        xy=(gap, p), xytext=(gap + 0.4, p - 0.18 if p > 0.7 else p + 0.12),
        color=PRIMARY, fontsize=17, fontweight="bold",
        va="center", ha="left", zorder=6,
    )

    ax.text(0.03, 0.94, note, transform=ax.transAxes, fontsize=18,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, r"$P(A \succ B) = \sigma(\,r(A) - r(B)\,)$",
            transform=ax.transAxes, fontsize=15, color=MUTED)

    ax.set_xlim(-6.0, 6.0)
    ax.set_ylim(-0.03, 1.06)
    ax.set_xlabel("reward gap   r(A) - r(B)", fontsize=13, color=INK)
    ax.set_ylabel("P(A preferred over B)", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (gap={gap}, P(A>B)={p:.4f})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["gap"], cfg["note"])
