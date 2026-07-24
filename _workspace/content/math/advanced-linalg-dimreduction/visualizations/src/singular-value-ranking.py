#!/usr/bin/env python3
"""singular-value-ranking — 특이값 내림차순 막대와 "앞의 k개만 남기기" 1상태.

본문 7.3 "특이값은 정보의 순위표입니다": 특이값이 단순 계산 결과가 아니라
"무엇을 남길지 결정하는 순위표"임을 보인다 — 앞의 k=2개는 진하게(보존),
뒤는 흐리게(버려도 영향 작음).
상태: ranking (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/singular-value-ranking.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "singular-value-ranking"
OUT.mkdir(parents=True, exist_ok=True)

vals = [9.5, 6.1, 2.9, 1.4, 0.8, 0.4]   # 내림차순 예시 특이값
K = 2                                    # 남길 개수
W, G, SC = 1.0, 0.55, 0.42               # 막대 폭·간격·높이 스케일

f, ax = fig()

for i, v in enumerate(vals):
    x = i * (W + G)
    h = v * SC
    keep = i < K
    ax.add_patch(Rectangle((x, 0), W, h,
                           facecolor=PRIMARY_FILL if keep else "#ffffff",
                           edgecolor=PRIMARY if keep else FAINT,
                           linewidth=3.0 if keep else 2.0,
                           joinstyle="miter", zorder=3))
    ax.text(x + W / 2, h + 0.22, f"{v}", fontsize=19,
            fontweight="bold", color=PRIMARY if keep else MUTED,
            ha="center", va="bottom", zorder=4)
    ax.text(x + W / 2, -0.42, f"$\\sigma_{{{i + 1}}}$", fontsize=21,
            color=INK if keep else MUTED, ha="center", va="center", zorder=4)

total_w = len(vals) * (W + G) - G
# 기준선
ax.plot([-0.35, total_w + 0.35], [0, 0], color=INK, lw=2.6, zorder=2)

# keep | drop 경계선
xcut = K * (W + G) - G / 2
ax.plot([xcut, xcut], [-0.85, 5.35], color=INK, lw=2.2, ls=(0, (6, 4)),
        zorder=2)
ax.text(xcut - 0.3, 5.0, "keep k = 2", fontsize=20, fontweight="bold",
        color=PRIMARY, ha="right", va="center", zorder=4)
ax.text(xcut + 0.3, 5.0, "drop - small influence", fontsize=20,
        fontweight="bold", color=MUTED, ha="left", va="center", zorder=4)

# 제목(그래픽 중심 x)
cx = total_w / 2
ax.text(cx, 6.85, "Singular values: an importance ranking",
        fontsize=25, fontweight="bold", color=INK, ha="center", va="center")
ax.text(cx, 6.3, "sorted large to small - the front carries most of the matrix",
        fontsize=17, color=MUTED, ha="center", va="center")

recenter(f, ax)
save(f, str(OUT / "ranking.webp"))
