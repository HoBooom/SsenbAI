#!/usr/bin/env python3
"""minibatch-cost-states — full-batch vs mini-batch 한 걸음의 계산 비용 3상태 (4.2).

본문 "정확한 기울기는 비쌉니다": '정확한 gradient가 항상 더 좋다'는 생각이
놓치는 계산 비용을 시각화 — 파라미터를 "한 번" 갱신하기 위해 데이터를 얼마나
읽어야 하는지를 데이터 격자(전체 채점 vs 128개 표본)와 비용 막대로 비교.
상태:
  full-batch   : 전체 1,000,000개를 모두 읽어야 한 걸음 (격자 전부 강조)
  mini-batch   : 무작위 128개만 읽고 한 걸음 (격자 일부만 강조)
  cost-compare : 한 걸음 비용 막대 1,000,000 vs 128 (~7,800x 차이)
3상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
mini-batch 강조 셀 위치는 고정 시드(rng 7) 결정론. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/minibatch-cost-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL)

OUT = Path(__file__).resolve().parent.parent / "frames" / "minibatch-cost-states"
OUT.mkdir(parents=True, exist_ok=True)

COLS, ROWS = 18, 8
CELL = 0.335
GX, GY = 0.75, 1.65  # 격자 왼쪽 아래


def canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def box(ax, cx, cy, w, h, text, edge=INK, face="#ffffff", tcol=INK, fs=14):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=edge, linewidth=2.6, zorder=3,
                           joinstyle="miter"))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=tcol,
            fontweight="bold", zorder=4)


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.8):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                shrinkA=4, shrinkB=4, mutation_scale=22),
                zorder=5)


def grid(ax, picked=None):
    """데이터 격자 — picked=None이면 전부 강조, 아니면 해당 셀만 강조."""
    for r in range(ROWS):
        for c in range(COLS):
            x, y = GX + c * CELL, GY + r * CELL
            if picked is None:
                face, edge, lw = PRIMARY_FILL, PRIMARY, 1.4
            elif (r, c) in picked:
                face, edge, lw = PRIMARY, PRIMARY, 1.4
            else:
                face, edge, lw = "#ffffff", FAINT, 1.0
            ax.add_patch(Rectangle((x, y), CELL, CELL, facecolor=face,
                                   edgecolor=edge, linewidth=lw, zorder=2,
                                   joinstyle="miter"))
    ax.text(GX, GY - 0.32, "training data   N = 1,000,000 examples",
            fontsize=13, color=MUTED, va="top")


def flow_boxes(ax, grad_label):
    gx_right = GX + COLS * CELL
    arrow(ax, gx_right + 0.12, 3.0, gx_right + 1.05, 3.0)
    box(ax, gx_right + 2.35, 3.0, 2.45, 1.05, grad_label, fs=12)
    arrow(ax, gx_right + 3.62, 3.0, gx_right + 4.35, 3.0)
    box(ax, gx_right + 5.15, 3.0, 1.5, 1.05, "ONE\nupdate step", fs=12,
        edge=PRIMARY, face=PRIMARY_FILL, tcol=PRIMARY)


def render_full():
    f, ax = canvas()
    ax.text(0.75, 6.7, "full-batch : read ALL the data for one single step",
            fontsize=20, color=PRIMARY, fontweight="bold")
    grid(ax)
    flow_boxes(ax, "exact average\ngradient")
    ax.text(0.75, 0.62, "cost per step  =  1,000,000 gradient evaluations",
            fontsize=16, color=INK, fontweight="bold")
    f.savefig(OUT / "full-batch.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered full-batch.webp")


def render_mini():
    rng = np.random.default_rng(7)
    idx = rng.choice(ROWS * COLS, size=6, replace=False)
    picked = {(int(i) // COLS, int(i) % COLS) for i in idx}
    f, ax = canvas()
    ax.text(0.75, 6.7, "mini-batch : read only 128 random examples per step",
            fontsize=20, color=PRIMARY, fontweight="bold")
    grid(ax, picked=picked)
    flow_boxes(ax, "estimated avg.\ngradient")
    ax.text(0.75, 0.62, "cost per step  =  128 gradient evaluations",
            fontsize=16, color=INK, fontweight="bold")
    f.savefig(OUT / "mini-batch.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered mini-batch.webp")


def render_compare():
    f, ax = canvas()
    ax.text(0.75, 6.7, "cost of ONE update step", fontsize=20, color=PRIMARY,
            fontweight="bold")
    bar_x, bar_w = 3.6, 8.2
    # full-batch 막대
    ax.add_patch(Rectangle((bar_x, 4.35), bar_w, 0.85, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.6, zorder=3,
                           joinstyle="miter"))
    ax.text(bar_x - 0.25, 4.775, "full-batch", ha="right", va="center",
            fontsize=15, color=INK, fontweight="bold")
    ax.text(bar_x + bar_w + 0.15, 4.775, "1,000,000", ha="left", va="center",
            fontsize=15, color=INK, fontweight="bold")
    # mini-batch 막대 (같은 눈금 — 거의 보이지 않는 것이 포인트)
    mini_w = bar_w * 128 / 1_000_000
    ax.add_patch(Rectangle((bar_x, 2.75), max(mini_w, 0.02), 0.85,
                           facecolor=PRIMARY, edgecolor=PRIMARY, linewidth=2.4,
                           zorder=3, joinstyle="miter"))
    ax.text(bar_x - 0.25, 3.175, "mini-batch", ha="right", va="center",
            fontsize=15, color=INK, fontweight="bold")
    ax.text(bar_x + 0.2, 3.175, "128  (too small to even see)", ha="left",
            va="center", fontsize=15, color=PRIMARY, fontweight="bold")
    ax.text(3.6, 1.45, "same scale  ->  one mini-batch step is ~7,800x cheaper",
            fontsize=16, color=INK, fontweight="bold")
    ax.text(3.6, 0.85, "cheap steps can be taken thousands of times more often",
            fontsize=13, color=MUTED)
    f.savefig(OUT / "cost-compare.webp", format="webp", facecolor=CANVAS,
              dpi=100)
    plt.close(f)
    print("rendered cost-compare.webp")


if __name__ == "__main__":
    render_full()
    render_mini()
    render_compare()
