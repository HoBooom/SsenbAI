#!/usr/bin/env python3
"""close-scores-ranking — 고차원 검색에서 촘촘해진 유사도 점수 랭킹 1상태.

본문 11.4 "모두 0이면 검색이 불가능한가요?" 직후: 쿼리 벡터에 대한 문서들의
코사인 점수가 0.43 / 0.41 / 0.39처럼 촘촘한 막대로 나란히 서는 랭킹 장면 —
고차원에서 점수 대비가 작아져 1위만 절대적으로 믿기 어렵고 후처리(재랭킹)가
중요해진다. 본문 수치(0.43 관련 / 0.39 덜 관련)를 그대로 사용.
정적 1상태. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/close-scores-ranking.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY,
                      PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "close-scores-ranking"
OUT.mkdir(parents=True, exist_ok=True)

DOCS = [("doc A", 0.43, "relevant"),
        ("doc B", 0.41, "somewhat related"),
        ("doc C", 0.39, "less relevant")]


def main():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.13, right=0.94, top=0.88, bottom=0.13)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 0.5)
    ax.set_ylim(-0.7, 2.9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_yticks([2.2, 1.2, 0.2])
    ax.set_yticklabels([d[0] for d in DOCS], fontsize=15, color=INK)
    ax.set_xlabel("cosine similarity to the query", fontsize=14, color=INK)
    ax.grid(True, axis="x", color=FAINT, lw=0.8, alpha=0.6)

    for (name, score, tag), y in zip(DOCS, (2.2, 1.2, 0.2)):
        face = PRIMARY_FILL if y == 2.2 else "#ffffff"
        ax.add_patch(Rectangle((0, y - 0.28), score, 0.56, facecolor=face,
                               edgecolor=PRIMARY, linewidth=2.8, zorder=3,
                               joinstyle="miter"))
        ax.text(score - 0.008, y, f"{score:.2f}", fontsize=16, color=INK,
                va="center", ha="right", fontweight="bold")
        ax.text(0.012, y, tag, fontsize=12.5, color=MUTED, va="center")

    # 1위-3위 차이 브래킷
    ax.plot([0.455, 0.455], [0.2, 2.2], color=ORANGE, lw=2.6, zorder=4)
    ax.plot([0.447, 0.455], [2.2, 2.2], color=ORANGE, lw=2.6, zorder=4)
    ax.plot([0.447, 0.455], [0.2, 0.2], color=ORANGE, lw=2.6, zorder=4)
    ax.text(0.462, 1.2, "top1 - top3\n= 0.04", fontsize=14, color=ORANGE,
            va="center", fontweight="bold")

    f.text(0.13, 0.935, "high-dim search: the scores crowd together",
           fontsize=20, color=INK, fontweight="bold")
    f.savefig(OUT / "ranking.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered ranking.webp")


if __name__ == "__main__":
    main()
