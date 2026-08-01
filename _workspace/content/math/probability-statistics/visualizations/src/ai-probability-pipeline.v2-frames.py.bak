#!/usr/bin/env python3
"""ai-probability-pipeline — 5장 도구가 한 파이프라인에 배치되는 정적 다이어그램(1상태).

흐름: input x -> model -> logits z -> softmax -> P(y|x) 분포 -> (학습: cross-entropy/MLE,
생성: sampling, 판단: uncertainty) 세 갈래. 학습 포인트: 절별 공식이 독립된 지식이
아니라 실제 AI 파이프라인 안에서 연결되는 순서를 한 장으로 조망. 단일 상태 — tight 저장.

실행: tools/viz/.venv/bin/python ai-probability-pipeline.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import (CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT, plt)  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "ai-probability-pipeline"
OUT.mkdir(parents=True, exist_ok=True)

f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
ax.set_facecolor(CANVAS)
ax.axis("off")
ax.set_aspect("equal")

BH = 1.35


def box(x, y, w, main, sub, accent=False, sub_above=False):
    edge = PRIMARY if accent else INK
    face = PRIMARY_FILL if accent else "#ffffff"
    tcol = PRIMARY if accent else INK
    ax.add_patch(Rectangle((x, y), w, BH, facecolor=face, edgecolor=edge,
                           linewidth=3.0 if accent else 2.4, zorder=2,
                           joinstyle="miter"))
    ax.text(x + w / 2, y + BH / 2, main, ha="center", va="center",
            fontsize=15, color=tcol, fontweight="bold", zorder=3)
    if sub:
        sy = y + BH + 0.34 if sub_above else y - 0.34
        ax.text(x + w / 2, sy, sub, ha="center", va="center",
                fontsize=10.5, color=MUTED, zorder=3)


def arr(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=22, linewidth=2.6, color=INK,
                                 zorder=4))


ax.text(7.8, 7.6, "one pipeline - every tool from this chapter",
        ha="center", va="center", fontsize=21, color=PRIMARY, fontweight="bold")

# 본선: input -> model -> logits -> softmax -> P(y|x)
Y = 4.9
YC = Y + BH / 2
box(0.2, Y, 2.3, "input  x", "image / prompt")
arr(2.55, YC, 3.05, YC)
box(3.1, Y, 2.3, "model", "f(x)")
arr(5.45, YC, 5.95, YC)
box(6.0, Y, 2.3, "logits  z", "raw scores  (5.6)")
arr(8.35, YC, 8.85, YC)
box(8.9, Y, 2.5, "softmax", "positive, sum = 1")
arr(11.45, YC, 11.95, YC)
box(12.0, Y, 3.4, "P(y | x)", "conditional distribution  (5.1, 5.3)",
    accent=True, sub_above=True)

# 세 갈래: 학습 / 생성 / 판단
X0 = 13.7                    # 분포 박스 바닥 중앙
YB = 1.75                    # 갈래 박스 y
box(4.2, YB, 3.5, "training", "cross-entropy loss\n= MLE / MAP  (5.4)")
box(8.2, YB, 3.5, "generation", "sampling +\ntemperature  (5.5)")
box(12.2, YB, 3.5, "uncertainty", "peaked or spread?\n(5.2)")
arr(X0, Y - 0.05, 5.95, YB + BH + 0.12)
arr(X0, Y - 0.05, 9.95, YB + BH + 0.12)
arr(X0, Y - 0.05, 13.95, YB + BH + 0.12)

ax.set_xlim(-0.1, 15.9)
ax.set_ylim(0.2, 8.4)
f.savefig(OUT / "main.webp", format="webp", bbox_inches="tight",
          facecolor=CANVAS, dpi=100)
plt.close(f)
print("saved main.webp")
