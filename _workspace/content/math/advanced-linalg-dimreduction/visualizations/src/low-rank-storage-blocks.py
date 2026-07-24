#!/usr/bin/env python3
"""low-rank-storage-blocks — 원본 m×n 면적 vs 저랭크 세 조각의 저장 면적 1상태.

본문 7.5 "저장량 계산": 저랭크 근사가 "행렬 하나를 얇은 조각들의 곱으로
저장한다"는 비용 구조를 면적으로 직관화 — 본문 예시 m = n = 1000, k = 50
(1,000,000개 -> 약 100,050개, 약 1/10).
상태: blocks (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/low-rank-storage-blocks.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, fig,
                      recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "low-rank-storage-blocks"
OUT.mkdir(parents=True, exist_ok=True)

# 스케일: 1000 -> 4.2, 50 -> 0.21 (면적이 곧 저장량에 비례)
L, T = 4.2, 0.21

f, ax = fig()

def block(x, y, w, h, label_top, label_bot, emph=True):
    ax.add_patch(Rectangle((x, y), w, h,
                           facecolor=PRIMARY_FILL if emph else "#ffffff",
                           edgecolor=PRIMARY if emph else INK,
                           linewidth=2.8, joinstyle="miter", zorder=3))
    if label_top:
        ax.text(x + w / 2, y + h + 0.28, label_top, fontsize=19,
                fontweight="bold", color=INK, ha="center", va="bottom")
    if label_bot:
        ax.text(x + w / 2, y - 0.34, label_bot, fontsize=16, color=MUTED,
                ha="center", va="top")

# 원본 A: 1000 x 1000 (흰 채움 + 잉크 테두리)
block(0, 0, L, L, "A", "1000 x 1000\n= 1,000,000 numbers", emph=False)

# ≈ 기호
ax.text(L + 0.75, L / 2, r"$\approx$", fontsize=42, color=INK, ha="center",
        va="center", fontweight="bold")

x0 = L + 1.5
# U_k: 1000 x 50 (세로로 긴 조각)
block(x0, 0, T, L, "U$_k$", "1000 x 50", emph=True)
# Sigma_k: 50 x 50 대각(작은 정사각) — 위쪽 정렬
block(x0 + T + 0.5, L - T, T, T, "$\\Sigma_k$", None, emph=True)
ax.text(x0 + T + 0.5 + T / 2, L - T - 0.34, "50", fontsize=16, color=MUTED,
        ha="center", va="top")
# V_k^T: 50 x 1000 (가로로 긴 조각) — 위쪽 정렬
block(x0 + T + 0.5 + T + 0.5, L - T, L, T, "V$_k^T$", "50 x 1000", emph=True)

right_end = x0 + T + 0.5 + T + 0.5 + L
# 합계 캡션
cx = right_end / 2
ax.text(cx, -1.9, "50,000 + 50 + 50,000 = 100,050 numbers  (about 1/10 of the original)",
        fontsize=19, fontweight="bold", color=PRIMARY, ha="center", va="center")

# 제목
ax.text(cx, L + 2.5, "Storage: one big matrix vs three thin pieces (k = 50)",
        fontsize=25, fontweight="bold", color=INK, ha="center", va="center")
ax.text(cx, L + 1.9, "the area of each block is proportional to the numbers stored",
        fontsize=17, color=MUTED, ha="center", va="center")

recenter(f, ax)
save(f, str(OUT / "blocks.webp"))
