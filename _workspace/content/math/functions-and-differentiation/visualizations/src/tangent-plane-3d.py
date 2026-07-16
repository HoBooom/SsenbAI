#!/usr/bin/env python3
"""tangent-plane-3d — 접선에서 접평면으로, 국소 선형 근사 2상태 프레임.

본문 3.2(derivative-and-tangent) "3D로 확장": 굽은 곡면 f(x,y) = sin(1.2x)cos(1.2y)
위 점 P = (0.6, 0.4)의 접평면 L(x,y) = f(P) + f_x(P)(x-x0) + f_y(P)(y-y0).
  f_x = 1.2 cos(1.2x)cos(1.2y),  f_y = -1.2 sin(1.2x)sin(1.2y)  (해석적).
상태:
  full : 전체 뷰 — 굽은 곡면 + P에 닿은 접평면(평면은 P 주변 패치)
  zoom : P ± 0.25 확대 — 곡면과 평면이 거의 겹침. 확대 창의 max |f - L| 을
         grid에서 실측해 프레임에 표기(국소 선형 근사의 정직한 오차).
역할 분리: partial-slice-3d(3.4, 절단=편미분)와 달리 여기는 "확대하면 평면"(근사)만.
두 상태 공통 캔버스(동일 figsize·시점, bbox_inches=None — limits는 zoom이 의미 자체).
프레임 안 한글 없음. 렌더: matplotlib 3D. 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/tangent-plane-3d.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "tangent-plane-3d"
OUT.mkdir(parents=True, exist_ok=True)


def f(x, y):
    return np.sin(1.2 * x) * np.cos(1.2 * y)


X0, Y0 = 0.6, 0.4
FX = 1.2 * np.cos(1.2 * X0) * np.cos(1.2 * Y0)   # f_x(P)
FY = -1.2 * np.sin(1.2 * X0) * np.sin(1.2 * Y0)  # f_y(P)
Z0 = f(X0, Y0)


def L(x, y):
    return Z0 + FX * (x - X0) + FY * (y - Y0)


# 확대 창(P ± 0.25)의 실측 최대 오차
_g = np.linspace(-0.25, 0.25, 240)
_GX, _GY = np.meshgrid(X0 + _g, Y0 + _g)
MAX_ERR = float(np.max(np.abs(f(_GX, _GY) - L(_GX, _GY))))


def new_ax():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(CANVAS)
    ax.set_xlabel("$x$", fontsize=14, color=INK)
    ax.set_ylabel("$y$", fontsize=14, color=INK)
    ax.set_zlabel("$z$", fontsize=14, color=INK)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.view_init(elev=24, azim=-60)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(CANVAS)
    fig.text(0.13, 0.90, r"$f(x,y) = \sin(1.2x)\,\cos(1.2y)$", fontsize=16,
             color=MUTED)
    fig.text(0.13, 0.84, r"$P = (0.6,\ 0.4)$", fontsize=14, color=MUTED)
    return fig, ax


def render_full():
    fig, ax = new_ax()
    g = np.linspace(-2.0, 2.0, 90)
    GX, GY = np.meshgrid(g, g)
    ax.plot_surface(GX, GY, f(GX, GY), color=FAINT, alpha=0.45, linewidth=0,
                    rcount=45, ccount=45, zorder=1)
    p = np.linspace(-0.8, 0.8, 2)
    PX_, PY_ = np.meshgrid(X0 + p, Y0 + p)
    ax.plot_surface(PX_, PY_, L(PX_, PY_), color=PRIMARY, alpha=0.40,
                    linewidth=0, zorder=3)
    ax.scatter([X0], [Y0], [Z0], color=ORANGE, s=110, edgecolor=INK,
               linewidth=1.2, depthshade=False, zorder=10)
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_zlim(-1.4, 1.4)
    fig.text(0.60, 0.90, "tangent plane at $P$", fontsize=16, color=PRIMARY,
             fontweight="bold")
    fig.savefig(OUT / "full.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered full.webp")


def render_zoom():
    fig, ax = new_ax()
    r = 0.25
    g = np.linspace(-r, r, 60)
    GX, GY = np.meshgrid(X0 + g, Y0 + g)
    ax.plot_surface(GX, GY, f(GX, GY), color=MUTED, alpha=0.60, linewidth=0,
                    rcount=30, ccount=30, zorder=1)
    ax.plot_wireframe(GX, GY, L(GX, GY), color=PRIMARY, lw=1.2, rcount=9,
                      ccount=9, zorder=3)
    ax.scatter([X0], [Y0], [Z0], color=ORANGE, s=110, edgecolor=INK,
               linewidth=1.2, depthshade=False, zorder=10)
    ax.set_xlim(X0 - r, X0 + r)
    ax.set_ylim(Y0 - r, Y0 + r)
    zr = abs(FX) * r + abs(FY) * r + 0.06
    ax.set_zlim(Z0 - zr, Z0 + zr)
    fig.text(0.60, 0.90, r"zoom: $P \pm 0.25$", fontsize=16, color=PRIMARY,
             fontweight="bold")
    fig.text(0.60, 0.84, rf"max $|f - L| = {MAX_ERR:.4f}$", fontsize=15,
             color=ORANGE, fontweight="bold")
    fig.savefig(OUT / "zoom.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered zoom.webp (max err = {MAX_ERR:.6f})")


if __name__ == "__main__":
    render_full()
    render_zoom()
