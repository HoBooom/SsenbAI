#!/usr/bin/env python3
"""function-machine — 함수 = 입력→규칙→출력 기계, 1상태 프레임 (content-schema §6.1).

본문 3.1 "함수 — 넣으면 규칙대로 나오는 기계" 직관화: 입력 숫자가 규칙 상자
f(x) = 2x + 1 을 지나 출력이 되는 데이터 흐름. 예시 2줄은 실측(numpy 검증):
  3 -> 2*3+1 = 7,  5 -> 2*5+1 = 11.
프레임 안 한글 없음(ASCII·수식만). 렌더: matplotlib(vizstyle) — 계산 구조 다이어그램.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/function-machine.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, fig,
                      recenter, save, sq)

OUT = Path(__file__).resolve().parent.parent / "frames" / "function-machine"
OUT.mkdir(parents=True, exist_ok=True)


def f_rule(x):
    return 2 * x + 1


INPUTS = np.array([3, 5])
OUTPUTS = f_rule(INPUTS)          # [7, 11] — 실측
assert list(OUTPUTS) == [7, 11]

S = 1.3                            # 입출력 정사각 셀 크기
LANE_Y = [2.6, 0.2]                # 위 레인(3→7)·아래 레인(5→11)의 셀 하단 y
BOX = (3.6, -0.5, 4.0, 5.1)        # 규칙 상자 (x, y, w, h)
OUT_X = 9.4


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.6):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                mutation_scale=24), zorder=4)


def render():
    f, ax = fig()
    bx, by, bw, bh = BOX

    # 규칙 상자 — 함수 본체
    ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=3.2, zorder=2,
                           joinstyle="miter"))
    ax.text(bx + bw / 2, by + bh / 2, r"$f(x) = 2x + 1$", ha="center",
            va="center", fontsize=26, color=INK, fontweight="bold", zorder=3)

    for x_in, y_out, lane in zip(INPUTS, OUTPUTS, LANE_Y):
        cy = lane + S / 2
        # 입력 셀(잉크) → 상자 → 출력 셀(블루 강조)
        sq(ax, 0.0, lane, x_in, s=S, fs=28)
        sq(ax, OUT_X, lane, y_out, s=S, face=PRIMARY_FILL, edge=PRIMARY,
           tcol=PRIMARY, lw=2.8, fs=28)
        arrow(ax, S + 0.15, cy, bx - 0.15, cy)
        arrow(ax, bx + bw + 0.15, cy, OUT_X - 0.15, cy, color=PRIMARY, lw=3.0)

    # 구획 라벨 (영문)
    top = by + bh + 0.55
    ax.text(S / 2, top, "input", ha="center", fontsize=17, color=MUTED)
    ax.text(bx + bw / 2, top, "rule", ha="center", fontsize=17, color=MUTED)
    ax.text(OUT_X + S / 2, top, "output", ha="center", fontsize=17, color=MUTED)

    recenter(f, ax)
    save(f, str(OUT / "machine.webp"))


if __name__ == "__main__":
    render()
