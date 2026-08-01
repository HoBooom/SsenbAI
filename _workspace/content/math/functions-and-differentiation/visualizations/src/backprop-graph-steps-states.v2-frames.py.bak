#!/usr/bin/env python3
"""backprop-graph-steps-states — 계산 그래프 h=w1*x, y=w2*h 위의 역전파 4단계.

본문 3.7 "연쇄법칙이 한 줄씩 이어지는 방식": 연쇄법칙 공식의 각 항이 그래프의 어느
화살표에서 오는지 연결 — x=1, w1=2, w2=3 (본문·코드와 동일 수치).
순전파: h = w1*x = 2, y = w2*h = 6. 역전파: dy/dy=1 -> dy/dw2=h=2, dy/dh=w2=3
-> dy/dw1 = (dy/dh)*x = 3.
상태:
  forward    : 순전파 값 채우기 (x=1, w1=2 -> h=2, w2=3 -> y=6)
  seed       : 출력 자기 자신에 대한 민감도 1에서 출발
  distribute : y = w2*h 를 지나 w2와 h로 민감도 분배 (dy/dw2=2, dy/dh=3)
  complete   : h = w1*x 를 지나 w1까지 — dy/dw1 = 3*1 = 3 완성
4상태 공통 캔버스(동일 xlim/ylim). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/backprop-graph-steps-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, save)

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "backprop-graph-steps-states")
OUT.mkdir(parents=True, exist_ok=True)

BW, BH = 1.25, 0.95
# 노드 위치(왼쪽 아래 기준)
POS = {
    "x":  (0.0, 3.4),
    "w1": (0.0, 1.4),
    "m1": (2.3, 2.4),   # 곱셈 노드 1
    "h":  (4.4, 2.4),
    "w2": (4.4, 0.4),
    "m2": (6.7, 1.4),   # 곱셈 노드 2
    "y":  (8.8, 1.4),
}
XLIM = (-1.1, 12.3)
YLIM = (-1.3, 6.2)


def node(ax, key, label, face="#ffffff", edge=INK, lw=2.4):
    x, y = POS[key]
    if key.startswith("m"):
        c = Circle((x + 0.45, y + BH / 2), 0.42, facecolor=face,
                   edgecolor=edge, linewidth=lw, zorder=2)
        ax.add_patch(c)
        ax.text(x + 0.45, y + BH / 2 - 0.02, r"$\times$", ha="center",
                va="center", fontsize=20, color=INK, fontweight="bold",
                zorder=3)
    else:
        ax.add_patch(Rectangle((x, y), BW, BH, facecolor=face, edgecolor=edge,
                               linewidth=lw, zorder=2, joinstyle="miter"))
        ax.text(x + BW / 2, y + BH / 2, label, ha="center", va="center",
                fontsize=18, color=INK, fontweight="bold", zorder=3)


def edge_arrow(ax, a, b, color=INK, lw=2.2):
    xa, ya = POS[a]
    xb, yb = POS[b]
    ca = (xa + (0.9 if a.startswith("m") else BW), ya + BH / 2)
    cb = (xb + (0.0 if not b.startswith("m") else 0.03), yb + BH / 2)
    ax.annotate("", xy=cb, xytext=ca,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                shrinkA=2, shrinkB=2), zorder=1)


def grad_tag(ax, key, txt, dy=1.55):
    x, y = POS[key]
    ax.text(x + BW / 2, y + BH + dy - 0.95, txt, ha="center", va="center",
            fontsize=15, color=ORANGE, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.32", facecolor=ORANGE_FILL,
                      edgecolor=ORANGE, linewidth=1.8))


def back_arrow(ax, a, b, rad=0.0):
    """a에서 b로 (역방향) 주황 화살표 — 노드 위쪽으로 살짝 굽음."""
    xa, ya = POS[a]
    xb, yb = POS[b]
    ax.annotate("", xy=(xb + BW / 2 + 0.25, yb + BH + 0.10),
                xytext=(xa + BW / 2 - 0.25, ya + BH + 0.10),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.8,
                                shrinkA=0, shrinkB=0,
                                connectionstyle=f"arc3,rad={rad}"), zorder=4)


def base():
    f, ax = fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    node(ax, "x", r"$x = 1$")
    node(ax, "w1", r"$w_1 = 2$")
    node(ax, "m1", "")
    node(ax, "h", r"$h = 2$")
    node(ax, "w2", r"$w_2 = 3$")
    node(ax, "m2", "")
    node(ax, "y", r"$y = 6$")
    for a, b in (("x", "m1"), ("w1", "m1"), ("m1", "h"), ("h", "m2"),
                 ("w2", "m2"), ("m2", "y")):
        edge_arrow(ax, a, b)
    # 수식 상기(고정)
    ax.text((XLIM[0] + XLIM[1]) / 2, -0.85,
            r"$h = w_1 x, \qquad y = w_2 h$", ha="center", va="center",
            fontsize=16, color=MUTED)
    return f, ax


def title(ax, txt, color=INK):
    ax.text((XLIM[0] + XLIM[1]) / 2, 5.6, txt, ha="center", va="center",
            fontsize=19, color=color, fontweight="bold")


def state_forward():
    f, ax = base()
    title(ax, r"forward: $h = w_1 x = 2, \quad y = w_2 h = 6$", PRIMARY)
    save(f, str(OUT / "forward.webp"))


def state_seed():
    f, ax = base()
    grad_tag(ax, "y", r"$\partial y/\partial y = 1$")
    title(ax, "start at the output: its sensitivity to itself is 1", ORANGE)
    save(f, str(OUT / "seed.webp"))


def state_distribute():
    f, ax = base()
    grad_tag(ax, "y", r"$1$")
    back_arrow(ax, "y", "h", rad=-0.18)
    grad_tag(ax, "h", r"$\partial y/\partial h = w_2 = 3$")
    ax.annotate("", xy=(POS["w2"][0] + BW / 2 + 0.65, POS["w2"][1] + BH - 0.1),
                xytext=(POS["y"][0] + BW / 2 - 0.35, POS["y"][1] - 0.05),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.8,
                                shrinkA=0, shrinkB=0,
                                connectionstyle="arc3,rad=0.22"), zorder=4)
    ax.text(POS["w2"][0] + BW / 2, POS["w2"][1] - 0.52,
            r"$\partial y/\partial w_2 = h = 2$", ha="center", va="center",
            fontsize=15, color=ORANGE, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.32", facecolor=ORANGE_FILL,
                      edgecolor=ORANGE, linewidth=1.8))
    title(ax, r"through $y = w_2 h$: sensitivity splits to $w_2$ and $h$",
          ORANGE)
    save(f, str(OUT / "distribute.webp"))


def state_complete():
    f, ax = base()
    grad_tag(ax, "y", r"$1$")
    grad_tag(ax, "h", r"$3$")
    ax.text(POS["w2"][0] + BW / 2, POS["w2"][1] - 0.52, r"$2$", ha="center",
            va="center", fontsize=15, color=ORANGE, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.32", facecolor=ORANGE_FILL,
                      edgecolor=ORANGE, linewidth=1.8))
    back_arrow(ax, "h", "x", rad=-0.18)
    ax.annotate("", xy=(POS["w1"][0] + BW / 2 + 0.62, POS["w1"][1] + BH + 0.05),
                xytext=(POS["h"][0] + BW / 2 - 0.5, POS["h"][1] + 0.05),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.8,
                                shrinkA=0, shrinkB=0,
                                connectionstyle="arc3,rad=0.22"), zorder=4)
    ax.text(POS["w1"][0] + BW / 2 + 0.2, POS["w1"][1] - 0.55,
            r"$\partial y/\partial w_1 = 3 \times x = 3$", ha="center",
            va="center", fontsize=15, color=ORANGE, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.32", facecolor=ORANGE_FILL,
                      edgecolor=ORANGE, linewidth=1.8))
    title(ax, r"chain complete: $\partial y/\partial w_1 = w_2 \cdot x = 3, \quad \partial y/\partial w_2 = 2$",
          ORANGE)
    save(f, str(OUT / "complete.webp"))


if __name__ == "__main__":
    state_forward()
    state_seed()
    state_distribute()
    state_complete()
