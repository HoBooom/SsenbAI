#!/usr/bin/env python3
"""l1-l2-distance — 같은 두 점, 다른 자(L2 직선 vs L1 계단) 3상태 프레임 렌더 (content-schema §6.1).

상태:
  l2      — L2(유클리드) 직선 경로: (0,0)→(3,4)를 대각선으로 재면 sqrt(3^2+4^2)=5
  l1      — L1(맨해튼) 계단 경로: 격자 도시라 대각선 불가, 가로 3 + 세로 4 = 7
  overlap — 두 경로를 겹쳐, 같은 두 점인데 자에 따라 거리 값이 다름을 대비

학습 포인트: "같은 두 점인데 어떤 자로 재느냐(L2/L1)에 따라 거리 값이 달라진다."
좌표·경로·길이는 모두 실제 값(가짜 장식 아님).

렌더 도구: matplotlib (기하 Scene 아닌 단순 격자 플롯 — math-track.md §5 renderer 허용).
프레임 안에 한글 텍스트를 넣지 않는다(폰트 이슈 — 라벨은 index.json label/alt).
실행: python3 l1-l2-distance.py  → ../frames/l1-l2-distance/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "l1-l2-distance"

# --- 두 점(실제 좌표) ---
P0 = np.array([0.0, 0.0])
P1 = np.array([3.0, 4.0])

# L1 계단 경로: 격자를 따라 오른쪽/위로 번갈아 이동(대각선 불가) → 합 3+4=7
STAIR = np.array([
    [0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2], [3, 3], [3, 4],
], dtype=float)

GMIN, GMAX = 0, 5  # 격자 범위


def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    # 바둑판 격자(도시 도로)
    for k in range(GMIN, GMAX + 1):
        ax.plot([GMIN, GMAX], [k, k], color=MUTED, lw=0.9, alpha=0.35, zorder=1)
        ax.plot([k, k], [GMIN, GMAX], color=MUTED, lw=0.9, alpha=0.35, zorder=1)
    ax.set_xlim(-0.8, 5.6)
    ax.set_ylim(-0.8, 5.4)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def endpoints(ax):
    ax.scatter(*P0, s=130, color=INK, zorder=6)
    ax.scatter(*P1, s=130, color=INK, zorder=6)
    ax.text(P0[0] - 0.12, P0[1] - 0.42, r"$(0,\,0)$", fontsize=17,
            color=INK, ha="center", va="top")
    ax.text(P1[0] + 0.18, P1[1] + 0.12, r"$(3,\,4)$", fontsize=17,
            color=INK, ha="left", va="bottom")


def note(ax, tex):
    ax.text(0.02, 0.96, tex, transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold", va="top")


def render_l2():
    fig, ax = base_ax()
    ax.annotate("", xy=tuple(P1), xytext=tuple(P0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=3.0),
                zorder=5)
    # 직각삼각형 밑변/높이 안내(3, 4)를 옅게
    ax.plot([0, 3, 3], [0, 0, 4], color=MUTED, lw=1.4, ls="--", alpha=0.7, zorder=2)
    ax.text(1.5, -0.28, r"$3$", fontsize=16, color=MUTED, ha="center", va="top")
    ax.text(3.18, 2.0, r"$4$", fontsize=16, color=MUTED, ha="left", va="center")
    endpoints(ax)
    note(ax, r"$L2:\ \sqrt{3^2 + 4^2} = 5$")
    save(fig, "l2")


def render_l1():
    fig, ax = base_ax()
    ax.plot(STAIR[:, 0], STAIR[:, 1], color=PRIMARY, lw=3.0,
            solid_capstyle="round", zorder=5)
    ax.scatter(STAIR[1:-1, 0], STAIR[1:-1, 1], s=34, color=PRIMARY, zorder=5)
    endpoints(ax)
    note(ax, r"$L1:\ 3 + 4 = 7$")
    save(fig, "l1")


def render_overlap():
    fig, ax = base_ax()
    # L1 계단(옅게) + L2 직선(진하게) 겹쳐 대비
    ax.plot(STAIR[:, 0], STAIR[:, 1], color=PRIMARY, lw=3.0, alpha=0.4,
            solid_capstyle="round", zorder=4)
    ax.annotate("", xy=tuple(P1), xytext=tuple(P0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=3.0),
                zorder=5)
    ax.text(1.05, 2.55, r"$L2 = 5$", fontsize=18, color=PRIMARY,
            fontweight="bold", rotation=53, rotation_mode="anchor",
            ha="center", va="bottom")
    ax.text(2.55, 0.9, r"$L1 = 7$", fontsize=18, color=PRIMARY,
            alpha=0.85, ha="left", va="center")
    endpoints(ax)
    note(ax, r"$L2 = 5 \;\;\neq\;\; L1 = 7$")
    save(fig, "overlap")


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (L2=5, L1=7)")


if __name__ == "__main__":
    render_l2()
    render_l1()
    render_overlap()
