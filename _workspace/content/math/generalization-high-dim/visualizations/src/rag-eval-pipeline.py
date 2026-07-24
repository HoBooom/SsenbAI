#!/usr/bin/env python3
"""rag-eval-pipeline — RAG 검색 평가 흐름도 1상태.

본문 11.6 "네 번째 질문 — 고차원 임베딩의 검색 품질" 직후: query embedding →
ANN top-k → reranker → final context 파이프라인과, 각 단계에서 보는 평가 지표
(recall@k, precision)를 흐름도로 정리 — 고차원 유사도 개념이 배포 전 검색 평가
지표로 이어지는 장면. 정적 1상태. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/rag-eval-pipeline.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "rag-eval-pipeline"
OUT.mkdir(parents=True, exist_ok=True)

BW, BH, GAP = 3.0, 1.5, 1.0
BOXES = [
    ("query\nembedding", "text -> vector", "#ffffff", INK),
    ("ANN search\n(top-k)", "fast candidates", PRIMARY_FILL, PRIMARY),
    ("reranker", "precise ordering", ORANGE_FILL, ORANGE),
    ("final\ncontext", "into the LLM", "#ffffff", INK),
]
METRICS = [None,
           "check: recall@k\nanswer in top-k?",
           "check: precision\ntop result right?",
           None]


def main():
    f, ax = fig()
    for i, ((label, sub, face, edge), metric) in enumerate(zip(BOXES,
                                                               METRICS)):
        x = i * (BW + GAP)
        ax.add_patch(Rectangle((x, 2.0), BW, BH, facecolor=face,
                               edgecolor=edge, linewidth=2.8, zorder=2,
                               joinstyle="miter"))
        ax.text(x + BW / 2, 2.0 + BH / 2 + 0.16, label, ha="center",
                va="center", fontsize=14.5, color=INK, fontweight="bold",
                zorder=3)
        ax.text(x + BW / 2, 2.0 + 0.24, sub, ha="center", va="center",
                fontsize=10.5, color=MUTED, zorder=3)
        if i > 0:
            ax.add_patch(FancyArrowPatch((x - GAP + 0.06, 2.0 + BH / 2),
                                         (x - 0.06, 2.0 + BH / 2),
                                         arrowstyle="-|>", color=INK, lw=3.0,
                                         mutation_scale=22))
        if metric:
            ax.plot([x + BW / 2, x + BW / 2], [1.86, 1.30], color=MUTED,
                    lw=1.8, linestyle=":", zorder=1)
            ax.text(x + BW / 2, 0.95, metric, ha="center", va="center",
                    fontsize=11.5, color=INK, zorder=3)

    ax.text((3 * (BW + GAP) + BW) / 2, 4.6,
            "evaluating retrieval before deployment",
            ha="center", fontsize=17, color=INK, fontweight="bold")
    ax.text((3 * (BW + GAP) + BW) / 2, 4.15,
            "high-dim scores crowd together - so measure each stage",
            ha="center", fontsize=12.5, color=MUTED)

    # 2:1 고정 박스로 중앙 정렬(콘텐츠 x 0~15, y 중심 2.7)
    recenter(f, ax, box=(-0.25, -0.4, 15.25, 7.35))
    save(f, str(OUT / "pipeline.webp"))


if __name__ == "__main__":
    main()
