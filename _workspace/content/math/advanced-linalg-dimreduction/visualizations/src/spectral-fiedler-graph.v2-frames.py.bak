#!/usr/bin/env python3
"""spectral-fiedler-graph — 두 커뮤니티 그래프와 Fiedler vector 성분값 1상태.

본문 7.6 "그래프 스펙트럼": 그래프 고유벡터가 추상 계산이 아니라 "노드마다
부여되는 새 좌표"임을 보인다 — 약하게 연결된 두 K4 커뮤니티(8노드)의
라플라시안에서 두 번째로 작은 고유값의 고유벡터(Fiedler vector)를 실제로
계산해, 성분 부호(음수 = 파랑 / 양수 = 주황)로 군집이 갈라지는 모습을 표시.
부호 임의성은 "노드 1의 성분 < 0"으로 고정(결정론).
상태: split (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/spectral-fiedler-graph.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "spectral-fiedler-graph"
OUT.mkdir(parents=True, exist_ok=True)

# 그래프: 노드 0~3 = 커뮤니티 A(완전연결), 4~7 = 커뮤니티 B(완전연결), 3-4 = 약한 다리
edges_a = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
edges_b = [(4, 5), (4, 6), (4, 7), (5, 6), (5, 7), (6, 7)]
bridge = (3, 4)
W = np.zeros((8, 8))
for i, j in edges_a + edges_b + [bridge]:
    W[i, j] = W[j, i] = 1.0
L = np.diag(W.sum(axis=1)) - W
w, v = np.linalg.eigh(L)
fied = v[:, 1]
if fied[0] > 0:               # 부호 고정: 노드 1(왼쪽 커뮤니티)의 성분이 음수
    fied = -fied

pos = {0: (-4.3, 0.0), 1: (-2.9, 1.25), 2: (-2.9, -1.25), 3: (-1.5, 0.0),
       4: (1.5, 0.0), 5: (2.9, 1.25), 6: (2.9, -1.25), 7: (4.3, 0.0)}

f, ax = fig()

# 커뮤니티 내부 간선(잉크), 다리 간선(점선 강조)
for i, j in edges_a + edges_b:
    (x0, y0), (x1, y1) = pos[i], pos[j]
    ax.plot([x0, x1], [y0, y1], color=INK, lw=2.2, zorder=1, alpha=0.55)
(x0, y0), (x1, y1) = pos[bridge[0]], pos[bridge[1]]
ax.plot([x0, x1], [y0, y1], color=MUTED, lw=3.0, ls=(0, (5, 3)), zorder=1)
ax.text(0, 0.34, "weak link", fontsize=16, color=MUTED, fontweight="bold",
        ha="center", va="center", zorder=4)

# 부호 경계(세로 점선)
ax.plot([0, 0], [-2.35, 2.1], color=INK, lw=2.0, ls=(0, (6, 4)), zorder=1)
ax.text(-0.25, -2.62, "f < 0", fontsize=18, fontweight="bold", color=PRIMARY,
        ha="right", va="center")
ax.text(0.25, -2.62, "f > 0", fontsize=18, fontweight="bold", color=ORANGE,
        ha="left", va="center")

# 노드(각진 사각) + Fiedler 성분값
NS = 0.62
for k in range(8):
    x, y = pos[k]
    neg = fied[k] < 0
    ax.add_patch(Rectangle((x - NS / 2, y - NS / 2), NS, NS,
                           facecolor=PRIMARY_FILL if neg else ORANGE_FILL,
                           edgecolor=PRIMARY if neg else ORANGE,
                           linewidth=2.8, joinstyle="miter", zorder=3))
    ax.text(x, y, str(k + 1), fontsize=18, fontweight="bold", color=INK,
            ha="center", va="center", zorder=4)
    dy = 0.62 if y >= 1.0 else -0.62
    ax.text(x, y + dy + (0.06 if dy > 0 else -0.06), f"{fied[k]:+.2f}",
            fontsize=15.5, fontweight="bold",
            color=PRIMARY if neg else ORANGE, ha="center",
            va="bottom" if dy > 0 else "top", zorder=4)

# 제목
ax.text(0, 3.15, "Fiedler vector: one number per node splits the graph",
        fontsize=24, fontweight="bold", color=INK, ha="center", va="center")
ax.text(0, 2.68, "sign of the component (- blue / + orange) = which community the node belongs to",
        fontsize=16.5, color=MUTED, ha="center", va="center")

recenter(f, ax)
save(f, str(OUT / "split.webp"))
