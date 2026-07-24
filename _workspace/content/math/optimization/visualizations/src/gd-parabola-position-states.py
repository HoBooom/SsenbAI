#!/usr/bin/env python3
"""gd-parabola-position-states — L(w)=w^2 포물선 위 파라미터 위치 3상태 (4.1).

본문 "손실이 먼저입니다": 손실 함수(곡선)와 파라미터 위치(가로축 위 한 점)를
별개 개념으로 구분하지 못하는 난점을 해소 — w=5(시작), w=2(이동 후), w=0(최저점)
세 위치에서 파라미터 값(가로축)과 손실 값(세로축)을 점선으로 각각 떨어뜨려 보여줌.
상태:
  w5 : w = 5.0, L = 25.0 — 시작 위치
  w2 : w = 2.0, L = 4.0  — 이동한 뒤
  w0 : w = 0.0, L = 0.0  — 가장 낮은 지점
3상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/gd-parabola-position-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "gd-parabola-position-states"
OUT.mkdir(parents=True, exist_ok=True)

STATES = [
    ("w5", 5.0, "start"),
    ("w2", 2.0, "after moving"),
    ("w0", 0.0, "the minimum"),
]
ALL_W = [5.0, 2.0, 0.0]
XLIM = (-6.9, 6.9)
YLIM = (-3.4, 30.5)


def render(name, w_cur, tag):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=12)
    ax.set_xlabel("w  (parameter)", fontsize=14, color=INK)
    ax.set_ylabel("L(w)  (loss)", fontsize=14, color=INK)

    # 곡선 L(w) = w^2
    t = np.linspace(-5.25, 5.25, 400)
    ax.plot(t, t**2, color=INK, lw=3.2, zorder=3)
    ax.text(5.1, 5.1**2 + 1.0, r"$L(w) = w^2$", ha="left", va="bottom",
            fontsize=17, color=INK, fontweight="bold")

    # 나머지 두 위치는 옅은 참조점
    for w in ALL_W:
        if w != w_cur:
            ax.scatter([w], [w**2], s=70, facecolor="#ffffff", edgecolor=FAINT,
                       linewidth=2.0, zorder=4)

    # 현재 위치 — 파라미터 값(가로)과 손실 값(세로)을 점선으로 분리
    L = w_cur**2
    ax.scatter([w_cur], [L], s=170, color=ORANGE, edgecolor=INK,
               linewidth=2.0, zorder=6)
    ax.plot([w_cur, w_cur], [0, L], color=MUTED, lw=2.0, ls=(0, (5, 4)), zorder=2)
    ax.plot([0, w_cur], [L, L], color=MUTED, lw=2.0, ls=(0, (5, 4)), zorder=2)
    ax.scatter([w_cur], [0], s=60, color=PRIMARY, zorder=5, clip_on=False)
    ax.text(w_cur, -1.9, f"w = {w_cur:.1f}", ha="center", va="top",
            fontsize=16, color=PRIMARY, fontweight="bold")
    if w_cur == 0:
        ax.text(2.2, 1.2, "L = 0.0  (lowest)", ha="left", va="bottom",
                fontsize=16, color=PRIMARY, fontweight="bold")
    elif L > 20:  # 헤더 텍스트와 겹치지 않게 점선 아래에 배치
        ax.text(w_cur / 2, L - 1.4, f"L = {L:.1f}", ha="center", va="top",
                fontsize=16, color=PRIMARY, fontweight="bold")
    else:
        ax.text(-0.25, L + 0.4, f"L = {L:.1f}", ha="right", va="bottom",
                fontsize=16, color=PRIMARY, fontweight="bold")

    # 상태 헤더
    ax.text(-6.5, 28.6, tag, fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(-6.5, 26.2, f"parameter w = {w_cur:.1f}   ->   loss L(w) = {L:.1f}",
            fontsize=15, color=INK)
    ax.text(-6.5, 24.3, "the model changes w,  the height L(w) follows",
            fontsize=13, color=MUTED)

    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    for name, w, tag in STATES:
        render(name, w, tag)
