#!/usr/bin/env python3
"""high-dim-concentration-states — 무작위 벡터쌍 코사인 유사도 분포 2상태 (content-schema §6.1).

상태:
  low-dim  (d=3)    — 유사도가 [-1, 1]에 넓게 퍼짐(대비가 살아 있음).
  high-dim (d=1000) — 유사도가 0 근처로 좁게 몰림(집중 현상 — curse of dimensionality).

실제 numpy 난수 벡터쌍의 쌍별 코사인 유사도를 계산해 히스토그램으로 그린다(가짜 데이터 아님, 고정 시드).
렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
한글 미사용(렌더 폰트 안전).
실행: python3 high-dim-concentration-states.py  → ../frames/high-dim-concentration-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "high-dim-concentration-states"

N_PAIRS = 4000
BINS = np.linspace(-1.0, 1.0, 61)

STATES = {
    "low-dim": {"d": 3, "note": "d = 3  (low dimension)"},
    "high-dim": {"d": 1000, "note": "d = 1000  (high dimension)"},
}


def cos_hist_top(cos: np.ndarray) -> float:
    counts, _ = np.histogram(cos, bins=BINS)
    return float(counts.max()) * 1.12  # 최고 막대 위 여백 — 클리핑 방지


def cosine_samples(d: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    a = rng.standard_normal((N_PAIRS, d))
    b = rng.standard_normal((N_PAIRS, d))
    dots = np.sum(a * b, axis=1)
    norms = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    return dots / norms


def render(state: str, d: int, note: str) -> None:
    # 상태별 고정 시드(재현성) — 두 상태 모두 같은 시드로 공정 비교.
    cos = cosine_samples(d, seed=7)
    std = float(cos.std())

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.hist(cos, bins=BINS, color=PRIMARY, alpha=0.85,
            edgecolor=CANVAS, linewidth=0.5, zorder=2)
    ax.axvline(0.0, color=INK, linewidth=1.4, linestyle="--", alpha=0.7, zorder=3)

    ax.text(0.03, 0.94, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, f"std of cosine sim = {std:.3f}",
            transform=ax.transAxes, fontsize=15, color=MUTED)
    ax.text(0.03, 0.80, f"{N_PAIRS} random vector pairs",
            transform=ax.transAxes, fontsize=13, color=MUTED)

    ax.set_xlim(-1.0, 1.0)
    # x축은 두 상태 공통 [-1, 1] — 분포 '너비'의 붕괴가 핵심. y축은 상태별 자동
    # (peak 92 vs 1420로 편차가 커 공통 y축은 한쪽을 뭉갬). 너비 비교로 읽는다.
    ax.set_ylim(0, cos_hist_top(cos))
    ax.set_xlabel("cosine similarity between two random vectors",
                  fontsize=13, color=INK)
    ax.set_ylabel("count", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (d={d}, std={std:.3f})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["d"], cfg["note"])
