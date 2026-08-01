#!/usr/bin/env python3
"""basis-coordinates-path — 회전한 기저 B에서 좌표 (3.098, -0.634)가 v에 도달하는 경로 1상태.

본문 7.1 "작은 수치 예시": 새 기저 좌표의 음수 성분 -0.634가 "b2 반대 방향으로
되돌아간다"는 뜻임을 혼동하는 지점을 해소 — b1 방향 +3.098칸, b2 반대 방향 0.634칸의
두 다리 경로로 v에 정확히 도달함을 보인다.
상태: path (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/basis-coordinates-path.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.patches import FancyArrowPatch

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, fig,
                      recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "basis-coordinates-path"
OUT.mkdir(parents=True, exist_ok=True)

theta = np.deg2rad(30)
b1 = np.array([np.cos(theta), np.sin(theta)])
b2 = np.array([-np.sin(theta), np.cos(theta)])
v = np.array([3.0, 1.0])
c1, c2 = np.linalg.solve(np.column_stack([b1, b2]), v)  # 3.098, -0.634

f, ax = fig()

# 표준 축(참고용, 옅게)
ax.plot([-1.2, 4.2], [0, 0], color=FAINT, lw=1.2, zorder=1)
ax.plot([0, 0], [-1.0, 2.6], color=FAINT, lw=1.2, zorder=1)

# 새 기저 축 방향선(옅게) + 단위 basis 화살표(잉크)
ax.plot(*zip(-0.8 * b1, 4.0 * b1), color=FAINT, lw=1.2, ls="--", zorder=1)
ax.plot(*zip(-0.9 * b2, 1.6 * b2), color=FAINT, lw=1.2, ls="--", zorder=1)
for b, name, dx, dy in ((b1, "b1", 0.24, -0.22), (b2, "b2", -0.28, 0.10)):
    ax.add_patch(FancyArrowPatch((0, 0), tuple(b), arrowstyle="-|>",
                                 mutation_scale=24, color=INK, lw=2.6, zorder=4))
    ax.text(b[0] + dx, b[1] + dy, name, fontsize=22, fontweight="bold",
            color=INK, ha="center", va="center", zorder=5)

# 다리 1: +3.098 b1 (PRIMARY)
p1 = c1 * b1
ax.add_patch(FancyArrowPatch((0, 0), tuple(p1), arrowstyle="-|>",
                             mutation_scale=26, color=PRIMARY, lw=3.6,
                             linestyle=(0, (6, 3)), zorder=3))
ax.text(0.85, 1.42, "+3.098 along b1", fontsize=20,
        fontweight="bold", color=PRIMARY, ha="center", va="center", zorder=5,
        rotation=30)

# 다리 2: -0.634 b2 = b2 반대 방향으로 되돌아감 (ORANGE)
ax.add_patch(FancyArrowPatch(tuple(p1), tuple(v), arrowstyle="-|>",
                             mutation_scale=26, color=ORANGE, lw=3.6,
                             linestyle=(0, (6, 3)), zorder=3))
mid2 = p1 + 0.5 * (v - p1)
ax.text(mid2[0] + 1.55, mid2[1] + 0.62, "-0.634 along b2", fontsize=20,
        fontweight="bold", color=ORANGE, ha="center", va="center", zorder=5)
ax.text(mid2[0] + 1.55, mid2[1] + 0.32, "(negative = walk backwards)",
        fontsize=15, color=ORANGE, ha="center", va="center", zorder=5)

# v 자체(잉크, 실선 굵게)
ax.add_patch(FancyArrowPatch((0, 0), tuple(v), arrowstyle="-|>",
                             mutation_scale=26, color=INK, lw=3.2, zorder=4))
ax.plot(*v, "o", color=INK, ms=8, zorder=5)
ax.text(v[0] + 0.10, v[1] - 0.34, "v", fontsize=24, fontweight="bold",
        color=INK, ha="center", va="center", zorder=5)

# 제목(그래픽 중심 x)
cx = 1.6
ax.text(cx, 3.15, "v = 3.098 b1 + (-0.634) b2", fontsize=25, fontweight="bold",
        color=INK, ha="center", va="center", zorder=5)
ax.text(cx, 2.72, "two legs in basis B reach the same arrow v = (3, 1)",
        fontsize=17, color=MUTED, ha="center", va="center", zorder=5)

recenter(f, ax)
save(f, str(OUT / "path.webp"))
