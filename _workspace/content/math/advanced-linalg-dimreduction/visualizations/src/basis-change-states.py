#!/usr/bin/env python3
"""basis-change-states — 같은 벡터, 두 좌표계 2상태 프레임 렌더 (content-schema §6.1).

상태: standard(표준 basis — 수평·수직 격자) / rotated(회전된 basis — 기울어진 격자).
같은 2D 벡터 v를 두 좌표계에 겹쳐, "화살표(벡터)는 그대로인데 좌표축을 바꾸면
숫자로 읽는 좌표가 달라진다"를 보인다. 회전 각도(30도)를 실제로 적용해 계산한다(가짜 값 아님).

렌더 도구: matplotlib (기하 Scene이 아닌 벡터 플롯 — math-track.md §5 renderer 허용, Manim 미설치).
실행: python3 basis-change-states.py  → ../frames/basis-change-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "basis-change-states"

V = np.array([3.0, 1.0])          # 데이터 벡터 — 두 상태에서 물리적으로 동일한 화살표
THETA = np.deg2rad(30.0)          # 회전된 basis의 회전각(실제 적용)

XLIM = (-1.6, 4.6)
YLIM = (-2.4, 2.6)


def basis(theta: float) -> np.ndarray:
    """열이 basis 벡터 b1, b2인 2x2 행렬 P (표준 basis면 단위행렬)."""
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, -s], [s, c]])   # b1=(c,s), b2=(-s,c)


def coords_in(P: np.ndarray, v: np.ndarray) -> np.ndarray:
    """v를 basis P로 읽은 좌표 [v]_B = P^{-1} v (P가 직교면 P^T v)."""
    return np.linalg.solve(P, v)


def draw_lattice(ax, P: np.ndarray) -> None:
    """basis P가 정의하는 격자선(기울어진 눈금)을 그린다."""
    b1, b2 = P[:, 0], P[:, 1]
    rng = range(-5, 6)
    t = np.linspace(-6, 6, 2)
    for i in rng:
        # b2 방향으로 뻗는 선(등간격 i*b1 지나감)
        p0 = i * b1 + t[0] * b2
        p1 = i * b1 + t[1] * b2
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=MUTED, lw=0.7, alpha=0.45, zorder=1)
        # b1 방향으로 뻗는 선(등간격 i*b2 지나감)
        q0 = i * b2 + t[0] * b1
        q1 = i * b2 + t[1] * b1
        ax.plot([q0[0], q1[0]], [q0[1], q1[1]], color=MUTED, lw=0.7, alpha=0.45, zorder=1)


def arrow(ax, tip, color, lw, tail=(0.0, 0.0), z=5, alpha=1.0):
    ax.annotate("", xy=(tip[0], tip[1]), xytext=(tail[0], tail[1]),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, alpha=alpha,
                                mutation_scale=22), zorder=z)


def render(state: str, theta: float, title: str) -> None:
    P = basis(theta)
    b1, b2 = P[:, 0], P[:, 1]
    c = coords_in(P, V)               # [v]_B 좌표(두 성분)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    # 두 상태의 픽셀 매핑을 동일하게 고정 — 상태를 전환해도 벡터 v가 화면에서 움직이지 않게(학습 포인트).
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)

    draw_lattice(ax, P)

    # 원점 강조 + basis 벡터(축) — INK
    ax.plot(0, 0, marker="o", markersize=6, color=INK, zorder=6)
    arrow(ax, b1, INK, 2.6, z=6)
    arrow(ax, b2, INK, 2.6, z=6)
    b1_name, b2_name = ("e1", "e2") if theta == 0.0 else ("b1", "b2")
    ax.annotate(b1_name, xy=b1 * 1.02, xytext=(b1[0] + 0.12, b1[1] - 0.18),
                fontsize=15, color=INK, fontweight="bold")
    ax.annotate(b2_name, xy=b2 * 1.02, xytext=(b2[0] - 0.34, b2[1] + 0.06),
                fontsize=15, color=INK, fontweight="bold")

    # v를 basis 방향으로 분해하는 안내선(격자 위 좌표 읽기) — MUTED 점선
    mid = c[0] * b1                    # origin -> c1*b1
    ax.plot([0, mid[0]], [0, mid[1]], color=PRIMARY, lw=1.3, ls="--", alpha=0.55, zorder=3)
    ax.plot([mid[0], V[0]], [mid[1], V[1]], color=PRIMARY, lw=1.3, ls="--", alpha=0.55, zorder=3)

    # 데이터 벡터 v — PRIMARY(두 상태에서 동일한 화살표)
    arrow(ax, V, PRIMARY, 3.2, z=7)
    ax.plot(V[0], V[1], marker="o", markersize=9, color=PRIMARY, zorder=8)
    ax.annotate("v", xy=V, xytext=(V[0] + 0.14, V[1] + 0.10),
                fontsize=18, color=PRIMARY, fontweight="bold")

    # 좌표 읽기 텍스트
    coord_txt = f"v = {c[0]:.2f} {b1_name} + ({c[1]:.2f}) {b2_name}"
    ax.text(0.03, 0.94, title, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, coord_txt, transform=ax.transAxes, fontsize=16, color=INK)
    ax.text(0.03, 0.81, "same arrow v = (3.0, 1.0) in the plane", transform=ax.transAxes,
            fontsize=12, color=MUTED)

    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect("equal")
    for spine in ["top", "right", "left", "bottom"]:
        ax.spines[spine].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  coords={c[0]:.4f}, {c[1]:.4f}")


if __name__ == "__main__":
    render("standard", 0.0, "Standard basis")
    render("rotated", THETA, "Rotated basis (30 deg)")
