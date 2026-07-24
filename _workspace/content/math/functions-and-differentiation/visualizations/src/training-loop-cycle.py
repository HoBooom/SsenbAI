#!/usr/bin/env python3
"""training-loop-cycle — predict -> loss -> backward -> update 학습 루프 순환 1상태.

본문 3.7 "앞선 개념들이 하나의 학습 루프로 모입니다": 앞 절들의 수학 개념을 실제
학습 루프의 어느 위치에 쓰는지 한 화면 정리 — 네 칸 순환 다이어그램과 각 칸 아래
키워드(function / loss / chain rule / gradient descent).
정적 1상태(순환 구조가 한 화면에 보여야 함 — 상태 버튼 불요). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/training-loop-cycle.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "training-loop-cycle"
OUT.mkdir(parents=True, exist_ok=True)

BW, BH = 2.9, 1.25
# 시계 방향: predict(좌상) -> loss(우상) -> backward(우하) -> update(좌하)
BOXES = [
    ("predict", r"1. predict $\hat{y}$", "function", (0.0, 3.4), PRIMARY,
     PRIMARY_FILL),
    ("loss", r"2. loss $L$", "loss function", (6.4, 3.4), INK, "#ffffff"),
    ("backward", "3. backward", "chain rule", (6.4, 0.0), ORANGE, ORANGE_FILL),
    ("update", "4. update $w$", "gradient descent", (0.0, 0.0), INK,
     "#ffffff"),
]
POS = {k: p for k, _, _, p, _, _ in BOXES}


def arrow(ax, p0, p1):
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", color=INK, lw=3.0,
                        mutation_scale=22, shrinkA=0, shrinkB=0)
    ax.add_patch(a)


def main():
    f, ax = fig()
    for key, lab, kw, (x, y), edge, face in BOXES:
        ax.add_patch(Rectangle((x, y), BW, BH, facecolor=face, edgecolor=edge,
                               linewidth=2.8, zorder=2, joinstyle="miter"))
        ax.text(x + BW / 2, y + BH / 2 + 0.16, lab, ha="center", va="center",
                fontsize=17, color=INK, fontweight="bold", zorder=3)
        ax.text(x + BW / 2, y + BH / 2 - 0.33, kw, ha="center", va="center",
                fontsize=12, color=MUTED, zorder=3)
    # 시계 방향 화살표
    arrow(ax, (POS["predict"][0] + BW + 0.1, POS["predict"][1] + BH / 2),
          (POS["loss"][0] - 0.1, POS["loss"][1] + BH / 2))
    arrow(ax, (POS["loss"][0] + BW / 2, POS["loss"][1] - 0.1),
          (POS["backward"][0] + BW / 2, POS["backward"][1] + BH + 0.1))
    arrow(ax, (POS["backward"][0] - 0.1, POS["backward"][1] + BH / 2),
          (POS["update"][0] + BW + 0.1, POS["update"][1] + BH / 2))
    arrow(ax, (POS["update"][0] + BW / 2, POS["update"][1] + BH + 0.1),
          (POS["predict"][0] + BW / 2, POS["predict"][1] - 0.1))
    # 중앙 라벨
    cx = (POS["predict"][0] + POS["loss"][0] + BW) / 2
    cy = (POS["predict"][1] + BH + POS["update"][1]) / 2 - 0.30
    ax.text(cx, cy + 0.3, "one training step", ha="center", va="center",
            fontsize=15, color=INK, fontweight="bold")
    ax.text(cx, cy - 0.24, r"repeat $\times$ millions", ha="center",
            va="center", fontsize=12, color=MUTED)
    recenter(f, ax, pad=0.22)
    save(f, str(OUT / "cycle.webp"))


if __name__ == "__main__":
    main()
