#!/usr/bin/env python3
"""softmax-stability-states — 큰 로짓의 overflow와 최댓값 빼기 안정화 3상태 프레임 (content-schema §6.1).

상태: overflow(z=[1000,999,998]을 그대로 exp → inf) /
      shifted(z - max = [0,-1,-2] → 안전한 exp) /
      same-result(두 경로의 softmax가 동일 [0.665, 0.245, 0.090]).
"수학적으로 같은데 왜 코드는 다르게 쓰나요?" 혼동 해소 — 등식은 같고 계산 순서만 안전해짐.
값은 전부 실제 계산값: e^0=1.000, e^-1=0.368, e^-2=0.135, 합 1.503,
softmax = [0.6652, 0.2447, 0.0900]. float64 최대 ~1.8e308 < e^1000 → inf.

렌더 도구: matplotlib + vizstyle(정사각 격자 sq). 다중 상태 → bbox_inches 미사용,
고정 캔버스 1280x720 (스펙 §6.1) — 모든 상태 동일 limits.
실행: tools/viz/.venv/bin/python softmax-stability-states.py
  → ../frames/softmax-stability-states/{state}.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지). 경고 강조는 DESIGN.md 보조 accent(ORANGE)만 사용.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

_HERE = Path(__file__).resolve()
sys.path.insert(0, str(_HERE.parents[6] / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F401,F403

OUT = _HERE.parent.parent / "frames" / "softmax-stability-states"

S = 1.6      # 셀 한 변
GAP = 0.3    # 셀 간격
X0 = 0.0     # 격자 좌측 기준
# 고정 박스(모든 상태 동일) — 3셀 격자 + 좌측 라벨 + 상단 제목 여백
BOX = (-5.2, -1.3, 8.6, 7.6)


def col_x(j: int) -> float:
    return X0 + j * (S + GAP)


def base(title: str, title_color: str):
    f, ax = fig(12.8, 7.2)
    grid_cx = (col_x(2) + S) / 2
    ax.text(grid_cx, 7.0, title, ha="center", va="top",
            fontsize=24, color=title_color, fontweight="bold")
    return f, ax, grid_cx


def row(ax, y: float, label: str, vals, face="#ffffff", edge=INK, tcol=INK, lw=2.4, fs=20):
    ax.text(col_x(0) - 0.5, y + S / 2, label, ha="right", va="center",
            fontsize=18, color=INK, fontweight="bold")
    for j, v in enumerate(vals):
        sq(ax, col_x(j), y, v, s=S, face=face, edge=edge, tcol=tcol, lw=lw, fs=fs)


def arrow_down(ax, x: float, y0: float, y1: float, label: str, color=INK):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.6, mutation_scale=24))
    ax.text(x + 0.35, (y0 + y1) / 2, label, ha="left", va="center",
            fontsize=16, color=color, fontweight="bold")


def finish(f, ax, state: str):
    recenter(f, ax, box=BOX, pad=0.06)
    OUT.mkdir(parents=True, exist_ok=True)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    import matplotlib.pyplot as plt
    plt.close(f)
    print(f"rendered {state}.webp")


def render_overflow():
    f, ax, cx = base("naive:  np.exp(z)  explodes", ORANGE)
    row(ax, 4.6, r"$z$", ["1000", "999", "998"], fs=19)
    arrow_down(ax, cx, 4.3, 3.1, r"np.exp(z)", color=ORANGE)
    row(ax, 1.3, r"$e^{z}$", ["inf", "inf", "inf"],
        face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, lw=2.8, fs=21)
    ax.text(cx, 0.5, r"float64 max $\approx 1.8\times10^{308}$  <  $e^{1000}$",
            ha="center", va="top", fontsize=15, color=MUTED)
    ax.text(cx, -0.15, "inf / inf  ->  nan  (broken)", ha="center", va="top",
            fontsize=16, color=ORANGE, fontweight="bold")
    finish(f, ax, "overflow")


def render_shifted():
    f, ax, cx = base("stable:  subtract  m = max(z)  first", PRIMARY)
    row(ax, 4.6, r"$z - m$", ["0", "-1", "-2"], fs=19)
    arrow_down(ax, cx, 4.3, 3.1, r"np.exp(z - m)", color=PRIMARY)
    row(ax, 1.3, r"$e^{z-m}$", ["1.000", "0.368", "0.135"],
        face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, lw=2.8, fs=19)
    ax.text(cx, 0.5, "all exponents <= 0  ->  every value in (0, 1]",
            ha="center", va="top", fontsize=15, color=MUTED)
    ax.text(cx, -0.15, "sum = 1.503   (finite, safe)", ha="center", va="top",
            fontsize=16, color=PRIMARY, fontweight="bold")
    finish(f, ax, "shifted")


def render_same_result():
    f, ax, cx = base("same softmax either way", INK)
    ax.text(cx, 6.1,
            r"$\dfrac{e^{z_i}}{\sum_j e^{z_j}} \;=\; \dfrac{e^{z_i-m}}{\sum_j e^{z_j-m}}$",
            ha="center", va="top", fontsize=21, color=INK)
    row(ax, 2.6, "softmax", ["0.665", "0.245", "0.090"],
        face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, lw=2.8, fs=19)
    ax.text(cx, 1.9, r"numerator and denominator share  $e^{-m}$  ->  it cancels",
            ha="center", va="top", fontsize=15, color=MUTED)
    ax.text(cx, 1.2, "identical result -> only the safe path survives on a computer",
            ha="center", va="top", fontsize=15, color=PRIMARY, fontweight="bold")
    finish(f, ax, "same-result")


if __name__ == "__main__":
    render_overflow()
    render_shifted()
    render_same_result()
