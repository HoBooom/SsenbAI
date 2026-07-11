#!/usr/bin/env python3
"""calibration-reliability-states — reliability diagram 2상태 프레임 렌더 (content-schema §6.1).

상태: well-calibrated(잘 보정 — 점들이 대각선에 가까움)
      overconfident(과신 — 점들이 대각선 아래: 확신은 높은데 실제 정확도는 낮음).

두 모델을 고정 시드로 시뮬레이션해 confidence 구간(bin)별 (평균 확신도, 실제 정확도)를
실제로 계산해 그린다(가짜로 찍은 점 아님). 대각선 y=x = 완벽 보정 기준선.

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용, Manim 미설치).
실행: python3 calibration-reliability-states.py  → ../frames/calibration-reliability-states/{state}.webp
NOTE: 라벨은 모두 영문(렌더 이미지 한글 금지 — math-track.md §4).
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "calibration-reliability-states"

# 신뢰도 구간 경계 (0.5~1.0, 폭 0.1) — 이진 분류는 confidence >= 0.5
BINS = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
N = 4000

# 각 상태의 "실제 맞을 확률" 규칙: p_correct(confidence)
#  - well-calibrated: 확신 c면 실제로도 c의 비율로 맞는다 (p = c)
#  - overconfident  : 확신 c여도 실제로는 그보다 낮게 맞는다 (p = c - 0.18)
STATES = {
    "well-calibrated": {"gap": 0.0, "label": "Well-calibrated"},
    "overconfident": {"gap": 0.18, "label": "Overconfident"},
}


def reliability(gap: float):
    """고정 시드로 (confidence, 정답여부) 표본을 만들고 bin별 (평균확신, 정확도)를 계산."""
    rng = np.random.default_rng(7)
    conf = rng.uniform(0.5, 1.0, size=N)
    p_correct = np.clip(conf - gap, 0.0, 1.0)
    correct = (rng.uniform(0.0, 1.0, size=N) < p_correct).astype(float)

    xs, ys = [], []
    for i in range(len(BINS) - 1):
        lo, hi = BINS[i], BINS[i + 1]
        mask = (conf >= lo) & (conf < hi if i < len(BINS) - 2 else conf <= hi)
        xs.append(float(conf[mask].mean()))
        ys.append(float(correct[mask].mean()))
    return np.array(xs), np.array(ys)


def render(state: str, gap: float, label: str) -> None:
    xs, ys = reliability(gap)
    # ECE (Expected Calibration Error) 근사 — 그림 주석용
    ece = float(np.abs(xs - ys).mean())

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 완벽 보정 기준선 y = x
    ax.plot([0.5, 1.0], [0.5, 1.0], color=MUTED, linewidth=2.0,
            linestyle="--", zorder=1)
    ax.text(0.965, 0.985, "perfect calibration  (y = x)", color=MUTED,
            fontsize=13, ha="right", va="top", style="italic")

    # 신뢰도-정확도 점 + gap 세로선
    for x, y in zip(xs, ys):
        ax.plot([x, x], [x, y], color=MUTED, linewidth=1.2, alpha=0.6, zorder=2)
    ax.plot(xs, ys, color=PRIMARY, linewidth=2.2, marker="o", markersize=12,
            markerfacecolor=PRIMARY, markeredgecolor="white", markeredgewidth=1.5,
            zorder=3)

    # 상태 주석
    ax.text(0.515, 0.95, label, transform=ax.transData, fontsize=23,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.515, 0.895, f"ECE = {ece:.3f}", transform=ax.transData,
            fontsize=16, color=INK, va="top")
    if gap > 0:
        ax.text(0.515, 0.855,
                "confidence high, accuracy lower  ->  points sag below the line",
                transform=ax.transData, fontsize=13, color=MUTED, va="top")
    else:
        ax.text(0.515, 0.855, "points hug the diagonal  ->  confidence is trustworthy",
                transform=ax.transData, fontsize=13, color=MUTED, va="top")

    ax.set_xlim(0.3, 1.0)
    ax.set_ylim(0.3, 1.0)
    ax.set_xlabel("predicted confidence  (mean per bin)", fontsize=15, color=INK)
    ax.set_ylabel("actual accuracy  (per bin)", fontsize=15, color=INK)
    ax.set_xticks(np.arange(0.3, 1.01, 0.1))
    ax.set_yticks(np.arange(0.3, 1.01, 0.1))
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.set_aspect("equal", adjustable="box")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  points x={np.round(xs,3)} y={np.round(ys,3)} ECE={ece:.3f}")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["gap"], cfg["label"])
