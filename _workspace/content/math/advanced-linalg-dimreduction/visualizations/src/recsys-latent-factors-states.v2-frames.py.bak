#!/usr/bin/env python3
"""recsys-latent-factors-states — 평점 행렬과 잠재요인 분해 구조 2상태.

본문 7.6 "추천시스템": 추천이 "비슷한 사람 찾기"를 넘어 행렬 분해의
잠재공간 계산임을 보인다. 본문 코드와 같은 R(3 users x 4 movies)을 SVD로
분해해 taste = U[:, :2] * S[:2], factors = Vt[:2]를 그대로 사용.
상태:
  ratings : 평점 행렬 R — 행 = 사용자, 열 = 영화
  factors : R =~ P Q^T — 사용자 취향 벡터(행)와 영화 요인 벡터(열)의
            내적이 예측 점수 한 칸이 되는 구조 (u1 행 x 영화 C 열 강조)
2상태 공통 캔버스(동일 xlim/ylim, 고정 1280x720 — bbox tight 미사용).
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/recsys-latent-factors-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, sq)

OUT = Path(__file__).resolve().parent.parent / "frames" / "recsys-latent-factors-states"
OUT.mkdir(parents=True, exist_ok=True)


def save_fixed(f, path):
    """고정 캔버스 저장(1280x720) — 상태 간 크기 흔들림 방지(bbox tight 미사용)."""
    f.savefig(path, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", path.split("/")[-1])


R = np.array([[5., 5., 1., 1.],
              [4., 5., 2., 1.],
              [1., 1., 5., 4.]])
U, S, Vt = np.linalg.svd(R, full_matrices=False)
P = U[:, :2] * S[:2]          # 사용자 취향 벡터 (3 x 2)
Q = Vt[:2]                    # 영화 요인 벡터 (2 x 4)
Rhat = P @ Q                  # 예측 점수 (3 x 4)

XL, YL = (-1.2, 13.2), (-2.05, 6.05)   # 16:9 공통 캔버스 (14.4 x 8.1)


def base(title, sub):
    f, ax = fig()
    cx = (XL[0] + XL[1]) / 2
    ax.text(cx, 5.55, title, fontsize=25, fontweight="bold", color=INK,
            ha="center", va="center", zorder=6)
    ax.text(cx, 5.05, sub, fontsize=16.5, color=MUTED, ha="center",
            va="center", zorder=6)
    ax.set_xlim(*XL)
    ax.set_ylim(*YL)
    return f, ax


movies = ["A", "B", "C", "D"]

# ── 상태 1: 평점 행렬 R ─────────────────────────────────────────────
f, ax = base("Ratings matrix R  (3 users x 4 movies)",
             "rows = users, columns = movies - the raw table a recommender starts from")
S1, gx = 1.0, 4.0             # 셀 크기, 격자 왼쪽 x
gy = 0.6
for i in range(3):
    for j in range(4):
        sq(ax, gx + j * S1, gy + (2 - i) * S1, f"{R[i, j]:.0f}", s=S1,
           face="#ffffff", edge=INK, lw=2.4, fs=24)
for j, m in enumerate(movies):
    ax.text(gx + j * S1 + S1 / 2, gy + 3 * S1 + 0.32, m, fontsize=19,
            fontweight="bold", color=MUTED, ha="center", va="center")
for i in range(3):
    ax.text(gx - 0.42, gy + (2 - i) * S1 + S1 / 2, f"u{i + 1}", fontsize=19,
            fontweight="bold", color=MUTED, ha="right", va="center")
ax.text(gx + 2 * S1, gy - 0.75, "u1 and u2 look alike, u3 is different",
        fontsize=16.5, color=MUTED, ha="center", va="center")
save_fixed(f, str(OUT / "ratings.webp"))

# ── 상태 2: R =~ P Q^T 구조 (u1 행 · 영화 C 열 -> 한 칸) ────────────
f, ax = base("R $\\approx$ P Q$^T$ :  score = taste $\\cdot$ movie-factors",
             "highlighted: user u1's taste row x movie C's factor column -> one predicted score")
S2 = 1.05
py = 0.65                      # P 격자 기준 y

# P (3x2) — u1 행 강조
px = 0.0
for i in range(3):
    for j in range(2):
        hl = i == 0
        sq(ax, px + j * S2, py + (2 - i) * S2, f"{P[i, j]:.2f}", s=S2,
           face=PRIMARY_FILL if hl else "#ffffff",
           edge=PRIMARY if hl else INK, lw=2.8 if hl else 2.2, fs=15)
for i in range(3):
    ax.text(px - 0.32, py + (2 - i) * S2 + S2 / 2, f"u{i + 1}", fontsize=16,
            fontweight="bold", color=PRIMARY if i == 0 else MUTED,
            ha="right", va="center")
ax.text(px + S2, py - 0.62, "taste P (3x2)", fontsize=16.5, fontweight="bold",
        color=INK, ha="center", va="center")

ax.text(px + 2 * S2 + 0.55, py + 1.5 * S2, "x", fontsize=27,
        fontweight="bold", color=INK, ha="center", va="center")

# Q^T (2x4) — 영화 C(3번째) 열 강조
qx = px + 2 * S2 + 1.1
qy = py + 0.5 * S2
for i in range(2):
    for j in range(4):
        hl = j == 2
        sq(ax, qx + j * S2, qy + (1 - i) * S2, f"{Q[i, j]:.2f}", s=S2,
           face=ORANGE_FILL if hl else "#ffffff",
           edge=ORANGE if hl else INK, lw=2.8 if hl else 2.2, fs=15)
for j, m in enumerate(movies):
    ax.text(qx + j * S2 + S2 / 2, qy + 2 * S2 + 0.3, m, fontsize=16,
            fontweight="bold", color=ORANGE if j == 2 else MUTED,
            ha="center", va="center")
ax.text(qx + 2 * S2, py - 0.62, "movie factors Q$^T$ (2x4)", fontsize=16.5,
        fontweight="bold", color=INK, ha="center", va="center")

ax.text(qx + 4 * S2 + 0.6, py + 1.5 * S2, "$\\approx$", fontsize=30,
        fontweight="bold", color=INK, ha="center", va="center")

# R^ (3x4) — (u1, C) 칸 강조
rx = qx + 4 * S2 + 1.2
for i in range(3):
    for j in range(4):
        hl = i == 0 and j == 2
        sq(ax, rx + j * S2, py + (2 - i) * S2, f"{Rhat[i, j]:.2f}", s=S2,
           face=PRIMARY_FILL if hl else "#ffffff",
           edge=PRIMARY if hl else FAINT, lw=3.0 if hl else 1.8,
           tcol=INK if hl else MUTED, fs=15)
ax.text(rx + 2 * S2, py - 0.62, "predicted scores (3x4)", fontsize=16.5,
        fontweight="bold", color=INK, ha="center", va="center")
ax.text(rx + 2 * S2, py - 1.22,
        "u1-C = 1.18: u1 will not like movie C", fontsize=15.5,
        color=PRIMARY, fontweight="bold", ha="center", va="center")
save_fixed(f, str(OUT / "factors.webp"))
