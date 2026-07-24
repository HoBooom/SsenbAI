#!/usr/bin/env python3
"""jacobian-fill-states — 2x2 Jacobian 표가 행(출력) 단위로 채워지는 과정 3상태.

본문 3.5 "Gradient에서 Jacobian으로": J_ij = ∂y_i/∂x_j에서 행=출력, 열=입력이라는
역할을 뒤바꾸는 혼동을 해소 — 출력 하나를 고정하고 입력들을 훑으면 한 행이 된다.
상태:
  fill-y0  : y0 행 채우기 — 출력 y0 고정, 입력 x0·x1을 훑어 첫 행 완성 (PRIMARY)
  fill-y1  : y1 행 채우기 — 출력 y1 고정, 두 번째 행 완성 (ORANGE)
  complete : 완성된 J — 행=출력 i·열=입력 j 규칙과 J ∈ R^(2x2) 표기
3상태 공통 캔버스(동일 xlim/ylim, bbox 크롭 동일). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/jacobian-fill-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, sq)


def save(f, path):
    """고정 캔버스 저장(1280x720) — 상태 간 크기 흔들림 방지(bbox tight 미사용)."""
    f.savefig(path, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", path.split("/")[-1])

OUT = Path(__file__).resolve().parent.parent / "frames" / "jacobian-fill-states"
OUT.mkdir(parents=True, exist_ok=True)

S = 2.4          # 셀 한 변
GAP = 0.18
X0 = 0.0         # 격자 왼쪽 아래 기준
Y0 = 0.0
COLX = [X0, X0 + S + GAP]              # 열 x 좌표
ROWY = [Y0 + S + GAP, Y0]              # 행 y 좌표(위=row0)
CELL = [
    [r"$\frac{\partial y_0}{\partial x_0}$", r"$\frac{\partial y_0}{\partial x_1}$"],
    [r"$\frac{\partial y_1}{\partial x_0}$", r"$\frac{\partial y_1}{\partial x_1}$"],
]
# 공통 캔버스(3상태 동일)
XLIM = (-3.4, 10.3)
YLIM = (-1.2, 8.2)


def canvas():
    f, ax = fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    # 열 라벨(입력) — 격자 위
    ax.text((COLX[0] + COLX[1] + S) / 2, ROWY[0] + S + 1.15, "input (column $j$)",
            ha="center", va="center", fontsize=15, color=MUTED)
    for j, cx in enumerate(COLX):
        ax.text(cx + S / 2, ROWY[0] + S + 0.55, rf"$x_{j}$", ha="center",
                va="center", fontsize=24, color=INK, fontweight="bold")
    # 행 라벨(출력) — 격자 왼쪽
    ax.text(X0 - 2.45, Y0 + S + GAP / 2 + S / 2 + 0.0, "output\n(row $i$)",
            ha="center", va="center", fontsize=15, color=MUTED)
    for i, ry in enumerate(ROWY):
        ax.text(X0 - 0.85, ry + S / 2, rf"$y_{i}$", ha="center", va="center",
                fontsize=24, color=INK, fontweight="bold")
    return f, ax


def grid(ax, fills):
    """fills[i][j] = (face, edge, tcol, lw, 텍스트표시여부)"""
    for i in range(2):
        for j in range(2):
            face, edge, tcol, lw, show = fills[i][j]
            sq(ax, COLX[j], ROWY[i], CELL[i][j] if show else "", s=S,
               face=face, edge=edge, tcol=tcol, lw=lw, fs=30)


def title(f, ax, txt, color=INK):
    ax.text((XLIM[0] + XLIM[1]) / 2, YLIM[1] - 0.65, txt, ha="center",
            va="center", fontsize=19, color=color, fontweight="bold")


ON_P = (PRIMARY_FILL, PRIMARY, PRIMARY, 2.8, True)
ON_O = (ORANGE_FILL, ORANGE, ORANGE, 2.8, True)
DONE = ("#ffffff", INK, INK, 2.4, True)
OFF = ("#ffffff", FAINT, FAINT, 1.6, False)


def state_fill_y0():
    f, ax = canvas()
    grid(ax, [[ON_P, ON_P], [OFF, OFF]])
    title(f, ax, r"fix output $y_0$  $\rightarrow$  sweep inputs $x_0,\ x_1$",
          PRIMARY)
    ax.annotate("", xy=(COLX[1] + S + 0.55, ROWY[0] + 0.34),
                xytext=(COLX[0] - 0.35, ROWY[0] + 0.34),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.6,
                                shrinkA=0, shrinkB=0))
    ax.text(COLX[1] + S + 0.85, ROWY[0] + S / 2,
            r"row $0$ = gradient of $y_0$", ha="left", va="center",
            fontsize=16, color=PRIMARY)
    save(f, str(OUT / "fill-y0.webp"))


def state_fill_y1():
    f, ax = canvas()
    grid(ax, [[DONE, DONE], [ON_O, ON_O]])
    title(f, ax, r"fix output $y_1$  $\rightarrow$  sweep inputs $x_0,\ x_1$",
          ORANGE)
    ax.annotate("", xy=(COLX[1] + S + 0.55, ROWY[1] + 0.34),
                xytext=(COLX[0] - 0.35, ROWY[1] + 0.34),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.6,
                                shrinkA=0, shrinkB=0))
    ax.text(COLX[1] + S + 0.85, ROWY[1] + S / 2,
            r"row $1$ = gradient of $y_1$", ha="left", va="center",
            fontsize=16, color=ORANGE)
    save(f, str(OUT / "fill-y1.webp"))


def state_complete():
    f, ax = canvas()
    grid(ax, [[(PRIMARY_FILL, INK, INK, 2.4, True),
               (PRIMARY_FILL, INK, INK, 2.4, True)],
              [(ORANGE_FILL, INK, INK, 2.4, True),
               (ORANGE_FILL, INK, INK, 2.4, True)]])
    title(f, ax, r"$J_{ij} = \partial y_i / \partial x_j$ :  row = output $i$,  col = input $j$")
    ax.text(COLX[1] + S + 0.85, (ROWY[0] + ROWY[1] + S) / 2 + 0.55,
            r"$J \in \mathbb{R}^{m \times n}$", ha="left", va="center",
            fontsize=22, color=INK, fontweight="bold")
    ax.text(COLX[1] + S + 0.85, (ROWY[0] + ROWY[1] + S) / 2 - 0.55,
            r"here $m = 2$ outputs, $n = 2$ inputs", ha="left", va="center",
            fontsize=15, color=MUTED)
    save(f, str(OUT / "complete.webp"))


if __name__ == "__main__":
    state_fill_y0()
    state_fill_y1()
    state_complete()
