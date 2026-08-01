#!/usr/bin/env python3
"""eigenvector-direction-states — 고유벡터 방향 불변 2상태 프레임 렌더 (content-schema §6.1).

상태: general(일반 벡터 — 변환 후 방향이 꺾임) / eigenvector(고유벡터 — 변환 후에도 같은 직선, 길이만 배율).
행렬 A = [[2, 1], [1, 2]] (대칭). 고유값 3(방향 [1,1])·1(방향 [1,-1]) — 실제 계산 기반, 가짜 데이터 아님.

렌더 도구: matplotlib (기하 Scene이 아닌 벡터 플롯 — math-track.md §5 renderer 허용, Manim 미설치).
한글 없음(렌더 폰트 안전 — math-track.md 팔레트·§6.1).
실행: python3 eigenvector-direction-states.py  → ../frames/eigenvector-direction-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "eigenvector-direction-states"

A = np.array([[2.0, 1.0], [1.0, 2.0]])  # 고유값 3([1,1]), 1([1,-1])

XLIM = (-3.6, 5.3)
YLIM = (-2.4, 5.3)

# 일반 벡터 — 변환 후 방향이 꺾이는 예 (고유벡터가 아닌 방향)
GENERAL_VECS = [
    np.array([1.6, 0.4]),
    np.array([0.4, 1.6]),
    np.array([-1.4, 0.6]),
]
# 고유벡터 — 각 고유방향 위의 대표 벡터 (라벨용 고유값 포함)
EIGEN_VECS = [
    (np.array([1.5, 1.5]), 3.0),    # A v = 3 v  → 3배로 성장, 방향 불변
    (np.array([1.5, -1.5]), 1.0),   # A v = 1 v  → 길이도 그대로, 방향 불변
]


def draw_arrow(ax, tail, head, color, ls, lw, alpha=1.0, zorder=3):
    ax.annotate(
        "", xy=(head[0], head[1]), xytext=(tail[0], tail[1]),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, alpha=alpha,
                        linestyle=ls, shrinkA=0, shrinkB=0),
        zorder=zorder,
    )


def base_axes():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 옅은 격자
    for g in range(-4, 6):
        ax.axhline(g, color=MUTED, lw=0.6, alpha=0.18, zorder=0)
        ax.axvline(g, color=MUTED, lw=0.6, alpha=0.18, zorder=0)
    # 원점 축
    ax.axhline(0, color=INK, lw=1.1, alpha=0.55, zorder=1)
    ax.axvline(0, color=INK, lw=1.1, alpha=0.55, zorder=1)

    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect("equal")
    ax.set_xticks(range(-3, 6))
    ax.set_yticks(range(-2, 6))
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    return fig, ax


def legend_and_title(ax, title):
    ax.text(0.02, 0.965, title, transform=ax.transAxes, fontsize=21,
            color=INK, fontweight="bold", va="top")
    ax.text(0.02, 0.905, "A = [[2, 1], [1, 2]]",
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top",
            family="monospace")
    # 범례 (원본 회색 점선 / 변환 파란 실선)
    ax.plot([], [], color=MUTED, ls=(0, (5, 4)), lw=2.4, label="original  v  (before)")
    ax.plot([], [], color=PRIMARY, ls="-", lw=2.8, label="transformed  Av  (after)")
    ax.legend(loc="lower right", frameon=False, fontsize=13, labelcolor=INK)


def render_general():
    fig, ax = base_axes()
    for v in GENERAL_VECS:
        Av = A @ v
        draw_arrow(ax, (0, 0), v, MUTED, (0, (5, 4)), 2.4, alpha=0.9, zorder=3)
        draw_arrow(ax, (0, 0), Av, PRIMARY, "-", 2.8, alpha=1.0, zorder=4)
        # 방향이 바뀌었음을 잇는 옅은 호 대신, 두 화살촉 사이 얇은 회색 연결선
        ax.plot([v[0], Av[0]], [v[1], Av[1]], color=MUTED, lw=1.0,
                alpha=0.35, ls=":", zorder=2)
    legend_and_title(ax, "General vector: direction bends after Av")
    ax.text(0.02, 0.06, "tip swings to a new direction",
            transform=ax.transAxes, fontsize=13.5, color=MUTED, va="bottom")
    _save(fig, "general")


def render_eigenvector():
    fig, ax = base_axes()
    # 고유방향 안내선 (원점 통과 — before/after가 같은 직선 위임을 강조)
    for v, _ in EIGEN_VECS:
        d = v / np.linalg.norm(v)
        t = np.array([-6.0, 6.0])
        ax.plot(t * d[0], t * d[1], color=PRIMARY, lw=1.0, alpha=0.22, zorder=1)

    for v, lam in EIGEN_VECS:
        Av = A @ v
        draw_arrow(ax, (0, 0), v, MUTED, (0, (5, 4)), 2.4, alpha=0.9, zorder=3)
        draw_arrow(ax, (0, 0), Av, PRIMARY, "-", 2.8, alpha=1.0, zorder=4)
        mid = Av * 0.5 + np.array([0.18, 0.18])
        ax.text(mid[0], mid[1], rf"$\lambda = {int(lam)}$", fontsize=15,
                color=PRIMARY, fontweight="bold", zorder=5)
    legend_and_title(ax, "Eigenvector: same line, length x lambda")
    ax.text(0.02, 0.06, "before & after lie on the same line",
            transform=ax.transAxes, fontsize=13.5, color=MUTED, va="bottom")
    _save(fig, "eigenvector")


def _save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_general()
    render_eigenvector()
