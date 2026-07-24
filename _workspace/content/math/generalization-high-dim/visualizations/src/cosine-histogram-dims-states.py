#!/usr/bin/env python3
"""cosine-histogram-dims-states — 무작위 벡터쌍 코사인 유사도 분포 3상태 (d=3/50/1000).

본문 11.4 "거리의 대비가 약해집니다" 직후: d=3, d=50, d=1000에서 무작위 벡터쌍
2000개의 코사인 유사도 히스토그램 — 분포 폭이 0 주변으로 좁아지는 집중 현상.
본문 code 블록과 완전히 같은 실험(rng(42), n=2000, d 순서 3→50→1000)이라
프레임의 std가 코드 출력 0.573 / 0.141 / 0.031과 정확히 일치한다.
3상태 공통 캔버스·공통 x축 [-1,1] (bbox_inches 미사용). y축은 상태별 자동
(고차원 봉우리가 압도적으로 높아 공통 y축은 저차원 분포를 뭉갬 — 폭으로 비교).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/cosine-histogram-dims-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "cosine-histogram-dims-states"
OUT.mkdir(parents=True, exist_ok=True)

BINS = np.linspace(-1.0, 1.0, 81)
rng = np.random.default_rng(42)          # 본문 코드 블록과 같은 시드·순서


def cosine_samples(d, n=2000):
    a = rng.standard_normal((n, d))
    b = rng.standard_normal((n, d))
    dot = np.sum(a * b, axis=1)
    norm = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    return dot / norm


def render(state, d, cos):
    std = float(cos.std())
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.09, right=0.96, top=0.90, bottom=0.11)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.hist(cos, bins=BINS, color=PRIMARY, alpha=0.9, edgecolor=CANVAS,
            linewidth=0.5, zorder=2)
    ax.axvline(0.0, color=INK, linewidth=1.6, linestyle="--", alpha=0.7,
               zorder=3)

    counts, _ = np.histogram(cos, bins=BINS)
    ax.set_xlim(-1.0, 1.0)
    ax.set_ylim(0, counts.max() * 1.14)
    ax.set_xlabel("cosine similarity between two random vectors",
                  fontsize=13, color=INK)
    ax.set_ylabel("count", fontsize=13, color=INK)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.grid(True, axis="y", color=FAINT, lw=0.8, alpha=0.5)

    ax.text(0.03, 0.94, f"d = {d}", transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.86, f"std = {std:.3f}", transform=ax.transAxes,
            fontsize=16, color=INK, fontweight="bold")
    ax.text(0.03, 0.79, "2000 random vector pairs", transform=ax.transAxes,
            fontsize=13, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {state}.webp (d={d}, std={std:.3f})")


if __name__ == "__main__":
    for state, d in (("d-3", 3), ("d-50", 50), ("d-1000", 1000)):
        render(state, d, cosine_samples(d))
