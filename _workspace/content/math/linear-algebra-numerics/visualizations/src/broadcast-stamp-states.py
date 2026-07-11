#!/usr/bin/env python3
"""broadcast-stamp-states — broadcasting 3상태 프레임 렌더 (content-schema §6.1).

상태: vector(작은 (3,) 벡터가 (2,3) 행렬과 만남)
      / stamp((3,) 벡터가 각 행에 도장처럼 복제 -> (2,3))
      / result(X + v = 결과).
실제 배열 값(X=[[1,2,3],[4,5,6]], v=[10,20,30]) 기반 — 가짜 데이터 아님.

렌더 도구: matplotlib (기하 Scene이 아닌 셀 격자 도식 — math-track.md §5 renderer 허용).
실행: python3 broadcast-stamp-states.py  → ../frames/broadcast-stamp-states/{state}.webp
텍스트는 전부 영문(렌더 이미지에 한글 금지).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "broadcast-stamp-states"

X = [[1, 2, 3], [4, 5, 6]]
V = [10, 20, 30]
RESULT = [[11, 22, 33], [14, 25, 36]]

CELL = 1.0  # 셀 한 변


def draw_grid(ax, x0, y_top, values, edge, text_color, fill=CANVAS,
              alpha=1.0, dashed=False, fontweight="normal"):
    """values(2D list)를 x0에서 시작, y_top을 맨 윗행 상단으로 하여 격자로 그린다."""
    ls = (0, (4, 3)) if dashed else "solid"
    for i, row in enumerate(values):
        for j, val in enumerate(row):
            x = x0 + j * CELL
            y = y_top - (i + 1) * CELL
            ax.add_patch(Rectangle((x, y), CELL, CELL, facecolor=fill,
                                   edgecolor=edge, linewidth=2.0, linestyle=ls,
                                   alpha=alpha, zorder=2))
            ax.text(x + CELL / 2, y + CELL / 2, str(val), ha="center",
                    va="center", fontsize=22, color=text_color, alpha=alpha,
                    fontweight=fontweight, zorder=3)


def sign(ax, x, y, s):
    ax.text(x, y, s, ha="center", va="center", fontsize=30, color=INK, zorder=3)


def shape_label(ax, x_center, y, text, color):
    ax.text(x_center, y, text, ha="center", va="center", fontsize=15,
            color=color, style="italic", zorder=3)


def base(state, title):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-0.6, 12.4)
    ax.set_ylim(-0.9125, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(5.9, 5.7, title, ha="center", va="center", fontsize=19,
            color=INK, fontweight="bold")
    return fig, ax


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


# 공통 배치 좌표
X0, XTOP = 0.7, 4.5           # X 행렬 (top row upper edge y=4.5 -> rows y 3.5..4.5, 2.5..3.5)
VX = 5.6                      # v 블록 x 시작
PLUS_X = 4.9


def state_vector():
    fig, ax = base("vector", "A (3,) vector meets a (2, 3) matrix")
    draw_grid(ax, X0, XTOP, X, edge=INK, text_color=INK)
    shape_label(ax, X0 + 1.5, 2.1, "X : shape (2, 3)", INK)
    sign(ax, PLUS_X, 3.5, "+")
    # v: 한 줄 (3,) — 세로 중앙(y 3.0..4.0)
    draw_grid(ax, VX, 4.0, [V], edge=PRIMARY, text_color=PRIMARY, fontweight="bold")
    shape_label(ax, VX + 1.5, 2.1, "v : shape (3,)  (just one row)", PRIMARY)
    ax.text(5.9, 0.5, "Shapes differ. Can we still add them?  ->",
            ha="center", va="center", fontsize=15, color=MUTED)
    save(fig, "vector")


def state_stamp():
    fig, ax = base("stamp", "The (3,) vector is stamped onto each row  ->  (2, 3)")
    draw_grid(ax, X0, XTOP, X, edge=INK, text_color=INK)
    shape_label(ax, X0 + 1.5, 2.1, "X : (2, 3)", INK)
    sign(ax, PLUS_X, 3.5, "+")
    # v 확장: row0 = 실제, row1 = 복제(점선/반투명)
    draw_grid(ax, VX, XTOP, [V], edge=PRIMARY, text_color=PRIMARY, fontweight="bold")
    draw_grid(ax, VX, XTOP - CELL, [V], edge=PRIMARY, text_color=PRIMARY,
              alpha=0.45, dashed=True, fontweight="bold")
    # 복제 화살표 (row0 -> row1)
    ax.add_patch(FancyArrowPatch(
        (VX + 3.35, 3.9), (VX + 3.35, 2.9),
        connectionstyle="arc3,rad=-0.55", arrowstyle="-|>",
        mutation_scale=18, color=MUTED, lw=1.8, zorder=4))
    ax.text(VX + 4.15, 3.4, "same row\ncopied", ha="left", va="center",
            fontsize=13, color=MUTED)
    shape_label(ax, VX + 1.5, 2.1, "v stretched: (3,) -> (2, 3)", PRIMARY)
    save(fig, "stamp")


def state_result():
    fig, ax = base("result", "X + v  =  result   (every row got the same v)")
    rx0, rvx = 0.3, 4.8
    eq_x, res_x = 8.15, 8.75
    draw_grid(ax, rx0, XTOP, X, edge=INK, text_color=INK)
    sign(ax, 3.9, 3.5, "+")
    # v 확장 두 줄 (실선, 실제로 더해지는 값)
    draw_grid(ax, rvx, XTOP, [V, V], edge=PRIMARY, text_color=PRIMARY,
              fontweight="bold")
    sign(ax, eq_x, 3.5, "=")
    draw_grid(ax, res_x, XTOP, RESULT, edge=PRIMARY, text_color=INK,
              fontweight="bold")
    shape_label(ax, res_x + 1.5, 2.1, "result : (2, 3)", INK)
    ax.text(5.9, 0.5, "row 0: 1,2,3 + 10,20,30   row 1: 4,5,6 + 10,20,30",
            ha="center", va="center", fontsize=14, color=MUTED)
    save(fig, "result")


if __name__ == "__main__":
    state_vector()
    state_stamp()
    state_result()
