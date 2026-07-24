#!/usr/bin/env python3
"""forward-backward-flow-states — 값의 흐름(순전파) vs gradient의 흐름(역전파) 2상태.

본문 3.7 "신경망 학습에서 진짜 알고 싶은 값": 값의 흐름과 gradient의 흐름이 서로
반대 방향이라는 혼동 해소.
상태:
  forward  : x -> layer1 -> layer2 -> y^ -> L 로 값이 왼쪽에서 오른쪽으로 (PRIMARY)
  backward : L 에서 출발한 gradient가 오른쪽에서 왼쪽으로 흐르며 각 층의 파라미터
             w2, w1 로 dL/dw2, dL/dw1 이 내려가는 모습 (ORANGE)
2상태 공통 캔버스(동일 xlim/ylim). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/forward-backward-flow-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from vizstyle import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                      PRIMARY_FILL, fig, save)

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "forward-backward-flow-states")
OUT.mkdir(parents=True, exist_ok=True)

BW, BH = 1.85, 1.05
BY = 3.0
NODES = [
    ("x", r"$x$", 0.0),
    ("l1", "layer 1", 2.55),
    ("l2", "layer 2", 5.35),
    ("pred", r"$\hat{y}$", 8.15),
    ("loss", r"$L$", 10.45),
]
BX = {k: x for k, _, x in NODES}
WY = 0.9                     # 파라미터 박스 y

XLIM = (-0.7, 13.1)
YLIM = (-0.5, 6.3)


def base(mode):
    f, ax = fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    for k, lab, x in NODES:
        face = "#ffffff"
        edge, lw = INK, 2.4
        if mode == "backward" and k == "loss":
            face, edge, lw = ORANGE_FILL, ORANGE, 2.8
        w = BW if k in ("l1", "l2") else 1.15
        ax.add_patch(Rectangle((x, BY), w, BH, facecolor=face, edgecolor=edge,
                               linewidth=lw, zorder=2, joinstyle="miter"))
        ax.text(x + w / 2, BY + BH / 2, lab, ha="center", va="center",
                fontsize=17, color=INK, fontweight="bold", zorder=3)
    # 파라미터 박스(층 아래)
    for k, lab in (("l1", r"$w_1$"), ("l2", r"$w_2$")):
        x = BX[k] + BW / 2 - 0.55
        ax.add_patch(Rectangle((x, WY), 1.1, 0.85, facecolor="#ffffff",
                               edgecolor=INK, linewidth=2.2, zorder=2,
                               joinstyle="miter"))
        ax.text(x + 0.55, WY + 0.42, lab, ha="center", va="center",
                fontsize=16, color=INK, fontweight="bold", zorder=3)
        ax.plot([BX[k] + BW / 2, BX[k] + BW / 2], [WY + 0.85, BY],
                color=FAINT, lw=1.8, zorder=1)
    return f, ax


def harrow(ax, x0, x1, y, color, lw=3.0):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                shrinkA=0, shrinkB=0))


def state_forward():
    f, ax = base("forward")
    y = BY + BH / 2
    widths = {"x": 1.15, "l1": BW, "l2": BW, "pred": 1.15, "loss": 1.15}
    keys = [k for k, _, _ in NODES]
    for a, b in zip(keys[:-1], keys[1:]):
        harrow(ax, BX[a] + widths[a] + 0.07, BX[b] - 0.07, y, PRIMARY)
    ax.text((XLIM[0] + XLIM[1]) / 2, 5.55,
            "forward: values flow left  ->  right", ha="center", va="center",
            fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text((XLIM[0] + XLIM[1]) / 2, 4.95,
            "predict, then score the miss with the loss", ha="center",
            va="center", fontsize=13, color=MUTED)
    save(f, str(OUT / "forward.webp"))


def state_backward():
    f, ax = base("backward")
    y = BY + BH / 2 - 0.0
    widths = {"x": 1.15, "l1": BW, "l2": BW, "pred": 1.15, "loss": 1.15}
    keys = [k for k, _, _ in NODES]
    yb = BY - 0.28              # 역방향 화살표는 살짝 아래 줄로
    for a, b in zip(keys[:-1], keys[1:]):
        if a == "x":
            continue            # 입력까지는 굳이 되돌리지 않음(파라미터가 목적지)
        ax.annotate("", xy=(BX[a] + widths[a] - 0.35, y - 0.75),
                    xytext=(BX[b] + 0.35, y - 0.75),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=3.0,
                                    shrinkA=0, shrinkB=0), zorder=4)
    # 파라미터로 내려가는 gradient
    for k, lab in (("l2", r"$\partial L/\partial w_2$"),
                   ("l1", r"$\partial L/\partial w_1$")):
        cx = BX[k] + BW / 2
        ax.annotate("", xy=(cx + 0.72, WY + 0.62), xytext=(cx + 1.35, BY + 0.1),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.8,
                                    shrinkA=0, shrinkB=0), zorder=4)
        ax.text(cx + 1.05, WY - 0.32, lab, ha="center", va="center",
                fontsize=15, color=ORANGE, fontweight="bold")
    ax.text((XLIM[0] + XLIM[1]) / 2, 5.55,
            "backward: gradients flow right  ->  left", ha="center",
            va="center", fontsize=19, color=ORANGE, fontweight="bold")
    ax.text((XLIM[0] + XLIM[1]) / 2, 4.95,
            "not the values — the SENSITIVITY of the loss travels back",
            ha="center", va="center", fontsize=13, color=MUTED)
    save(f, str(OUT / "backward.webp"))


if __name__ == "__main__":
    state_forward()
    state_backward()
