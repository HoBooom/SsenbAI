#!/usr/bin/env python3
"""grad-clip-vector-states — gradient clipping 벡터 3상태 (4.4).

본문 "gradient clipping은 큰 걸음의 길이를 자릅니다": clipping이 방향을
왜곡한다는 오해 해소 — 원점 기준으로 (1) 평상시 기울기 [0.6,-0.8](norm 1),
(2) 절벽 기울기 [6,-8](norm 10), (3) clipping 뒤 같은 방향 norm 1 벡터를 비교.
본문 코드 예시(g_calm, g_cliff, max_norm=1.0)와 수치 결속.
상태:
  calm    : |g| = 1.0 <= c — 그대로 통과
  cliff   : |g| = 10.0 — 한 걸음이 순간이동이 되는 절벽 기울기
  clipped : 방향 유지, 길이만 c = 1.0으로 절단 ([0.6,-0.8])
3상태 공통 캔버스(동일 xlim/ylim + aspect equal, bbox_inches 미사용 — 1280x720).
프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/optimization/visualizations/src/grad-clip-vector-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "grad-clip-vector-states"
OUT.mkdir(parents=True, exist_ok=True)

# 콘텐츠 중심 (2.75, -3.6), 16:9 데이터 창 (aspect equal이므로 캔버스와 동일 비율)
HALF_H = 5.55
HALF_W = HALF_H * 16 / 9
CX, CY = 2.75, -3.6
XLIM = (CX - HALF_W, CX + HALF_W)
YLIM = (CY - HALF_H, CY + HALF_H)


def canvas():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    # 원점 축(옅게) + max_norm 원
    ax.plot([XLIM[0] + 0.4, XLIM[1] - 0.4], [0, 0], color=FAINT, lw=1.6,
            zorder=1)
    ax.plot([0, 0], [YLIM[0] + 0.4, YLIM[1] - 0.4], color=FAINT, lw=1.6,
            zorder=1)
    ax.add_patch(Circle((0, 0), 1.0, facecolor="none", edgecolor=MUTED,
                        linewidth=2.4, linestyle=(0, (5, 4)), zorder=2))
    ax.annotate("max_norm  c = 1.0", xy=(-0.74, -0.68), xytext=(-5.6, -2.1),
                fontsize=14, color=MUTED,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.4))
    ax.text(0.14, 0.16, "0", fontsize=13, color=MUTED)
    return f, ax


def vec(ax, x, y, color, lw=4.2, alpha=1.0, z=5):
    ax.annotate("", xy=(x, y), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                shrinkA=0, shrinkB=0, mutation_scale=30,
                                alpha=alpha), zorder=z)


def header(ax, title, sub, color=PRIMARY):
    # 원(반지름 1)과 겹치지 않게 원점 오른쪽 위 공백 영역에 배치
    ax.text(1.55, YLIM[1] - 0.62, title, fontsize=18, color=color,
            fontweight="bold")
    ax.text(1.55, YLIM[1] - 1.38, sub, fontsize=13.5, color=MUTED)


def render_calm():
    f, ax = canvas()
    header(ax, "a normal gradient passes untouched",
           "|g| <= c  ->  min(1, c/|g|) = 1  ->  g is unchanged")
    vec(ax, 0.6, -0.8, PRIMARY)
    ax.text(0.95, -1.05, "g = [0.6, -0.8]\n|g| = 1.0", fontsize=16,
            color=PRIMARY, fontweight="bold", va="top")
    f.savefig(OUT / "calm.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered calm.webp")


def render_cliff():
    f, ax = canvas()
    header(ax, "a cliff : the gradient suddenly explodes",
           "one raw step of length 10 would be a teleport, not a step",
           color=ORANGE)
    vec(ax, 0.6, -0.8, FAINT, lw=3.0, z=4)  # 평상시 기울기(참조)
    vec(ax, 6.0, -8.0, ORANGE)
    ax.text(3.3, -4.55, "g = [6.0, -8.0]\n|g| = 10.0", fontsize=16,
            color=ORANGE, fontweight="bold", ha="right", va="top")
    f.savefig(OUT / "cliff.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered cliff.webp")


def render_clipped():
    f, ax = canvas()
    header(ax, "after clipping : same direction, length 1.0",
           "g * (c/|g|) = [6,-8] * 0.1 = [0.6, -0.8]  -  every component scaled alike")
    vec(ax, 6.0, -8.0, FAINT, lw=3.0, z=4)  # 잘리기 전(옅게)
    ax.text(6.15, -8.05, "before\n|g| = 10.0", fontsize=13, color=MUTED,
            va="top")
    vec(ax, 0.6, -0.8, PRIMARY)
    ax.text(1.85, -1.35, "clipped g = [0.6, -0.8]\n|g| = 1.0", fontsize=16,
            color=PRIMARY, fontweight="bold", va="top")
    f.savefig(OUT / "clipped.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered clipped.webp")


if __name__ == "__main__":
    render_calm()
    render_cliff()
    render_clipped()
