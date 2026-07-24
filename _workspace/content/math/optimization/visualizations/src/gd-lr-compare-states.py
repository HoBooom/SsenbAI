#!/usr/bin/env python3
"""gd-lr-compare-states — 학습률 0.1 / 0.3 / 1.1 세 경로 비교 3상태 (4.1).

본문 "학습률은 보폭 다이얼입니다": 학습률이 '빠르기'만 결정한다는 오해를 해소 —
같은 포물선 L(w)=w^2, 같은 시작점 w=5.0에서 보폭만 바꾼 실제 경사하강 경로.
점 순서 번호(0,1,2,...)로 이동 순서를 표시(md 설계 메모의 "점 순서" 요구).
상태:
  small   : lr = 0.1 — 안전하지만 느림(10걸음 뒤에도 w = 0.54)
  good    : lr = 0.3 — 몇 걸음 만에 바닥 안착
  diverge : lr = 1.1 — 걸음마다 반대편 더 높은 곳으로, 발산
3상태 공통 캔버스(동일 xlim/ylim, bbox_inches 미사용 — 크기 고정 1280x720).
경로 수치는 w_{t+1} = (1 - 2*lr) * w_t 실제 계산값. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/gd-lr-compare-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "gd-lr-compare-states"
OUT.mkdir(parents=True, exist_ok=True)

XLIM = (-9.9, 9.9)
YLIM = (-4.5, 93.0)
# 상태별로 순서 번호를 붙일 걸음(겹침 방지)
NUM_AT = {0.1: {0, 2, 4, 6, 10}, 0.3: {0, 1, 2, 3}, 1.1: {0, 1, 2, 3}}


def path(lr, n):
    ws = [5.0]
    for _ in range(n):
        w = ws[-1]
        ws.append(w - lr * 2 * w)
    return ws


STATES = [
    ("small", 0.1, 10, "lr = 0.1  -  safe but slow",
     "10 steps later, still w = 0.54"),
    ("good", 0.3, 6, "lr = 0.3  -  settles at the bottom",
     "steps shrink by themselves near the valley"),
    ("diverge", 1.1, 3, "lr = 1.1  -  overshoots, diverges",
     "each step lands HIGHER on the other side"),
]


def render(name, lr, n, title, sub):
    ws = path(lr, n)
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

    t = np.linspace(-8.9, 8.9, 400)
    ax.plot(t, t**2, color=INK, lw=3.0, zorder=3)
    ax.text(6.9, 40.0, r"$L(w) = w^2$", ha="left", va="center",
            fontsize=16, color=INK, fontweight="bold")

    xs = np.array(ws)
    ys = xs**2
    # 경로 화살표
    for i in range(len(xs) - 1):
        ax.annotate("", xy=(xs[i + 1], ys[i + 1]), xytext=(xs[i], ys[i]),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY,
                                    lw=2.6, shrinkA=6, shrinkB=6,
                                    mutation_scale=18), zorder=4)
    ax.scatter(xs[1:], ys[1:], s=55, color=PRIMARY, zorder=5)
    ax.scatter([xs[0]], [ys[0]], s=150, color=PRIMARY, edgecolor=INK,
               linewidth=1.8, zorder=6)
    # 점 순서 번호(겹침 방지를 위해 상태별 지정 걸음만)
    for i, (x, y) in enumerate(zip(xs, ys)):
        if i not in NUM_AT[lr]:
            continue
        dy = 3.0 if lr == 1.1 else 2.4
        ax.text(x, y + dy, str(i), ha="center", va="bottom", fontsize=12,
                color=MUTED, fontweight="bold")
    ax.text(xs[0] + 0.35, ys[0] - 2.0, "start", ha="left", va="top",
            fontsize=14, color=PRIMARY, fontweight="bold")
    # 골짜기 바닥 표시
    ax.scatter([0], [0], marker="*", s=260, color=INK, zorder=6)
    ax.text(0, -3.4, "minimum", ha="center", va="top", fontsize=12, color=INK)

    ax.text(-9.4, 88.5, title, fontsize=21, color=PRIMARY, fontweight="bold")
    ax.text(-9.4, 82.6, sub, fontsize=14, color=MUTED)

    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp")


if __name__ == "__main__":
    for name, lr, n, title, sub in STATES:
        render(name, lr, n, title, sub)
