#!/usr/bin/env python3
"""jacobian-sensitivity-table — 2입력→2출력 민감도 4개가 2×2 표(행렬)로 정리되는 2상태.

본문 3.4 "Jacobian — 벡터→벡터 함수의 민감도 표" 난점: 민감도들이 왜 행렬이라는
격자에, 그 위치(행=출력, 열=입력)로 들어가는가.
함수·수치는 같은 섹션 code 블록과 동일(실측, numpy 검증):
  y0 = x0^2 + x1,  y1 = 3*x0*x1,  x = (2, 1)
  J = [[dy0/dx0, dy0/dx1], [dy1/dx0, dy1/dx1]] = [[4, 1], [3, 6]]
상태: links(민감도 연결선 4개) / matrix(같은 값·같은 색이 2×2 격자로 착지).
색 규칙: y0 행 = PRIMARY, y1 행 = ORANGE. 두 상태 공통 캔버스(고정 xlim/ylim).
프레임 안 한글 없음. 렌더: matplotlib(vizstyle). 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/jacobian-sensitivity-table.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import numpy as np

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, save, sq)

OUT = Path(__file__).resolve().parent.parent / "frames" / "jacobian-sensitivity-table"
OUT.mkdir(parents=True, exist_ok=True)

# ---- 실측 수치 (code 블록과 동일 함수·지점) ----
x = np.array([2.0, 1.0])
J = np.array([[2 * x[0], 1.0],
              [3 * x[1], 3 * x[0]]])       # [[4, 1], [3, 6]]
assert J.tolist() == [[4.0, 1.0], [3.0, 6.0]]

S = 1.4                                     # 노드 정사각 크기
IN_X, OUT_X = 0.0, 8.6                      # 입력·출력 노드 x
Y_TOP, Y_BOT = 3.3, 0.5                     # 위·아래 노드 하단 y
XLIM = (-1.6, 11.8)
YLIM = (-1.3, 7.2)
HEAD_X = (XLIM[0] + XLIM[1]) / 2            # 상단 수식 중심(그래픽 중심)


def header(ax):
    ax.text(HEAD_X, 6.5, r"$y_0 = x_0^2 + x_1 \qquad y_1 = 3x_0x_1$",
            ha="center", fontsize=21, color=INK, fontweight="bold")
    ax.text(HEAD_X, 5.75, r"at $x = (2,\ 1)$", ha="center", fontsize=16,
            color=MUTED)


def setup(f, ax):
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)


def nodes(ax, faint=False):
    a = 0.35 if faint else 1.0
    ec_in = FAINT if faint else INK
    for lab, yb in ((r"$x_0$", Y_TOP), (r"$x_1$", Y_BOT)):
        sq(ax, IN_X, yb, None, s=S, edge=ec_in, lw=2.4)
        ax.text(IN_X + S / 2, yb + S / 2, lab, ha="center", va="center",
                fontsize=24, color=ec_in, fontweight="bold", zorder=3)
    for lab, yb, col in ((r"$y_0$", Y_TOP, PRIMARY), (r"$y_1$", Y_BOT, ORANGE)):
        ec = FAINT if faint else col
        sq(ax, OUT_X, yb, None, s=S, edge=ec, lw=2.8)
        ax.text(OUT_X + S / 2, yb + S / 2, lab, ha="center", va="center",
                fontsize=24, color=ec, fontweight="bold", zorder=3)


def link(ax, y_from, y_to, col, val_label, t, dy):
    """입력(y_from 레인) → 출력(y_to 레인) 연결선 + 민감도 라벨(위치 t, 오프셋 dy)."""
    x0, x1 = IN_X + S + 0.12, OUT_X - 0.12
    ya, yb = y_from + S / 2, y_to + S / 2
    ax.annotate("", xy=(x1, yb), xytext=(x0, ya),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=3.0,
                                mutation_scale=22), zorder=2)
    lx = x0 + (x1 - x0) * t
    ly = ya + (yb - ya) * t + dy
    ax.text(lx, ly, val_label, ha="center", va="center", fontsize=17,
            color=col, fontweight="bold", zorder=5,
            bbox=dict(facecolor=CANVAS, edgecolor="none", pad=1.5))


def render_links():
    f, ax = fig()
    header(ax)
    nodes(ax)
    # y0 행(PRIMARY): dy0/dx0 = 4, dy0/dx1 = 1
    link(ax, Y_TOP, Y_TOP, PRIMARY, r"$\partial y_0/\partial x_0 = 4$", 0.30, 0.42)
    link(ax, Y_BOT, Y_TOP, PRIMARY, r"$\partial y_0/\partial x_1 = 1$", 0.16, 0.52)
    # y1 행(ORANGE): dy1/dx0 = 3, dy1/dx1 = 6
    link(ax, Y_TOP, Y_BOT, ORANGE, r"$\partial y_1/\partial x_0 = 3$", 0.16, -0.52)
    link(ax, Y_BOT, Y_BOT, ORANGE, r"$\partial y_1/\partial x_1 = 6$", 0.30, -0.42)
    setup(f, ax)
    save(f, str(OUT / "links.webp"))


def render_matrix():
    f, ax = fig()
    header(ax)
    nodes(ax, faint=True)

    # 2×2 격자 — 행 = 출력(y0=PRIMARY, y1=ORANGE), 열 = 입력(x0, x1)
    C = 1.7                                  # 셀 크기
    gx = HEAD_X - C                          # 격자 좌측(그래픽 중심 정렬)
    gy = 1.15
    for i, (col, face) in enumerate(((PRIMARY, PRIMARY_FILL),
                                     (ORANGE, ORANGE_FILL))):
        for j in range(2):
            sq(ax, gx + j * C, gy + (1 - i) * C, f"{J[i, j]:.0f}", s=C,
               face=face, edge=col, tcol=INK, lw=2.8, fs=30)
    # 열 라벨(입력) 위 · 행 라벨(출력) 왼쪽
    for j, lab in enumerate((r"$x_0$", r"$x_1$")):
        ax.text(gx + j * C + C / 2, gy + 2 * C + 0.4, lab, ha="center",
                fontsize=20, color=MUTED, fontweight="bold")
    for i, (lab, col) in enumerate(((r"$y_0$", PRIMARY), (r"$y_1$", ORANGE))):
        ax.text(gx - 0.55, gy + (1 - i) * C + C / 2, lab, ha="center",
                va="center", fontsize=20, color=col, fontweight="bold")
    ax.text(gx - 1.55, gy + C, r"$J\ =$", ha="center", va="center",
            fontsize=26, color=INK, fontweight="bold")
    ax.text(HEAD_X, gy - 0.75, r"$J_{ij} = \partial y_i/\partial x_j$",
            ha="center", fontsize=17, color=MUTED)
    setup(f, ax)
    save(f, str(OUT / "matrix.webp"))


if __name__ == "__main__":
    render_links()
    render_matrix()
