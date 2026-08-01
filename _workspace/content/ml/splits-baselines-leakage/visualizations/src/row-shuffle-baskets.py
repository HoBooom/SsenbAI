#!/usr/bin/env python3
"""row-shuffle-baskets — random split places rows independently, ratio not guaranteed (3 states).

States: seed-10 / seed-0 / seed-3.
Fixture: y = [0]*16 + [1]*4, idx = arange(20). For each SEED:
    train_test_split(idx, test_size=0.25, random_state=SEED)   # NO stratify
Measured (venv sklearn) — test always 5 rows, train 15:
  seed-10: test ids [3,5,6,7,10]  test pos = 0  (train pos 4)
  seed-0 : test ids [1,8,10,18,19] test pos = 2 (train pos 2)
  seed-3 : test ids [1,2,4,14,17] test pos = 1 (train pos 3)
Row label: idx >= 16 -> class 1 (positive). Card blue-fill for class 1, faint for class 0.
Two baskets TRAIN (15) and TEST (5); cards placed by measured split. "test pos = N" prominent,
ORANGE when 0. 1280x720 px.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
Run: .venv/bin/python row-shuffle-baskets.py -> ../frames/row-shuffle-baskets/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"; FAINT_FILL = "#F7F6F3"

OUT = Path(__file__).resolve().parent.parent / "frames" / "row-shuffle-baskets"

Y = np.array([0] * 16 + [1] * 4)  # class label per row index
TEST_IDS = {"seed-10": [3, 5, 6, 7, 10],
            "seed-0": [1, 8, 10, 18, 19],
            "seed-3": [1, 2, 4, 14, 17]}


def card(ax, cx, cy, label, s=0.86):
    """Square row card. Blue fill for class 1, faint fill for class 0."""
    if label == 1:
        face, edge, tcol, lw = PRIMARY_FILL, PRIMARY, PRIMARY, 2.8
    else:
        face, edge, tcol, lw = FAINT_FILL, INK, INK, 2.4
    ax.add_patch(Rectangle((cx - s / 2, cy - s / 2), s, s, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=3, joinstyle="miter"))
    ax.text(cx, cy, str(label), ha="center", va="center", fontsize=20,
            color=tcol, fontweight="bold", zorder=4)


def basket(ax, x0, y0, w, h, title, edge):
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor=CANVAS, edgecolor=edge,
                           linewidth=3.0, zorder=1, joinstyle="miter"))
    ax.text(x0 + w / 2, y0 + h + 0.28, title, ha="center", va="bottom",
            fontsize=19, color=edge, fontweight="bold")


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")

    test = TEST_IDS[state]
    train = [i for i in range(20) if i not in test]
    test_pos = int(sum(Y[i] for i in test))
    train_pos = int(sum(Y[i] for i in train))

    # header
    ax.text(8.0, 8.45, rf"$seed={state.split('-')[1]}$", ha="center", va="center",
            fontsize=26, color=INK, fontweight="bold")
    ax.text(8.0, 7.75, L(r"무작위 분할, $test\_size=0.25$  (계층화 없음)",
                         r"random split, $test\_size=0.25$  (no stratify)"),
            ha="center", va="center", fontsize=15, color=MUTED)

    # TRAIN basket: 5 cols x 3 rows (15 cards)
    tx0, ty0, tw, th = 0.9, 1.4, 8.1, 5.3
    basket(ax, tx0, ty0, tw, th, L("학습(train) (15)", "TRAIN (15)"), INK)
    step = 1.45
    gx0 = tx0 + 0.95; gy_top = ty0 + th - 1.0
    for k, idx in enumerate(train):
        r, c = divmod(k, 5)
        card(ax, gx0 + c * step, gy_top - r * (step + 0.05), int(Y[idx]))

    # TEST basket: 1 col x 5 rows (5 cards)
    ex0, ey0, ew, eh = 10.6, 1.4, 4.5, 5.3
    basket(ax, ex0, ey0, ew, eh, L("테스트(test) (5)", "TEST (5)"), PRIMARY)
    ecx = ex0 + ew / 2
    ecy_top = ey0 + eh - 0.72
    for k, idx in enumerate(test):
        card(ax, ecx, ecy_top - k * 1.02, int(Y[idx]))

    # prominent test-pos readout
    pos_col = ORANGE if test_pos == 0 else PRIMARY
    ax.text(12.85, 0.75, L("테스트 양성 = %d", "test pos = %d") % test_pos,
            ha="center", va="center",
            fontsize=24, color=pos_col, fontweight="bold")
    ax.text(4.95, 0.75, L("학습 양성 = %d", "train pos = %d") % train_pos,
            ha="center", va="center",
            fontsize=18, color=MUTED, fontweight="bold")

    # legend
    ax.add_patch(Rectangle((0.95, 0.5), 0.5, 0.5, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.4, joinstyle="miter"))
    ax.text(1.6, 0.75, L("= 클래스 1 (양성)", "= class 1 (positive)"), ha="left",
            va="center", fontsize=13, color=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp  test_pos={test_pos}")


if __name__ == "__main__":
    for s in ["seed-10", "seed-0", "seed-3"]:
        render(s)
