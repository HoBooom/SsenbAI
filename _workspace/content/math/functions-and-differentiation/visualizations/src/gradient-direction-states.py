#!/usr/bin/env python3
"""gradient-direction-states — 편미분 → gradient 합성 3상태 프레임 렌더 (content-schema §6.1).

상태: east(동서 편미분 화살표만) / north(남북 편미분 화살표만) /
      gradient(둘을 합친 gradient 화살표 = 최대 경사 방향).
등고선 지형 f(x,y)=x^2+y^2 위 한 점 (1.5, 1.0)에서 실제 gradient (2x, 2y)=(3.0, 2.0)을
성분별로 보여 준 뒤 합친다(가짜 데이터 아님 — 실제 편미분 값).

한글 없음(숫자·기호·화살표만). 렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 gradient-direction-states.py  → ../frames/gradient-direction-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "gradient-direction-states"

# 지형 f(x,y) = x^2 + y^2, 관찰 지점과 그 지점의 실제 편미분
PX, PY = 1.5, 1.0
GX, GY = 2 * PX, 2 * PY   # ∂f/∂x = 2x = 3.0,  ∂f/∂y = 2y = 2.0
SCALE = 0.5               # 화살표 표시 배율(라벨 숫자는 실제 편미분 값)

XLIM = (-3.8, 4.6)
YLIM = (-3.2, 3.4)


def base_axes():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 등고선 f = x^2 + y^2 (원형 — gradient가 등고선에 수직임을 눈으로 보이게)
    gx = np.linspace(XLIM[0], XLIM[1], 400)
    gy = np.linspace(YLIM[0], YLIM[1], 400)
    XX, YY = np.meshgrid(gx, gy)
    ZZ = XX**2 + YY**2
    levels = [0.5, 1.5, 3.25, 5.0, 7.5, 10.5, 14.0]  # 3.25 = 점 (1.5,1.0) 통과 등고선
    cs = ax.contour(XX, YY, ZZ, levels=levels, colors=MUTED, linewidths=1.1, alpha=0.7)
    ax.clabel(cs, levels=[3.25], fmt=lambda v: "3.25", fontsize=10, colors=MUTED)

    ax.set_aspect("equal")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("y", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    # 관찰 지점
    ax.plot(PX, PY, marker="o", markersize=11, color=PRIMARY, zorder=6)
    ax.annotate(r"$(1.5,\ 1.0)$", xy=(PX, PY), xytext=(PX - 1.35, PY - 0.55),
                fontsize=13, color=INK, zorder=6)

    ax.text(0.02, 0.95, r"$f(x,y) = x^2 + y^2$", transform=ax.transAxes,
            fontsize=16, color=MUTED)
    return fig, ax


def arrow(ax, x0, y0, dx, dy, color, lw=2.6, alpha=1.0, ls="-"):
    ax.annotate("", xy=(x0 + dx, y0 + dy), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                alpha=alpha, linestyle=ls, mutation_scale=22),
                zorder=5)


def render_east():
    fig, ax = base_axes()
    arrow(ax, PX, PY, GX * SCALE, 0.0, PRIMARY)
    ax.text(0.02, 0.88, r"$\partial f / \partial x = 3.0$", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold")
    ax.annotate(r"$3.0$", xy=(PX + GX * SCALE, PY), xytext=(PX + GX * SCALE - 0.15, PY + 0.22),
                fontsize=14, color=PRIMARY, zorder=6)
    save(fig, "east")


def render_north():
    fig, ax = base_axes()
    arrow(ax, PX, PY, 0.0, GY * SCALE, PRIMARY)
    ax.text(0.02, 0.88, r"$\partial f / \partial y = 2.0$", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold")
    ax.annotate(r"$2.0$", xy=(PX, PY + GY * SCALE), xytext=(PX + 0.15, PY + GY * SCALE - 0.15),
                fontsize=14, color=PRIMARY, zorder=6)
    save(fig, "north")


def render_gradient():
    fig, ax = base_axes()
    ex, ey = GX * SCALE, GY * SCALE
    # 두 성분 화살표(흐리게)
    arrow(ax, PX, PY, ex, 0.0, PRIMARY, lw=1.8, alpha=0.35)
    arrow(ax, PX, PY, 0.0, ey, PRIMARY, lw=1.8, alpha=0.35)
    # 합성 평행사변형 안내선(점선)
    ax.plot([PX + ex, PX + ex], [PY, PY + ey], color=MUTED, lw=1.0, ls="--", alpha=0.7, zorder=3)
    ax.plot([PX, PX + ex], [PY + ey, PY + ey], color=MUTED, lw=1.0, ls="--", alpha=0.7, zorder=3)
    # 합쳐진 gradient 화살표(진하게) — 최대 경사 방향
    arrow(ax, PX, PY, ex, ey, PRIMARY, lw=3.0)
    ax.text(0.02, 0.88, r"$\nabla f = (3.0,\ 2.0)$", transform=ax.transAxes,
            fontsize=20, color=PRIMARY, fontweight="bold")
    ax.annotate(r"$\nabla f$", xy=(PX + ex, PY + ey), xytext=(PX + ex + 0.12, PY + ey + 0.12),
                fontsize=16, color=PRIMARY, fontweight="bold", zorder=6)
    save(fig, "gradient")


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_east()
    render_north()
    render_gradient()
