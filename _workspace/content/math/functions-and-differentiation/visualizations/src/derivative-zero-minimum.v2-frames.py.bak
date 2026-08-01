#!/usr/bin/env python3
"""derivative-zero-minimum — 손실 곡면에서 미분이 0인 곳, 2상태 프레임.

본문 3.2(derivative-and-tangent) "AI 연결": 손실 그릇 L(x,y) = 0.6x^2 + 0.4y^2 위
  slope   : 경사진 지점 P1 = (1.1, 0.8) — 접평면이 기울어짐(내리막이 남아 있음)
  minimum : 최소점 (0, 0) — 접평면이 수평(기울기 0, 더 내려갈 곳 없음 = 학습이 멈춤)
접평면 계수는 해석적 실계산: L_x = 1.2x, L_y = 0.8y (P1에서 1.32, 0.64 / 최소점 0, 0).
ch2 loss-landscape(길쭉한 골짜기의 지그재그 경로)와 달리 여기는 접평면의 기울어짐/수평이
주인공 — gradient 벡터·하강 경로는 그리지 않는다(후속 절 소관).
두 상태 공통 캔버스(동일 limits·시점). 프레임 안 한글 없음. 렌더: matplotlib 3D.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/derivative-zero-minimum.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "derivative-zero-minimum"
OUT.mkdir(parents=True, exist_ok=True)


def Lf(x, y):
    return 0.6 * x**2 + 0.4 * y**2


def plane(x0, y0, x, y):
    lx, ly = 1.2 * x0, 0.8 * y0          # 해석적 편미분 L_x, L_y
    return Lf(x0, y0) + lx * (x - x0) + ly * (y - y0)


assert np.allclose([1.2 * 1.1, 0.8 * 0.8], [1.32, 0.64])
assert np.allclose([1.2 * 0.0, 0.8 * 0.0], [0.0, 0.0])


def render(x0, y0, name, note, note_col):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(CANVAS)
    g = np.linspace(-1.6, 1.6, 90)
    GX, GY = np.meshgrid(g, g)
    ax.plot_surface(GX, GY, Lf(GX, GY), color=FAINT, alpha=0.42, linewidth=0,
                    rcount=45, ccount=45, zorder=1)
    p = np.linspace(-0.42, 0.42, 2)
    PX_, PY_ = np.meshgrid(x0 + p, y0 + p)
    ax.plot_surface(PX_, PY_, plane(x0, y0, PX_, PY_), color=PRIMARY,
                    alpha=0.55, linewidth=0, zorder=3)
    ax.scatter([x0], [y0], [Lf(x0, y0)], color=ORANGE, s=64, depthshade=False,
               zorder=6)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)
    ax.set_zlim(0, 2.7)
    ax.set_xlabel("$x$", fontsize=14, color=INK)
    ax.set_ylabel("$y$", fontsize=14, color=INK)
    ax.set_zlabel("$L$", fontsize=14, color=INK)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.view_init(elev=22, azim=-58)
    for pane_ in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane_.set_facecolor(CANVAS)
    fig.text(0.13, 0.90, r"$L(x,y) = 0.6x^2 + 0.4y^2$", fontsize=16,
             color=MUTED)
    fig.text(0.60, 0.90, note, fontsize=16, color=note_col, fontweight="bold")
    fig.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render(1.1, 0.8, "slope", "tilted — downhill exists", ORANGE)
    render(0.0, 0.0, "minimum", "flat — slope $= 0$ (minimum)", PRIMARY)
