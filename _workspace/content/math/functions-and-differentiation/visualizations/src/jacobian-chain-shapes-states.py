#!/usr/bin/env python3
"""jacobian-chain-shapes-states — 합성함수 Jacobian 행렬곱의 shape 맞물림 3상태.

본문 3.5 "합성함수에서 Jacobian 행렬곱이 나오는 이유": x(n) -> z(p) -> y(m) 변화 흐름
아래에 J_g(p x n), J_f(m x p), J_f J_g(m x n)를 격자로 배치하고, 행렬곱에서 안쪽 차원
p가 맞물려 사라지는 과정을 순서대로 강조 — 곱 순서·shape을 암기가 아닌 변화 흐름으로.
구체 차원: n=4, p=3, m=2 (셋이 전부 달라 shape이 눈으로 구분됨).
상태:
  step-g   : x -> z 구간 — dz = J_g dx, J_g는 p x n = 3 x 4 (PRIMARY)
  step-f   : z -> y 구간 — dy = J_f dz, J_f는 m x p = 2 x 3 (PRIMARY)
  combined : 두 표를 이어 붙이면 (m x p)(p x n) = m x n — 안쪽 p가 맞물림 (ORANGE)
3상태 공통 캔버스(동일 xlim/ylim). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/jacobian-chain-shapes-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, save, sq)

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "jacobian-chain-shapes-states")
OUT.mkdir(parents=True, exist_ok=True)

N, P, M = 4, 3, 2          # 입력 n, 중간 p, 출력 m
C = 0.62                   # 행렬 셀 한 변

# ---- 위쪽 체인: x -> z -> y ----
BW, BH = 1.7, 1.1
BY = 4.2
BX = {"x": 0.0, "z": 4.3, "y": 8.6}

# ---- 아래쪽 행렬: J_f(2x3) · J_g(3x4) = J(2x4) ----
MY = 1.3                   # 행렬 세로 중심
GX_F = 0.4                 # J_f 왼쪽
GX_G = GX_F + P * C + 1.75 # J_g 왼쪽 ("·" 간격)
GX_R = GX_G + N * C + 1.35 # 결과 왼쪽 ("=" 간격)

XLIM = (-1.2, 11.6)
YLIM = (-1.6, 6.7)


def chain_box(ax, key, label, sub, face="#ffffff", edge=INK, lw=2.4):
    x = BX[key]
    ax.add_patch(Rectangle((x, BY), BW, BH, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + BW / 2, BY + BH / 2, label, ha="center", va="center",
            fontsize=22, color=INK, fontweight="bold", zorder=3)
    ax.text(x + BW / 2, BY - 0.42, sub, ha="center", va="center", fontsize=14,
            color=MUTED, zorder=3)


def chain_arrow(ax, a, b, label, color=INK, lw=2.4):
    x0 = BX[a] + BW
    x1 = BX[b]
    ax.annotate("", xy=(x1 - 0.06, BY + BH / 2), xytext=(x0 + 0.06, BY + BH / 2),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, BY + BH / 2 + 0.45, label, ha="center", va="center",
            fontsize=17, color=color, fontweight="bold")


def matrix(ax, x_left, rows, cols, edge, lw, face="#ffffff",
           inner_rows=False, inner_cols=False):
    """행렬 격자. inner_rows/cols=True면 안쪽 차원(행 전체/열 전체)을 ORANGE로."""
    top = MY + rows * C / 2
    for i in range(rows):
        for j in range(cols):
            e, w, fc = edge, lw, face
            if inner_cols and True:  # 열 방향이 안쪽 차원(J_f의 p열)
                pass
            ax.add_patch(Rectangle((x_left + j * C, top - (i + 1) * C), C, C,
                                   facecolor=fc, edgecolor=e, linewidth=w,
                                   zorder=2, joinstyle="miter"))
    return top


def brace(ax, x0, x1, y, label, color):
    """가로 강조 브래킷(안쪽 차원 표시)."""
    ax.plot([x0, x0, x1, x1], [y - 0.10, y, y, y - 0.10], color=color, lw=2.8,
            zorder=4)
    ax.text((x0 + x1) / 2, y + 0.34, label, ha="center", va="center",
            fontsize=15, color=color, fontweight="bold", zorder=4)


def base(focus):
    """focus: 'g' | 'f' | 'both'"""
    f, ax = fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    # 체인
    on_g = focus in ("g", "both")
    on_f = focus in ("f", "both")
    chain_box(ax, "x", r"$x$", r"$n = 4$")
    chain_box(ax, "z", r"$z$", r"$p = 3$",
              face=PRIMARY_FILL if focus == "g" else "#ffffff")
    chain_box(ax, "y", r"$y$", r"$m = 2$",
              face=PRIMARY_FILL if focus == "f" else "#ffffff")
    chain_arrow(ax, "x", "z", r"$g$", color=PRIMARY if on_g else FAINT,
                lw=3.0 if on_g else 2.0)
    chain_arrow(ax, "z", "y", r"$f$", color=PRIMARY if on_f else FAINT,
                lw=3.0 if on_f else 2.0)
    # 행렬 3개(항상 같은 자리 — 포커스만 변경)
    ef, lf = (PRIMARY, 2.6) if on_f else (FAINT, 1.5)
    eg, lg = (PRIMARY, 2.6) if on_g else (FAINT, 1.5)
    matrix(ax, GX_F, M, P, ef, lf)
    matrix(ax, GX_G, P, N, eg, lg)
    ax.text(GX_F + P * C + 0.55, MY, r"$\cdot$", ha="center", va="center", fontsize=30,
            color=INK if focus == "both" else FAINT, fontweight="bold")
    er, lr = (INK, 2.4) if focus == "both" else (FAINT, 1.2)
    matrix(ax, GX_R, M, N, er, lr,
           face=ORANGE_FILL if focus == "both" else "#ffffff")
    ax.text(GX_R - 0.72, MY, r"$=$", ha="center", va="center", fontsize=26,
            color=INK if focus == "both" else FAINT, fontweight="bold")
    # 행렬 라벨
    cf = PRIMARY if on_f else MUTED
    cg = PRIMARY if on_g else MUTED
    cr = INK if focus == "both" else MUTED
    ax.text(GX_F + P * C / 2, MY - M * C / 2 - 0.52,
            r"$J_f : m \times p = 2 \times 3$", ha="center", va="center",
            fontsize=15, color=cf, fontweight="bold")
    ax.text(GX_G + N * C / 2, MY - P * C / 2 - 0.52,
            r"$J_g : p \times n = 3 \times 4$", ha="center", va="center",
            fontsize=15, color=cg, fontweight="bold")
    ax.text(GX_R + N * C / 2, MY - M * C / 2 - 0.52,
            r"$J_f\, J_g : m \times n = 2 \times 4$", ha="center", va="center",
            fontsize=15, color=cr, fontweight="bold")
    return f, ax


def title(ax, txt, color=INK):
    ax.text((XLIM[0] + XLIM[1]) / 2, YLIM[1] - 0.60, txt, ha="center",
            va="center", fontsize=19, color=color, fontweight="bold")


def state_step_g():
    f, ax = base("g")
    title(ax, r"$dz = J_g\, dx$ :  $n$ inputs move  $\rightarrow$  $p$ middles move",
          PRIMARY)
    save(f, str(OUT / "step-g.webp"))


def state_step_f():
    f, ax = base("f")
    title(ax, r"$dy = J_f\, dz$ :  $p$ middles move  $\rightarrow$  $m$ outputs move",
          PRIMARY)
    save(f, str(OUT / "step-f.webp"))


def state_combined():
    f, ax = base("both")
    title(ax, r"$dy = J_f (J_g\, dx) = (J_f\, J_g)\, dx$ :  inner $p$ matches and sums out")
    # 안쪽 차원 p 강조: J_f의 열 수(3)와 J_g의 행 수(3)
    top_f = MY + M * C / 2
    brace(ax, GX_F, GX_F + P * C, top_f + 0.22, r"$p = 3$ cols", ORANGE)
    left_g = GX_G
    top_g = MY + P * C / 2
    ax.plot([left_g - 0.12, left_g - 0.22, left_g - 0.22, left_g - 0.12],
            [top_g, top_g, top_g - P * C, top_g - P * C], color=ORANGE, lw=2.8,
            zorder=4)
    ax.text(left_g - 0.50, top_g - P * C / 2, r"$p = 3$ rows", ha="center",
            va="center", fontsize=14, color=ORANGE, fontweight="bold",
            rotation=90)
    save(f, str(OUT / "combined.webp"))


if __name__ == "__main__":
    state_step_g()
    state_step_f()
    state_combined()
