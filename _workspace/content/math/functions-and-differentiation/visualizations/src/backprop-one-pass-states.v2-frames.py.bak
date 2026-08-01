#!/usr/bin/env python3
"""backprop-one-pass-states — 층 스택에서 저장값·국소 미분·전체 gradient 동시 완성 3상태.

본문 3.7 "왜 역전파가 딥러닝의 심장인가": 역전파를 "파라미터마다 따로 미는 절차"로
오해하는 지점 해소 — 순전파 한 번에 중간값을 저장하고, 역방향 한 번에 국소 미분을
곱하며, 그 한 번으로 모든 파라미터 gradient가 동시에 채워진다.
상태:
  forward-save : 순전파(PRIMARY 위쪽 화살표) + 각 층 옆에 저장되는 중간값 h1~h3
  local-mult   : 역전파(ORANGE 아래쪽 화살표) — 뒤에서 온 민감도 x 국소 미분,
                 저장된 h를 재사용
  all-grads    : 한 번의 역방향 통과가 끝나면 dL/dw1, dL/dw2, dL/dw3 이 동시에 채워짐
3상태 공통 캔버스(동일 xlim/ylim). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/backprop-one-pass-states.py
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
                      PRIMARY_FILL, fig)


def save(f, path):
    """고정 캔버스 저장(1280x720) — 상태 간 크기 흔들림 방지(bbox tight 미사용)."""
    f.savefig(path, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", path.split("/")[-1])

OUT = (Path(__file__).resolve().parent.parent / "frames"
       / "backprop-one-pass-states")
OUT.mkdir(parents=True, exist_ok=True)

BW, BH = 2.5, 0.85
CX = 4.6                    # 스택 중심 x
STACK = [                   # 아래 -> 위
    ("x", r"$x$", 0.0),
    ("l1", r"layer 1 $(w_1)$", 1.35),
    ("l2", r"layer 2 $(w_2)$", 2.70),
    ("l3", r"layer 3 $(w_3)$", 4.05),
    ("loss", r"loss $L$", 5.40),
]
SY = {k: y for k, _, y in STACK}
XLIM = (-1.6, 12.0)
YLIM = (-1.0, 7.4)


def base():
    f, ax = fig()
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    for k, lab, y in STACK:
        w = BW if k.startswith("l") else 1.7
        x = CX - w / 2
        face = "#ffffff"
        ax.add_patch(Rectangle((x, y), w, BH, facecolor=face, edgecolor=INK,
                               linewidth=2.4, zorder=2, joinstyle="miter"))
        ax.text(CX, y + BH / 2, lab, ha="center", va="center", fontsize=15,
                color=INK, fontweight="bold", zorder=3)
    return f, ax


def up_arrows(ax, color=PRIMARY, lw=3.0):
    for a, b in zip(STACK[:-1], STACK[1:]):
        ax.annotate("", xy=(CX - 0.55, SY[b[0]] - 0.03),
                    xytext=(CX - 0.55, SY[a[0]] + BH + 0.03),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                    shrinkA=0, shrinkB=0), zorder=4)


def down_arrows(ax, color=ORANGE, lw=3.0):
    for a, b in zip(STACK[:-1], STACK[1:]):
        ax.annotate("", xy=(CX + 0.55, SY[a[0]] + BH + 0.03),
                    xytext=(CX + 0.55, SY[b[0]] - 0.03),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                    shrinkA=0, shrinkB=0), zorder=4)


def cache_boxes(ax, on):
    """왼쪽 저장값 박스 h1~h3."""
    for i, k in enumerate(("l1", "l2", "l3"), start=1):
        y = SY[k]
        face = PRIMARY_FILL if on else "#ffffff"
        edge = PRIMARY if on else FAINT
        tcol = PRIMARY if on else FAINT
        ax.add_patch(Rectangle((0.55, y), 1.35, BH, facecolor=face,
                               edgecolor=edge, linewidth=2.2, zorder=2,
                               joinstyle="miter"))
        ax.text(0.55 + 0.675, y + BH / 2, rf"$h_{i}$", ha="center",
                va="center", fontsize=15, color=tcol, fontweight="bold",
                zorder=3)
        ax.plot([1.9, CX - BW / 2], [y + BH / 2, y + BH / 2], color=edge,
                lw=1.6, ls=(0, (4, 3)), zorder=1)
    ax.text(1.225, SY["l3"] + BH + 0.5, "saved values", ha="center",
            fontsize=13, color=PRIMARY if on else MUTED, fontweight="bold")


def grad_boxes(ax, on, mults=False):
    """오른쪽 gradient 박스 dL/dw1~3. mults=True면 하단에 곱셈 규칙 캡션."""
    for i, k in enumerate(("l1", "l2", "l3"), start=1):
        y = SY[k]
        face = ORANGE_FILL if on else "#ffffff"
        edge = ORANGE if on else FAINT
        tcol = ORANGE if on else FAINT
        ax.add_patch(Rectangle((7.3, y), 2.1, BH, facecolor=face,
                               edgecolor=edge, linewidth=2.2, zorder=2,
                               joinstyle="miter"))
        ax.text(7.3 + 1.05, y + BH / 2, rf"$\partial L/\partial w_{i}$",
                ha="center", va="center", fontsize=15, color=tcol,
                fontweight="bold", zorder=3)
        ax.plot([CX + BW / 2, 7.3], [y + BH / 2, y + BH / 2], color=edge,
                lw=1.6, ls=(0, (4, 3)), zorder=1)
    if mults:
        ax.text((XLIM[0] + XLIM[1]) / 2, -0.62,
                r"each $\partial L/\partial w_i$ = (grad from above) $\times$ local grad — reusing the saved $h_i$",
                ha="center", va="center", fontsize=14, color=MUTED)
    ax.text(8.35, SY["l3"] + BH + 0.5, "parameter gradients", ha="center",
            fontsize=13, color=ORANGE if on else MUTED, fontweight="bold")


def title(ax, txt, color=INK):
    ax.text((XLIM[0] + XLIM[1]) / 2, 7.0, txt, ha="center", va="center",
            fontsize=18, color=color, fontweight="bold")


def state_forward_save():
    f, ax = base()
    up_arrows(ax)
    cache_boxes(ax, on=True)
    grad_boxes(ax, on=False)
    title(ax, r"forward once: compute the loss, SAVE $h_1, h_2, h_3$ on the way",
          PRIMARY)
    save(f, str(OUT / "forward-save.webp"))


def state_local_mult():
    f, ax = base()
    up_arrows(ax, color=FAINT, lw=2.0)
    cache_boxes(ax, on=True)
    down_arrows(ax)
    grad_boxes(ax, on=False, mults=True)
    title(ax, r"backward once: multiply local gradients, reusing the saved values",
          ORANGE)
    save(f, str(OUT / "local-mult.webp"))


def state_all_grads():
    f, ax = base()
    up_arrows(ax, color=FAINT, lw=2.0)
    cache_boxes(ax, on=False)
    down_arrows(ax)
    grad_boxes(ax, on=True)
    title(ax, r"after ONE backward pass, every $\partial L/\partial w_i$ is filled — together",
          ORANGE)
    save(f, str(OUT / "all-grads.webp"))


if __name__ == "__main__":
    state_forward_save()
    state_local_mult()
    state_all_grads()
