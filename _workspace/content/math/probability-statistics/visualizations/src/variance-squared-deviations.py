#!/usr/bin/env python3
"""variance-squared-deviations — 분산에서 '왜 제곱이 필요한가' 계산 구조 정적 프레임(1상태).

위: 데이터 [2,4,6,8]과 평균 mu=5, 부호 있는 편차 화살표(음수는 대비색) — 합이 0으로 상쇄.
아래: 편차를 제곱해 모두 양수 막대로 — 평균내면 분산 5. 계산 구조(숫자) 표현을 선택
(기하 아님 — math-track §4.1). 단일 상태이므로 tight 저장 허용.

실행: tools/viz/.venv/bin/python variance-squared-deviations.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import (CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,  # noqa: E402
                      MUTED, FAINT, plt)
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "variance-squared-deviations"
OUT.mkdir(parents=True, exist_ok=True)

DATA = np.array([2, 4, 6, 8])
MU = DATA.mean()          # 5.0
DEV = DATA - MU           # [-3, -1, +1, +3] -> 합 0
SQ = DEV**2               # [9, 1, 1, 9] -> 평균 5 = 분산

f, ax = plt.subplots(figsize=(12.8, 8.4), dpi=100)
f.patch.set_facecolor(CANVAS)
ax.set_facecolor(CANVAS)
ax.axis("off")

# ---------- 위 패널: 수직선 위 데이터와 부호 있는 편차 ----------
Y0 = 6.4
ax.text(5.0, 9.3, "why square?  signed deviations cancel out",
        ha="center", va="center", fontsize=21, color=PRIMARY, fontweight="bold")
ax.plot([0.6, 9.4], [Y0, Y0], color=INK, linewidth=2.4, zorder=2)
for x in range(1, 10):
    ax.plot([x, x], [Y0 - 0.07, Y0 + 0.07], color=MUTED, linewidth=1.4, zorder=2)
    ax.text(x, Y0 - 0.33, str(x), ha="center", va="center", fontsize=12, color=MUTED)
# 평균선
ax.plot([MU, MU], [Y0 - 0.05, Y0 + 1.85], color=INK, linewidth=2.2,
        linestyle="--", zorder=3)
ax.text(MU, Y0 + 2.15, "mean  mu = 5", ha="center", va="center",
        fontsize=15, color=INK, fontweight="bold")
# 데이터 점(각진 사각 마커) + 편차 화살표
for i, (x, d) in enumerate(zip(DATA, DEV)):
    ax.add_patch(Rectangle((x - 0.11, Y0 - 0.11), 0.22, 0.22, facecolor=INK,
                           edgecolor=INK, zorder=4, joinstyle="miter"))
    y_arr = Y0 + 0.62 + 0.5 * (i % 2)
    col = ORANGE if d < 0 else PRIMARY
    ax.add_patch(FancyArrowPatch((MU, y_arr), (x, y_arr), arrowstyle="-|>",
                                 mutation_scale=17, linewidth=2.6, color=col, zorder=4))
    ax.text((MU + x) / 2, y_arr + 0.16, f"{d:+.0f}", ha="center", va="bottom",
            fontsize=14, color=col, fontweight="bold")
ax.text(5.0, 4.95, "sum of deviations:  (-3) + (-1) + (+1) + (+3)  =  0",
        ha="center", va="center", fontsize=16, color=ORANGE, fontweight="bold")

# ---------- 아래 패널: 제곱 편차 막대 ----------
YB = 1.1          # 막대 바닥
SCALE = 0.24      # 제곱값 -> 높이
ax.text(5.0, 4.35, "squared deviations are all positive - no cancelling",
        ha="center", va="center", fontsize=17, color=INK, fontweight="bold")
for x, d, s in zip(DATA, DEV, SQ):
    h = s * SCALE
    ax.add_patch(Rectangle((x - 0.34, YB), 0.68, h, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.6, zorder=3,
                           joinstyle="miter"))
    ax.text(x, YB + h + 0.14, f"({d:+.0f})$^2$ = {s:.0f}", ha="center", va="bottom",
            fontsize=13, color=PRIMARY, fontweight="bold")
    ax.text(x, YB - 0.3, f"x = {x}", ha="center", va="center", fontsize=12, color=MUTED)
ax.plot([0.6, 9.4], [YB, YB], color=INK, linewidth=2.2, zorder=2)
ax.text(5.0, 0.0, "variance = mean of squares = (9 + 1 + 1 + 9) / 4 = 5",
        ha="center", va="center", fontsize=16, color=PRIMARY, fontweight="bold")

ax.set_xlim(-0.2, 10.2)
ax.set_ylim(-0.6, 9.8)
f.savefig(OUT / "main.webp", format="webp", bbox_inches="tight",
          facecolor=CANVAS, dpi=100)
plt.close(f)
print("saved main.webp")
