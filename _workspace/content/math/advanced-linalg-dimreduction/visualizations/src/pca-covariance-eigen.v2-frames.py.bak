#!/usr/bin/env python3
"""pca-covariance-eigen — 공분산 행렬 C의 숫자 격자와 고유값 막대 1상태.

본문 7.4 "작은 수치 예시": 공분산 행렬의 고유값이 "각 주성분 방향의 분산"이라는
연결을 명확히 한다 — 본문 6점 예시의 실제 C(3.50, 4.15 / 4.15, 5.08)와
고유값 lambda1 = 8.512, lambda2 = 0.063을 그대로 사용(코드 출력과 결속).
상태: grid (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/pca-covariance-eigen.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, recenter, save, sq)

OUT = Path(__file__).resolve().parent.parent / "frames" / "pca-covariance-eigen"
OUT.mkdir(parents=True, exist_ok=True)

# 본문 6점 데이터의 실제 공분산·고유값 (코드 블록 출력과 동일 소스)
X = np.array([[2.0, 1.5], [3.0, 2.0], [4.0, 4.0],
              [5.0, 4.5], [6.0, 6.5], [7.0, 7.0]])
C = np.cov(X - X.mean(axis=0), rowvar=False)          # [[3.5, 4.15], [4.15, 5.075]]
lam = np.sort(np.linalg.eigh(C)[0])[::-1]             # [8.512, 0.063]

f, ax = fig()

S = 1.5
# ── 왼쪽: C 숫자 격자 (대각 = 분산 PRIMARY, 비대각 = 공분산 ORANGE) ──
for i in range(2):          # 행 (위에서 아래로)
    for j in range(2):
        x, y = j * S, (1 - i) * S
        diag = i == j
        sq(ax, x, y, f"{C[i, j]:.2f}", s=S,
           face=PRIMARY_FILL if diag else ORANGE_FILL,
           edge=PRIMARY if diag else ORANGE, tcol=INK, lw=2.8, fs=24)
ax.text(-0.55, S, "C =", fontsize=26, fontweight="bold", color=INK,
        ha="right", va="center")
ax.text(S, -0.62, "diagonal: variance", fontsize=16, color=PRIMARY,
        fontweight="bold", ha="center", va="center")
ax.text(S, -1.02, "off-diagonal: covariance", fontsize=16, color=ORANGE,
        fontweight="bold", ha="center", va="center")

# ── 가운데: 고유분해 화살표 ──
ax.add_patch(FancyArrowPatch((2 * S + 0.45, S), (2 * S + 2.35, S),
                             arrowstyle="-|>", mutation_scale=26, color=INK,
                             lw=3.0, zorder=3))
ax.text(2 * S + 1.4, S - 0.48, "eigen-", fontsize=15, color=INK,
        fontweight="bold", ha="center", va="center", zorder=6)
ax.text(2 * S + 1.4, S - 0.88, "decomposition", fontsize=15, color=INK,
        fontweight="bold", ha="center", va="center", zorder=6)

# ── 오른쪽: 고유값 막대 (막대 높이 = 그 축 방향의 분산) ──
BX = 2 * S + 2.9
BW, HSC = 1.15, 0.34
base_y = 0.0
for k, (lv, name) in enumerate(zip(lam, ("PC1", "PC2"))):
    x = BX + k * (BW + 0.9)
    h = max(lv * HSC, 0.05)          # lambda2는 실제로 거의 0 — 최소 두께만
    big = k == 0
    ax.add_patch(Rectangle((x, base_y), BW, h,
                           facecolor=PRIMARY_FILL if big else "#ffffff",
                           edgecolor=PRIMARY if big else MUTED,
                           linewidth=3.0 if big else 2.2,
                           joinstyle="miter", zorder=3))
    ax.text(x + BW / 2, base_y + h + 0.22,
            f"$\\lambda_{{{k + 1}}}$ = {lv:.3f}", fontsize=19,
            fontweight="bold", color=PRIMARY if big else MUTED,
            ha="center", va="bottom")
    ax.text(x + BW / 2, base_y - 0.42, name, fontsize=19,
            color=INK if big else MUTED, fontweight="bold",
            ha="center", va="center")
ax.plot([BX - 0.4, BX + 2 * BW + 1.3], [base_y, base_y], color=INK, lw=2.6,
        zorder=2)
ax.text(BX + BW + 0.45, -1.55, "bar height = variance along that axis",
        fontsize=16, color=MUTED, ha="center", va="center")

# 제목(전체 그래픽 중심)
cx = (0 + BX + 2 * BW + 0.9) / 2
ax.text(cx, 4.15, "Covariance matrix  ->  eigenvalues = spread per principal axis",
        fontsize=24, fontweight="bold", color=INK, ha="center", va="center")

recenter(f, ax)
save(f, str(OUT / "grid.webp"))
