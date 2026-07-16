#!/usr/bin/env python3
"""partial-slice-3d — "다른 변수를 고정하고 한 방향으로 자른다" 편미분 정의 동작 2상태.

본문 3.3 "편미분 — 한 방향으로만 살짝 움직여 보기": 기존 gradient-direction-states는
결과(등고선 위 화살표)만 보여줌 — 이 그림은 정의 동작 자체(곡면 절단→단면 곡선→접선).
지형·지점은 §3 공통: f(x,y) = x^2 + y^2, P = (1.5, 1.0), f(P) = 3.25 (실측).
상태:
  x-slice : y = 1.0 고정 평면 절단 → 단면 z = x^2 + 1,     접선 기울기 ∂f/∂x = 3.0
  y-slice : x = 1.5 고정 평면 절단 → 단면 z = 2.25 + y^2,  접선 기울기 ∂f/∂y = 2.0
두 상태 공통 캔버스(동일 figsize·limits·시점, bbox_inches=None — 상태 점프 시 크기 고정).
프레임 안 한글 없음. 렌더: matplotlib 3D (곡면 절단은 2D로 표현 불가 — §4.1).
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/partial-slice-3d.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "partial-slice-3d"
OUT.mkdir(parents=True, exist_ok=True)

# ---- 지형·지점 (실측) ----
PX, PY = 1.5, 1.0
PZ = PX**2 + PY**2                 # 3.25
DFDX, DFDY = 2 * PX, 2 * PY        # 3.0, 2.0
LIM = 2.2                          # x·y 범위
ZTOP = 8.0

XX, YY = np.meshgrid(np.linspace(-LIM, LIM, 80), np.linspace(-LIM, LIM, 80))
ZZ = XX**2 + YY**2


def base():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_subplot(111, projection="3d")
    ax.set_facecolor(CANVAS)
    # 곡면(옅게 — 강조는 단면 곡선·접선에)
    ax.plot_surface(XX, YY, ZZ, color=FAINT, alpha=0.30, linewidth=0,
                    antialiased=True, rcount=40, ccount=40, zorder=1)
    ax.scatter([PX], [PY], [PZ], color=INK, s=55, depthshade=False, zorder=8)
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_zlim(0, ZTOP)
    ax.set_xlabel("$x$", fontsize=14, color=INK)
    ax.set_ylabel("$y$", fontsize=14, color=INK)
    ax.set_zlabel("$z$", fontsize=14, color=INK)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.view_init(elev=22, azim=-62)
    ax.xaxis.pane.set_facecolor(CANVAS)
    ax.yaxis.pane.set_facecolor(CANVAS)
    ax.zaxis.pane.set_facecolor(CANVAS)
    f.text(0.14, 0.90, r"$f(x,y) = x^2 + y^2$", fontsize=17, color=MUTED)
    f.text(0.14, 0.84, r"$P = (1.5,\ 1.0),\ \ f(P) = 3.25$", fontsize=14,
           color=MUTED)
    return f, ax


def slice_plane(ax, axis):
    """절단 평면(반투명 블루)."""
    tt, zz = np.meshgrid(np.linspace(-LIM, LIM, 2), np.linspace(0, ZTOP, 2))
    if axis == "x":            # y = PY 고정
        ax.plot_surface(tt, np.full_like(tt, PY), zz, color=PRIMARY,
                        alpha=0.10, linewidth=0, zorder=2)
    else:                      # x = PX 고정
        ax.plot_surface(np.full_like(tt, PX), tt, zz, color=PRIMARY,
                        alpha=0.10, linewidth=0, zorder=2)


def render(axis):
    f, ax = base()
    slice_plane(ax, axis)
    t = np.linspace(-LIM, LIM, 200)
    s = np.linspace(-0.7, 0.7, 2)          # 접선 구간(지점 ± 0.7)
    if axis == "x":
        # 단면 곡선 z = x^2 + 1 (y = 1.0 고정), 접선 기울기 3.0
        ax.plot(t, np.full_like(t, PY), t**2 + PY**2, color=PRIMARY, lw=4.0,
                zorder=6)
        ax.plot(PX + s, np.full_like(s, PY), PZ + DFDX * s, color=ORANGE,
                lw=3.6, zorder=7)
        f.text(0.60, 0.90, r"$y$ fixed at $1.0$", fontsize=16, color=PRIMARY,
               fontweight="bold")
        f.text(0.60, 0.84, r"slice: $z = x^2 + 1$", fontsize=14, color=PRIMARY)
        f.text(0.60, 0.78, r"$\partial f/\partial x = 3.0$", fontsize=17,
               color=ORANGE, fontweight="bold")
        name = "x-slice"
    else:
        # 단면 곡선 z = 2.25 + y^2 (x = 1.5 고정), 접선 기울기 2.0
        ax.plot(np.full_like(t, PX), t, PX**2 + t**2, color=PRIMARY, lw=4.0,
                zorder=6)
        ax.plot(np.full_like(s, PX), PY + s, PZ + DFDY * s, color=ORANGE,
                lw=3.6, zorder=7)
        f.text(0.60, 0.90, r"$x$ fixed at $1.5$", fontsize=16, color=PRIMARY,
               fontweight="bold")
        f.text(0.60, 0.84, r"slice: $z = 2.25 + y^2$", fontsize=14,
               color=PRIMARY)
        f.text(0.60, 0.78, r"$\partial f/\partial y = 2.0$", fontsize=17,
               color=ORANGE, fontweight="bold")
        name = "y-slice"
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    render("x")
    render("y")
