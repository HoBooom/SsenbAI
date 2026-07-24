#!/usr/bin/env python3
"""sparsity-1d-2d-3d-states — 같은 점 개수가 차원이 늘수록 공간을 못 채우는 3상태.

본문 11.4 "차원이 늘어나면 공간이 갑자기 커집니다" 직후: 같은 12개의 점을
1D 선(6칸), 2D 정사각형(36칸), 3D 큐브(216칸)에 배치 — 차원이 늘수록
빈 칸 비율이 급격히 커진다(희박성). 점 좌표는 고정 시드 난수(rng(21)),
세 상태 모두 같은 12개 점의 앞쪽 좌표를 재사용(1D는 x, 2D는 x·y, 3D는 x·y·z).
occupied 칸 수는 실제 계산값.
상태: dim-1 / dim-2 / dim-3. 3상태 공통 캔버스(bbox_inches 미사용).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/sparsity-1d-2d-3d-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "sparsity-1d-2d-3d-states"
OUT.mkdir(parents=True, exist_ok=True)

B = 6            # 축당 칸 수
rng = np.random.default_rng(21)
P = rng.random((12, 3))          # 12개 점 (x, y, z)
CELL1 = set(np.floor(P[:, 0] * B).astype(int))
CELL2 = set(map(tuple, np.floor(P[:, :2] * B).astype(int)))
CELL3 = set(map(tuple, np.floor(P * B).astype(int)))


def newfig():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.05)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.3, 9.3)
    ax.set_ylim(-1.35, 6.9)
    return f, ax


def header(f, title, occupied, total):
    f.text(0.05, 0.945, title, fontsize=21, color=PRIMARY, fontweight="bold")
    f.text(0.60, 0.948,
           f"same 12 points  -  occupied cells: {occupied} / {total}",
           fontsize=15, color=INK, fontweight="bold")


def state_1d():
    f, ax = newfig()
    y0 = 2.6
    for i in range(B):
        face = PRIMARY_FILL if i in CELL1 else "#ffffff"
        ax.add_patch(Rectangle((i * 1.34 + 0.0, y0), 1.34, 1.0,
                               facecolor=face, edgecolor=INK, linewidth=2.4,
                               zorder=2, joinstyle="miter"))
    for x in P[:, 0]:
        ax.plot([x * 8.04], [y0 + 0.5], "o", ms=11, color=PRIMARY, zorder=4,
                markeredgecolor=CANVAS, markeredgewidth=1.4)
    ax.text(4.02, 1.7, "1 dimension: 6 cells - every cell has points",
            fontsize=14, color=MUTED, ha="center")
    header(f, "1D line", len(CELL1), B)
    f.savefig(OUT / "dim-1.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


def state_2d():
    f, ax = newfig()
    s = 5.9 / B
    x0, y0 = 1.05, 0.15
    for i in range(B):
        for j in range(B):
            face = PRIMARY_FILL if (i, j) in CELL2 else "#ffffff"
            ax.add_patch(Rectangle((x0 + i * s, y0 + j * s), s, s,
                                   facecolor=face, edgecolor=INK,
                                   linewidth=1.8, zorder=2,
                                   joinstyle="miter"))
    for x, y in P[:, :2]:
        ax.plot([x0 + x * 5.9], [y0 + y * 5.9], "o", ms=10, color=PRIMARY,
                zorder=4, markeredgecolor=CANVAS, markeredgewidth=1.4)
    header(f, "2D square", len(CELL2), B * B)
    f.savefig(OUT / "dim-2.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


def state_3d():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.16, 0.00, 0.68, 0.92], projection="3d")
    ax.set_facecolor(CANVAS)
    ax.set_axis_off()
    ax.set_box_aspect((1, 1, 1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_zlim(0, 1)
    ax.view_init(elev=18, azim=-58)

    # 큐브 12개 모서리 — 보이는 모서리 INK, 뒷모서리 FAINT
    edges = [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)),
             ((1, 0, 0), (1, 1, 0)), ((0, 1, 0), (1, 1, 0)),
             ((0, 0, 1), (1, 0, 1)), ((0, 0, 1), (0, 1, 1)),
             ((1, 0, 1), (1, 1, 1)), ((0, 1, 1), (1, 1, 1)),
             ((0, 0, 0), (0, 0, 1)), ((1, 0, 0), (1, 0, 1)),
             ((0, 1, 0), (0, 1, 1)), ((1, 1, 0), (1, 1, 1))]
    hidden = {((0, 0, 0), (0, 1, 0)), ((0, 1, 0), (1, 1, 0)),
              ((0, 1, 0), (0, 1, 1))}
    for a, b in edges:
        col, lw = ((FAINT, 1.6) if (a, b) in hidden else (INK, 2.4))
        ax.plot(*zip(a, b), color=col, lw=lw)

    # 바닥면 격자(희박성 감각용, FAINT)
    for i in range(1, B):
        t = i / B
        ax.plot([t, t], [0, 1], [0, 0], color=FAINT, lw=0.9)
        ax.plot([0, 1], [t, t], [0, 0], color=FAINT, lw=0.9)

    ax.scatter(P[:, 0], P[:, 1], P[:, 2], s=110, color=PRIMARY,
               edgecolor=CANVAS, linewidth=1.4, depthshade=False)

    f.text(0.5, 0.06, "3 dimensions: 216 cells - almost all empty",
           fontsize=14, color=MUTED, ha="center")
    header(f, "3D cube", len(CELL3), B * B * B)
    f.savefig(OUT / "dim-3.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)


if __name__ == "__main__":
    state_1d()
    state_2d()
    state_3d()
    print(f"rendered 3 states (occupied 1D {len(CELL1)}/6, "
          f"2D {len(CELL2)}/36, 3D {len(CELL3)}/216)")
