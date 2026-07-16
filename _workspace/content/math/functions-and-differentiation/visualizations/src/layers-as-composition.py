#!/usr/bin/env python3
"""layers-as-composition — 신경망 3층 스택 ↔ y=f(g(h(x))) 합성 표기 1:1 대응, 1상태.

본문 3.2 "AI에서는 층이 곧 합성함수" 난점: 데이터 흐름은 왼→오(x→h→g→f)인데
수식 표기는 안→밖(f( g( h(x) )))이라 순서가 뒤집힌다. 층 상자와 수식 글자를
점선으로 이으면 선이 교차한다 — 그 교차가 이 그림의 학습 포인트.
층별 색: h=INK(1층) · g=ORANGE(2층) · f=PRIMARY(3층). 프레임 안 한글 없음.
렌더: matplotlib(vizstyle). 실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/layers-as-composition.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "layers-as-composition"
OUT.mkdir(parents=True, exist_ok=True)

BW, BH = 1.9, 1.5                 # 층 상자 크기
TOP_Y = 3.4                       # 층 스택 상자 하단 y
LAYERS = [                        # (상자 중심 x, 라벨, 색, 채움, 층 번호)
    (3.1, r"$h$", INK, "#ffffff", "layer 1"),
    (6.1, r"$g$", ORANGE, ORANGE_FILL, "layer 2"),
    (9.1, r"$f$", PRIMARY, PRIMARY_FILL, "layer 3"),
]
# 수식 y = f( g( h( x ) ) ) — 글자별 위치·색 (안쪽부터 계산됨을 색으로 대응)
FORMULA_Y = 0.0
PIECES = [
    (3.35, r"$y\ =$", INK),
    (4.55, r"$f($", PRIMARY),
    (5.55, r"$g($", ORANGE),
    (6.55, r"$h($", INK),
    (7.35, r"$x$", MUTED),
    (8.25, r"$)))$", INK),
]


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.6):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                mutation_scale=24), zorder=4)


def render():
    f, ax = fig()
    cy = TOP_Y + BH / 2

    # 입력 x · 출력 y 노드(텍스트)
    ax.text(0.9, cy, r"$x$", ha="center", va="center", fontsize=30, color=MUTED,
            fontweight="bold")
    ax.text(11.3, cy, r"$y$", ha="center", va="center", fontsize=30, color=INK,
            fontweight="bold")

    # 층 상자 + 상자 사이 화살표
    for cx, lab, edge, face, tag in LAYERS:
        ax.add_patch(Rectangle((cx - BW / 2, TOP_Y), BW, BH, facecolor=face,
                               edgecolor=edge, linewidth=3.0, zorder=2,
                               joinstyle="miter"))
        ax.text(cx, cy, lab, ha="center", va="center", fontsize=30, color=edge,
                fontweight="bold", zorder=3)
        ax.text(cx, TOP_Y + BH + 0.35, tag, ha="center", fontsize=14,
                color=MUTED)
    arrow(ax, 1.25, cy, LAYERS[0][0] - BW / 2 - 0.12, cy)
    arrow(ax, LAYERS[0][0] + BW / 2 + 0.12, cy, LAYERS[1][0] - BW / 2 - 0.12, cy)
    arrow(ax, LAYERS[1][0] + BW / 2 + 0.12, cy, LAYERS[2][0] - BW / 2 - 0.12, cy)
    arrow(ax, LAYERS[2][0] + BW / 2 + 0.12, cy, 10.9, cy)

    # 수식 글자
    for px, txt, col in PIECES:
        ax.text(px, FORMULA_Y, txt, ha="center", va="center", fontsize=32,
                color=col, fontweight="bold", zorder=3)

    # 층 상자 ↔ 수식 글자 점선 연결(교차가 포인트)
    links = [  # (상자 idx, 수식 piece idx)
        (0, 3),   # h(1층) -> 괄호 가장 안쪽
        (1, 2),   # g(2층) -> 중간
        (2, 1),   # f(3층) -> 가장 바깥
    ]
    for bi, pi in links:
        bx = LAYERS[bi][0]
        col = LAYERS[bi][2]
        px = PIECES[pi][0]
        ax.plot([bx, px], [TOP_Y - 0.15, FORMULA_Y + 0.5], color=col, lw=1.8,
                ls="--", alpha=0.85, zorder=1)

    recenter(f, ax)
    save(f, str(OUT / "composition.webp"))


if __name__ == "__main__":
    render()
