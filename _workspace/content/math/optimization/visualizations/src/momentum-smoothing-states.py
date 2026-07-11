#!/usr/bin/env python3
"""momentum-smoothing-states — 좁고 긴 계곡에서 경사하강 vs Momentum 2상태 프레임 (content-schema §6.1).

상태: plain-gd(그냥 경사하강 — 좌우 지그재그) / momentum(관성 — 지그재그 상쇄·계곡 따라 가속).
손실 L(x,y)=x^2+25y^2 (곡률: x축 2, y축 50 → 좁고 긴 계곡) 위에서 실제 최적화 경로를 계산해 그린다.
안정 조건: 그냥 경사하강은 y축 곡률 50 때문에 lr<2/50=0.04 여야 발산하지 않는다 → lr=0.038(경계 근처, 지그재그 지속).

렌더 도구: matplotlib (기하 Scene이 아닌 등고선 플롯 — math-track.md §5 renderer 허용).
실행: python3 momentum-smoothing-states.py  → ../frames/momentum-smoothing-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "momentum-smoothing-states"
START = np.array([4.5, 1.0])  # 두 상태 공통 출발점


def grad(p: np.ndarray) -> np.ndarray:
    # L(x,y) = x^2 + 25 y^2  →  ∇L = (2x, 50y)
    return np.array([2.0 * p[0], 50.0 * p[1]])


def path_gd(lr: float, steps: int) -> np.ndarray:
    p = START.copy()
    path = [p.copy()]
    for _ in range(steps):
        p = p - lr * grad(p)
        path.append(p.copy())
    return np.array(path)


def path_momentum(lr: float, beta: float, steps: int) -> np.ndarray:
    p = START.copy()
    v = np.zeros(2)
    path = [p.copy()]
    for _ in range(steps):
        v = beta * v + grad(p)   # v_t = β v_{t-1} + ∇L
        p = p - lr * v
        path.append(p.copy())
    return np.array(path)


STATES = {
    "plain-gd": {
        "path": path_gd(0.038, 26),
        "title": "Plain gradient descent",
        "note": "lr = 0.038",
        "detail": "26 steps  -  zig-zags across the valley, still far from the bottom",
    },
    "momentum": {
        "path": path_momentum(0.009, 0.9, 15),
        "title": "With momentum",
        "note": "lr = 0.009,  beta = 0.9",
        "detail": "15 steps  -  swings cancel out, glides down to the bottom",
    },
}


def render(state: str, cfg: dict) -> None:
    path = cfg["path"]

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    xlim = (-1.3, 5.0)
    ylim = (-1.45, 1.45)

    # 손실 등고선 — 좁고 긴 계곡(가로로 늘어난 타원)
    gx = np.linspace(xlim[0], xlim[1], 400)
    gy = np.linspace(ylim[0], ylim[1], 400)
    GX, GY = np.meshgrid(gx, gy)
    L = GX**2 + 25.0 * GY**2
    ax.contour(GX, GY, L, levels=[1, 4, 10, 20, 35, 55, 80],
               colors=MUTED, linewidths=1.0, alpha=0.55, zorder=1)

    # 최소점(계곡 바닥)
    ax.plot(0, 0, marker="*", markersize=18, color=INK, zorder=2)
    ax.text(0.06, 0.10, "minimum", fontsize=12, color=INK, zorder=2)

    # 최적화 경로
    ax.plot(path[:, 0], path[:, 1], color=PRIMARY, linewidth=1.6, alpha=0.55, zorder=3)
    ax.plot(path[:, 0], path[:, 1], marker="o", markersize=6, linestyle="none",
            color=PRIMARY, zorder=4)
    for i in range(len(path) - 1):
        ax.annotate(
            "", xy=(path[i + 1, 0], path[i + 1, 1]),
            xytext=(path[i, 0], path[i, 1]),
            arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.5, alpha=0.85),
            zorder=5,
        )
    # 출발점 강조
    ax.plot(path[0, 0], path[0, 1], marker="o", markersize=12, color=PRIMARY, zorder=6)
    ax.text(path[0, 0] + 0.06, path[0, 1] + 0.10, "start", fontsize=12,
            color=PRIMARY, fontweight="bold", zorder=6)

    # 텍스트 라벨
    ax.text(0.025, 0.95, cfg["title"], transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.025, 0.885, cfg["note"], transform=ax.transAxes, fontsize=14,
            color=INK, va="top")
    ax.text(0.025, 0.03, cfg["detail"], transform=ax.transAxes, fontsize=13,
            color=MUTED, va="bottom")
    ax.text(0.975, 0.95, r"$L(x,y) = x^2 + 25\,y^2$", transform=ax.transAxes,
            fontsize=15, color=MUTED, ha="right", va="top")

    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("y", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp ({len(path) - 1} steps, final={np.round(path[-1], 3)})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg)
