#!/usr/bin/env python3
"""deploy-checklist-board — 배포 전 점검 보드 5칸 체크리스트 1상태.

본문 11.6 도입 직후: 11장 앞 절들의 개념(검증 곡선, bias/variance 진단,
정칙화·정규화, 임베딩 검색, 규모·예산)이 독립 주제가 아니라 하나의 배포 판단
흐름으로 연결됨을 보드 형태로 정리. 다섯 칸 → deploy? 로 이어지는 흐름.
정적 1상태(전체 흐름이 한 화면에 보여야 함). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/deploy-checklist-board.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL,
                      PRIMARY, PRIMARY_FILL, fig, recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "deploy-checklist-board"
OUT.mkdir(parents=True, exist_ok=True)

BW, BH, GAP = 3.55, 1.7, 0.75
ITEMS = [
    ("1. validation curve", "gap = val - train\nsafe stopping point?", "11.1"),
    ("2. bias or variance", "underfit vs overfit\nwhich failure is it?", "11.2"),
    ("3. reg / norm", "penalty for the gap\nnorm for stability", "11.3"),
    ("4. embedding search", "scores crowd in high dim\nrecall@k, rerank", "11.4"),
    ("5. scale & budget", "model vs data vs compute\ngrow them together", "11.5"),
]


def arrow(ax, p0, p1):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", color=INK, lw=3.0,
                                 mutation_scale=22, shrinkA=0, shrinkB=0))


def main():
    f, ax = fig()
    # 상단 3칸, 하단 2칸 + deploy 박스
    top = [(0.0, 3.2), (BW + GAP, 3.2), (2 * (BW + GAP), 3.2)]
    bot = [(0.0, 0.0), (BW + GAP, 0.0)]
    slots = top + bot
    for (x, y), (title, desc, ref) in zip(slots, ITEMS):
        ax.add_patch(Rectangle((x, y), BW, BH, facecolor="#ffffff",
                               edgecolor=INK, linewidth=2.8, zorder=2,
                               joinstyle="miter"))
        ax.text(x + BW / 2, y + BH - 0.42, title, ha="center", va="center",
                fontsize=12.5, color=INK, fontweight="bold", zorder=3)
        ax.text(x + BW / 2, y + 0.62, desc, ha="center", va="center",
                fontsize=10.8, color=MUTED, zorder=3)
        ax.text(x + BW - 0.10, y + 0.14, ref, ha="right", va="bottom",
                fontsize=10, color=PRIMARY, fontweight="bold", zorder=3)

    dx, dy = 2 * (BW + GAP), 0.0
    ax.add_patch(Rectangle((dx, dy), BW, BH, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=3.2, zorder=2,
                           joinstyle="miter"))
    ax.text(dx + BW / 2, dy + BH / 2 + 0.18, "deploy?", ha="center",
            va="center", fontsize=17, color=INK, fontweight="bold", zorder=3)
    ax.text(dx + BW / 2, dy + BH / 2 - 0.38, "all five checked", ha="center",
            va="center", fontsize=11, color=MUTED, zorder=3)

    # 흐름 화살표: 1->2->3 (상단), 3->4 (꺾임), 4->5->deploy (하단)
    arrow(ax, (BW + 0.06, 3.2 + BH / 2), (BW + GAP - 0.06, 3.2 + BH / 2))
    arrow(ax, (2 * (BW + GAP) - GAP + 0.06, 3.2 + BH / 2),
          (2 * (BW + GAP) - 0.06, 3.2 + BH / 2))
    arrow(ax, (2 * (BW + GAP) + BW / 2, 3.2 - 0.06),
          (BW / 2 + 0.9, BH + 0.06))
    arrow(ax, (BW + 0.06, BH / 2), (BW + GAP - 0.06, BH / 2))
    arrow(ax, (BW + GAP + BW + 0.06, BH / 2),
          (2 * (BW + GAP) - 0.06, BH / 2))

    ax.text((2 * (BW + GAP) + BW) / 2, 5.6,
            "before you ship a model - five checks from this chapter",
            ha="center", fontsize=17, color=INK, fontweight="bold")

    # 2:1 고정 박스로 중앙 정렬(콘텐츠 x 0~12.15, y -0.1~5.9)
    recenter(f, ax, box=(-0.02, -0.15, 12.17, 5.95))
    save(f, str(OUT / "board.webp"))


if __name__ == "__main__":
    main()
