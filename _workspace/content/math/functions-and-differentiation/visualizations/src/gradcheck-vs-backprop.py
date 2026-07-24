#!/usr/bin/env python3
"""gradcheck-vs-backprop — 검산기(작은 단위) vs 학습 엔진(모델 전체) 역할 대비 1상태.

본문 3.6 "AI 실무에서의 역할": gradient check를 학습 알고리즘으로 오해하는 지점 해소 —
왼쪽에는 작은 커스텀 함수 블록 하나와 유한차분 검사 루프(입력을 하나씩 밀어 봄),
오른쪽에는 층이 쌓인 신경망 전체와 "역전파 한 번으로 모든 gradient" 화살표.
정적 1상태(비교 대상이 한 화면에 공존 — 상태 버튼 불요). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/gradcheck-vs-backprop.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "gradcheck-vs-backprop"
OUT.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, label, face="#ffffff", edge=INK, lw=2.4, fs=16,
        tcol=INK, sub=None):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    dy = 0.16 if sub else 0.0
    ax.text(x + w / 2, y + h / 2 + dy, label, ha="center", va="center",
            fontsize=fs, color=tcol, fontweight="bold", zorder=3)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.30, sub, ha="center", va="center",
                fontsize=11, color=MUTED, zorder=3)


def main():
    f, ax = fig()
    # ---------- 왼쪽: gradient check (작은 단위 검산) ----------
    ax.text(1.9, 6.1, "gradient check", ha="center", fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(1.9, 5.55, "verify a SMALL piece", ha="center", fontsize=14,
            color=MUTED)
    box(ax, 0.6, 3.4, 2.6, 1.2, r"custom op $f$", face=PRIMARY_FILL,
        edge=PRIMARY, lw=2.8, fs=17)
    # 유한차분 루프(한 입력씩 밀어 보기)
    box(ax, 0.15, 1.6, 1.6, 0.9, r"$f(x)$", fs=14)
    box(ax, 2.05, 1.6, 1.6, 0.9, r"$f(x + h)$", fs=14)
    a1 = FancyArrowPatch((1.35, 3.4), (0.95, 2.5), arrowstyle="-|>",
                         color=INK, lw=2.2, mutation_scale=16,
                         connectionstyle="arc3,rad=0.25")
    a2 = FancyArrowPatch((2.45, 3.4), (2.85, 2.5), arrowstyle="-|>",
                         color=INK, lw=2.2, mutation_scale=16,
                         connectionstyle="arc3,rad=-0.25")
    ax.add_patch(a1)
    ax.add_patch(a2)
    ax.text(1.9, 0.95, "nudge ONE input at a time  ->  slow, but independent",
            ha="center", fontsize=13, color=INK)
    ax.text(1.9, 0.45, "compare with your formula gradient", ha="center",
            fontsize=13, color=MUTED)
    # ---------- 가운데 구분선 ----------
    ax.plot([5.1, 5.1], [-0.4, 6.3], color=FAINT, lw=1.8, ls=(0, (5, 4)))
    # ---------- 오른쪽: backprop (모델 전체 학습) ----------
    ax.text(8.5, 6.1, "backpropagation", ha="center", fontsize=20,
            color=ORANGE, fontweight="bold")
    ax.text(8.5, 5.55, "train the WHOLE model", ha="center", fontsize=14,
            color=MUTED)
    labels = ["layer 4", "layer 3", "layer 2", "layer 1"]
    for i, lab in enumerate(labels):
        y = 3.45 - i * 1.0
        box(ax, 7.0, y, 2.2, 0.75, lab, fs=14)
    box(ax, 7.0, 4.45, 2.2, 0.75, "loss", face=ORANGE_FILL, edge=ORANGE,
        lw=2.8, fs=15)
    # 역전파 화살표(위 -> 아래 한 번)
    ar = FancyArrowPatch((9.65, 4.8), (9.65, 0.55), arrowstyle="-|>",
                         color=ORANGE, lw=3.4, mutation_scale=22)
    ax.add_patch(ar)
    ax.text(9.95, 2.7, "ONE backward pass\n->  ALL gradients", ha="left",
            va="center", fontsize=14, color=ORANGE, fontweight="bold")
    ax.text(8.5, -0.25, "fast engine for every training step", ha="center",
            fontsize=13, color=MUTED)
    recenter(f, ax, pad=0.16)
    save(f, str(OUT / "overview.webp"))


if __name__ == "__main__":
    main()
