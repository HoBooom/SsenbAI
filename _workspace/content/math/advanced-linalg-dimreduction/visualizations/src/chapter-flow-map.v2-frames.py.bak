#!/usr/bin/env python3
"""chapter-flow-map — 7.1~7.5 흐름과 세 응용(추천·LoRA·spectral)의 구조도 1상태.

본문 7.6 도입: 각 절을 따로 외우지 않고 basis -> eigen -> SVD -> PCA -> low-rank
한 흐름으로 잇고, 그 흐름이 추천시스템·LoRA·spectral clustering 세 응용으로
갈라짐을 보인다.
상태: map (단일 — 정적 그림, recenter+tight 저장)
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/chapter-flow-map.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import FancyArrowPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, fig,
                      recenter, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "chapter-flow-map"
OUT.mkdir(parents=True, exist_ok=True)

f, ax = fig()

BW, BH, GAP = 5.5, 1.05, 0.62          # 왼쪽 체인 박스
AW, AH = 5.9, 1.15                      # 오른쪽 응용 박스

chain = [
    ("basis  (7.1)", "read coordinates in chosen axes"),
    ("eigenvector  (7.2)", "directions a matrix keeps"),
    ("SVD  (7.3)", "sort directions by importance"),
    ("PCA  (7.4)", "keep directions of largest spread"),
    ("low-rank  (7.5)", "keep only the top-k pieces"),
]
apps = [
    ("Spectral clustering", "graph eigenvector coordinates"),
    ("RecSys", "latent taste factors"),
    ("LoRA", "thin update  dW = B A"),
]

top = (len(chain) - 1) * (BH + GAP)
cpos = {}
for i, (name, sub) in enumerate(chain):
    y = top - i * (BH + GAP)
    ax.add_patch(Rectangle((0, y), BW, BH, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.6, joinstyle="miter", zorder=3))
    ax.text(BW / 2, y + BH * 0.64, name, fontsize=16.5, fontweight="bold",
            color=INK, ha="center", va="center", zorder=4)
    ax.text(BW / 2, y + BH * 0.26, sub, fontsize=11.5, color=MUTED,
            ha="center", va="center", zorder=4)
    cpos[i] = y
    if i > 0:
        ax.add_patch(FancyArrowPatch((BW / 2, cpos[i - 1]),
                                     (BW / 2, y + BH), arrowstyle="-|>",
                                     mutation_scale=20, color=INK, lw=2.4,
                                     zorder=2))

AX0 = BW + 3.4
atop = top - 0.1
apos = {}
for i, (name, sub) in enumerate(apps):
    y = atop - i * (AH + 1.05)
    ax.add_patch(Rectangle((AX0, y), AW, AH, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.8,
                           joinstyle="miter", zorder=3))
    ax.text(AX0 + AW / 2, y + AH * 0.64, name, fontsize=17.5,
            fontweight="bold", color=INK, ha="center", va="center", zorder=4)
    ax.text(AX0 + AW / 2, y + AH * 0.26, sub, fontsize=12.5, color=MUTED,
            ha="center", va="center", zorder=4)
    apos[i] = y

# 흐름 -> 응용 연결 (파랑): eigen->Spectral, SVD->RecSys, low-rank->LoRA
links = [(1, 0), (2, 1), (4, 2)]
for ci, ai in links:
    p0 = (BW + 0.12, cpos[ci] + BH / 2)
    p1 = (AX0 - 0.12, apos[ai] + AH / 2)
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22,
                                 color=PRIMARY, lw=3.0, zorder=2,
                                 connectionstyle="arc3,rad=-0.08"))

cx = (AX0 + AW) / 2
ax.text(cx, top + BH + 1.5, "One lens: find the important directions of a big matrix",
        fontsize=24, fontweight="bold", color=INK, ha="center", va="center")
ax.text(cx, top + BH + 0.9, "five tools, three real AI systems",
        fontsize=16.5, color=MUTED, ha="center", va="center")

recenter(f, ax)
save(f, str(OUT / "map.webp"))
