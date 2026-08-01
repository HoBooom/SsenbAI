#!/usr/bin/env python3
"""matmul-structure-frames — 행렬곱의 구조 3상태 프레임 렌더 (content-schema §6.1).

상태: one-cell(칸 하나 = 행·열 내적) / one-row(행 하나 = 행 × 전체 B) / full(전체 C).
A=[[1,2],[3,4]], B=[[5,6],[7,8]], C=AB=[[19,22],[43,50]] 실제 값으로 그린다(가짜 데이터 아님).

레이아웃: A(왼쪽 아래) · B(오른쪽 위) · C(오른쪽 아래). A의 행 ↔ C의 행 정렬(같은 y),
B의 열 ↔ C의 열 정렬(같은 x). 안내 띠가 교차해 "한 행 × 한 열 → C 한 칸"을 보인다.
디자인: math-track §4.2 / tools/viz/DESIGN.md 신 스펙 — 각진(miter)·고대비 굵은 테두리·
PRIMARY_FILL 채움·볼드. 행 강조 = 파랑(PRIMARY), 열 강조 = 주황(ORANGE), 결과 = 파랑.
프레임 안 한글 없음(숫자·기호·영문만). 콘텐츠는 프레임 가운데 정렬(xlim 대칭).
실행: python3 matmul-structure-frames.py  → ../frames/matmul-structure-frames/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"       # 볼드 지원 · 프레임 내 한글 미사용
plt.rcParams["axes.unicode_minus"] = False

# SsenbAI math viz 팔레트 (tools/viz/vizstyle.py 정합 — DESIGN.md 신 스펙)
CANVAS = "#ffffff"
INK = "#1a1a1a"
PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"
MUTED = "#6b7280"; FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "matmul-structure-frames"

A = np.array([[1, 2], [3, 4]])
B = np.array([[5, 6], [7, 8]])
C = A @ B  # [[19, 22], [43, 50]]

# 각 행렬의 좌하단 원점 (x, y). 셀 1×1. A의 행 ↔ C의 행(같은 y), B의 열 ↔ C의 열(같은 x).
POS = {"A": (0.5, 0.5), "B": (3.6, 3.6), "C": (3.6, 0.5)}


def cell_center(origin, i, j):
    ox, oy = origin
    return ox + j + 0.5, oy + (1 - i) + 0.5   # i: 행(0=위), j: 열(0=왼쪽)


def cell(ax, cx, cy, val, face=CANVAS, edge=INK, tcol=INK, lw=2.4):
    """각진(miter) 셀 + 볼드 값. 신 디자인 스펙."""
    ax.add_patch(Rectangle((cx - 0.5, cy - 0.5), 1, 1, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    if val is not None and val != "":
        ax.text(cx, cy, str(val), ha="center", va="center", fontsize=23,
                color=tcol, fontweight="bold", zorder=3)


def draw_matrix(ax, name, mat, row_hi=frozenset(), col_hi=frozenset(),
                filled=None, result=frozenset()):
    """행렬을 셀 격자로 그린다.
    row_hi=강조 행 인덱스(파랑, A용) · col_hi=강조 열 인덱스(주황, B용) ·
    filled=값 표시 셀(C용, 없으면 '?') · result=결과 강조 셀(C용, 파랑)."""
    filled = filled if filled is not None else {(i, j) for i in range(2) for j in range(2)}
    for i in range(2):
        for j in range(2):
            cx, cy = cell_center(POS[name], i, j)
            face, edge, tcol, lw = CANVAS, INK, INK, 2.4
            if i in row_hi:                       # A의 강조 행 = 파랑
                face, edge, tcol, lw = PRIMARY_FILL, PRIMARY, PRIMARY, 2.9
            if j in col_hi:                       # B의 강조 열 = 주황
                face, edge, tcol, lw = ORANGE_FILL, ORANGE, ORANGE, 2.9
            if name == "C":
                if (i, j) in result:              # 결과 강조 = 파랑
                    face, edge, tcol, lw = PRIMARY_FILL, PRIMARY, PRIMARY, 2.9
                elif (i, j) not in filled:
                    cell(ax, cx, cy, "?", CANVAS, FAINT, MUTED, 2.0)
                    continue
            cell(ax, cx, cy, mat[i, j], face, edge, tcol, lw)


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    a_row, b_col, c_filled, c_res = frozenset(), frozenset(), None, frozenset()

    if state == "one-cell":
        a_row = {0}; b_col = {0}
        c_filled = {(0, 0)}; c_res = {(0, 0)}
        note = r"$C_{11} = 1{\times}5 + 2{\times}7 = 19$"
        # 안내 띠: A 1행 → C 1행(가로, 파랑) · B 1열 → C 1열(세로, 주황), 교차점 = C[1,1]
        ax.add_patch(Rectangle((0.5, POS["A"][1] + 1), 5.1, 1, facecolor=PRIMARY,
                               alpha=0.08, edgecolor="none", zorder=0))
        ax.add_patch(Rectangle((3.6, 0.5), 1, 5.1, facecolor=ORANGE,
                               alpha=0.08, edgecolor="none", zorder=0))
    elif state == "one-row":
        a_row = {0}; b_col = {0, 1}
        c_filled = {(0, 0), (0, 1)}; c_res = {(0, 0), (0, 1)}
        note = r"row 1 of $A$   $\times$   $B$   $\rightarrow$   row 1 of $C$"
        ax.add_patch(Rectangle((0.5, POS["A"][1] + 1), 5.1, 1, facecolor=PRIMARY,
                               alpha=0.08, edgecolor="none", zorder=0))
    else:  # full
        c_filled = {(i, j) for i in range(2) for j in range(2)}
        note = r"$C = A\,B$   (all cells)"     # 짧게 — xlim 폭 내(상태 간 크기 고정)

    draw_matrix(ax, "A", A, row_hi=a_row)
    draw_matrix(ax, "B", B, col_hi=b_col)
    draw_matrix(ax, "C", C, filled=c_filled, result=c_res)

    # 행렬 이름 라벨
    ax.text(POS["A"][0] + 1, POS["A"][1] - 0.5, r"$A$  (2$\times$2)",
            ha="center", va="top", fontsize=17, color=MUTED, fontweight="bold")
    ax.text(POS["B"][0] + 1, POS["B"][1] + 2.35, r"$B$  (2$\times$2)",
            ha="center", va="bottom", fontsize=17, color=MUTED, fontweight="bold")
    ax.text(POS["C"][0] + 1, POS["C"][1] - 0.5, r"$C = A\,B$  (2$\times$2)",
            ha="center", va="top", fontsize=17, color=PRIMARY, fontweight="bold")

    # 곱 기호 (A 와 C 사이)
    ax.text(3.15, POS["C"][1] + 1, r"$\times$", ha="center", va="center",
            fontsize=24, color=MUTED, fontweight="bold")

    # 상태 설명(파란 볼드) — 상단, 행렬 블록 중심(3.05)에 중앙 정렬
    ax.text(3.05, 6.7, note, ha="center", va="center", fontsize=18,
            color=PRIMARY, fontweight="bold")

    # 행렬 블록(A·B·C, x 0.5~5.6 → 중심 3.05) 대칭 xlim — 세 상태 공통 고정 (가운데 정렬)
    ax.set_xlim(-0.1, 6.2)
    ax.set_ylim(-0.35, 7.0)
    ax.set_aspect("equal")
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=110)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["one-cell", "one-row", "full"]:
        render(s)
