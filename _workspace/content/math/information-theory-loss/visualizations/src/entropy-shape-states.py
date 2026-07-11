#!/usr/bin/env python3
"""entropy-shape-states — 분포 모양과 entropy 2상태 프레임 렌더 (content-schema §6.1).

상태: peaked(한 값에 확신 — entropy 낮음) / uniform(전부 헷갈림 — entropy 높음).
분류 모델의 출력 분포(5-class)를 막대그래프로 그리고, 실제 계산한 entropy 값을 라벨로 붙인다.
entropy H(p) = -sum p*ln(p) (자연로그, nats) — 실제 계산값(가짜 라벨 아님).

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 entropy-shape-states.py  → ../frames/entropy-shape-states/{state}.webp
그림 안 텍스트는 전부 영문(한글 금지 — matplotlib 폰트 정합).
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "entropy-shape-states"

CLASSES = ["A", "B", "C", "D", "E"]

STATES = {
    "peaked": {
        "probs": np.array([0.90, 0.04, 0.03, 0.02, 0.01]),
        "title": "Confident (peaked) prediction",
        "sub": "one class dominates -> low entropy",
    },
    "uniform": {
        "probs": np.array([0.20, 0.20, 0.20, 0.20, 0.20]),
        "title": "Confused (uniform) prediction",
        "sub": "all classes tie -> high entropy",
    },
}


def entropy_nats(p: np.ndarray) -> float:
    nz = p[p > 0]
    return float(-(nz * np.log(nz)).sum())


def render(state: str, probs: np.ndarray, title: str, sub: str) -> None:
    H = entropy_nats(probs)
    x = np.arange(len(CLASSES))

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    bars = ax.bar(x, probs, width=0.62, color=PRIMARY, zorder=3)
    for xi, p in zip(x, probs):
        ax.text(xi, p + 0.02, f"{p:.2f}", ha="center", va="bottom",
                fontsize=15, color=INK, fontweight="bold")

    # entropy 값 라벨 (실제 계산값) — 우상단 강조 박스
    ax.text(0.97, 0.93, f"H(p) = {H:.2f} nats", transform=ax.transAxes,
            ha="right", va="top", fontsize=23, color=PRIMARY, fontweight="bold")
    ax.text(0.97, 0.855, "max possible = ln 5 = 1.61", transform=ax.transAxes,
            ha="right", va="top", fontsize=13, color=MUTED)

    ax.set_title(f"{title}\n{sub}", fontsize=18, color=INK, pad=16)
    ax.set_xticks(x)
    ax.set_xticklabels([f"class {c}" for c in CLASSES], fontsize=13, color=INK)
    ax.set_ylabel("probability p(x)", fontsize=14, color=INK)
    ax.set_ylim(0, 1.08)
    ax.set_yticks(np.linspace(0, 1.0, 6))

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (H = {H:.4f} nats)")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["probs"], cfg["title"], cfg["sub"])
