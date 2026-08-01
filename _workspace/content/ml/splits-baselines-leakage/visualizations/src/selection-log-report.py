#!/usr/bin/env python3
"""selection-log-report — pick C on validation, open test ONCE (splits-baselines-leakage).

Teaches the order of operations: read validation scores for candidate C values,
FIX the best C, and only THEN open the sealed test box a single time. The
padlock stays shut until C is chosen.

Numbers (measured this venv, WDBC dev split seed=42, StandardScaler on train):
  val: C=0.01 -> 0.939, C=0.1 -> 0.974, C=1.0 -> 0.991 ; best C=1.0 ; test=0.982.

States: evaluating / selected / report. DESIGN.md: angular, high-contrast.
Padlock drawn from rectangles (locked/open text label).
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
Fixed 16x9 canvas across states.
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "selection-log-report"

ROWS = [("C=0.01", L("검증=0.939", "val=0.939")),
        ("C=0.1", L("검증=0.974", "val=0.974")),
        ("C=1.0", L("검증=0.991", "val=0.991"))]
BEST = 2  # index of best row (C=1.0)
ROW_Y = [5.7, 4.4, 3.1]
ROW_X0, ROW_W, ROW_H = 1.2, 6.6, 1.05


def padlock(ax, cx, cy, open_):
    """angular padlock from rectangles. open_ -> shackle lifted, primary fill."""
    body_w, body_h = 2.2, 1.7
    bx, by = cx - body_w / 2, cy - body_h / 2
    ec = PRIMARY if open_ else INK
    fc = PRIMARY_FILL if open_ else FAINT
    # shackle (inverted-U from 3 rectangles)
    leg_h = 1.15
    top_y = by + body_h
    lift = 0.0
    # left leg
    ax.add_patch(Rectangle((bx + 0.35, top_y - 0.15), 0.28, leg_h,
                           facecolor=CANVAS, edgecolor=ec, linewidth=2.6,
                           zorder=3, joinstyle="miter"))
    # top bar
    ax.add_patch(Rectangle((bx + 0.35, top_y + leg_h - 0.15), 1.5, 0.28,
                           facecolor=CANVAS, edgecolor=ec, linewidth=2.6,
                           zorder=3, joinstyle="miter"))
    # right leg: attached (closed) or lifted/detached (open)
    if open_:
        rx = bx + 0.35 + 1.5 - 0.28
        ax.add_patch(Rectangle((rx, top_y + 0.45), 0.28, leg_h - 0.6,
                               facecolor=CANVAS, edgecolor=ec, linewidth=2.6,
                               zorder=3, joinstyle="miter"))
    else:
        rx = bx + 0.35 + 1.5 - 0.28
        ax.add_patch(Rectangle((rx, top_y - 0.15), 0.28, leg_h,
                               facecolor=CANVAS, edgecolor=ec, linewidth=2.6,
                               zorder=3, joinstyle="miter"))
    # body
    ax.add_patch(Rectangle((bx, by), body_w, body_h, facecolor=fc, edgecolor=ec,
                           linewidth=3.0, zorder=4, joinstyle="miter"))
    # keyhole (square + slot, angular)
    ax.add_patch(Rectangle((cx - 0.16, by + body_h * 0.52), 0.32, 0.32,
                           facecolor=CANVAS, edgecolor=ec, linewidth=2.2,
                           zorder=5, joinstyle="miter"))
    ax.add_patch(Rectangle((cx - 0.09, by + 0.3), 0.18, body_h * 0.28,
                           facecolor=CANVAS, edgecolor=ec, linewidth=2.2,
                           zorder=5, joinstyle="miter"))
    ax.text(cx, by - 0.42, L("열림", "OPEN") if open_ else L("잠김", "LOCK"),
            ha="center", va="center",
            fontsize=17, color=ec, fontweight="bold", zorder=5)


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    # titles
    ax.text(4.5, 8.3, L("검증 기록", "VALIDATION LOG"), ha="center", va="center",
            fontsize=22, color=INK, fontweight="bold")
    ax.text(12.2, 8.3, L("테스트 상자", "TEST BOX"), ha="center", va="center",
            fontsize=22, color=INK, fontweight="bold")

    # ---- validation log rows ----
    selected = state in ("selected", "report")
    for i, (c, v) in enumerate(ROWS):
        y = ROW_Y[i]
        hot = selected and i == BEST
        ec = PRIMARY if hot else INK
        fc = PRIMARY_FILL if hot else CANVAS
        lw = 3.0 if hot else 2.4
        ax.add_patch(Rectangle((ROW_X0, y - ROW_H / 2), ROW_W, ROW_H,
                               facecolor=fc, edgecolor=ec, linewidth=lw,
                               zorder=2, joinstyle="miter"))
        tc = PRIMARY if hot else INK
        ax.text(ROW_X0 + 0.5, y, c, ha="left", va="center", fontsize=21,
                color=tc, fontweight="bold", zorder=3)
        ax.text(ROW_X0 + ROW_W - 0.5, y, v, ha="right", va="center",
                fontsize=21, color=tc, fontweight="bold", zorder=3)
        if hot:
            ax.text(ROW_X0 + ROW_W + 0.35, y, L("선택됨", "selected"), ha="left",
                    va="center", fontsize=15, color=PRIMARY, fontweight="bold",
                    zorder=3)

    # step caption under log
    if state == "evaluating":
        cap = L("1단계: 검증 점수 읽기", "step 1: read $val$ scores")
    elif state == "selected":
        cap = L("2단계: 최적값 확정  $C=1.0$", "step 2: fix best  $C=1.0$")
    else:
        cap = L("3단계: 테스트 한 번만 열기", "step 3: open $test$ once")
    ax.text(4.5, 1.9, cap, ha="center",
            va="center", fontsize=16.5, color=MUTED, fontweight="bold")

    # ---- test box + padlock ----
    tb_x, tb_y, tb_w, tb_h = 9.7, 3.4, 5.3, 3.4
    open_ = state == "report"
    box_ec = PRIMARY if open_ else INK
    box_fc = PRIMARY_FILL if open_ else CANVAS
    ax.add_patch(Rectangle((tb_x, tb_y), tb_w, tb_h, facecolor=box_fc,
                           edgecolor=box_ec, linewidth=3.2, zorder=1,
                           joinstyle="miter"))
    padlock(ax, tb_x + tb_w / 2, tb_y + tb_h * 0.70, open_)

    if open_:
        ax.text(tb_x + tb_w / 2, tb_y + 0.45, L("[ 테스트 = 0.982 ]", "[ test = 0.982 ]"),
                ha="center",
                va="center", fontsize=22, color=PRIMARY, fontweight="bold",
                zorder=6)
    else:
        ax.text(tb_x + tb_w / 2, tb_y + 0.45, L("[ 테스트: 잠김 ]", "[ test: locked ]"),
                ha="center",
                va="center", fontsize=21, color=MUTED, fontweight="bold",
                zorder=6)

    if open_:
        ax.text(12.35, 1.9, L("한 번만 보고", r"$reported$ $once$"), ha="center",
                va="center", fontsize=16.5, color=PRIMARY, fontweight="bold")
    else:
        ax.text(12.35, 1.9, L(r"$C$가 확정되면 열립니다", r"opens after $C$ is fixed"),
                ha="center",
                va="center", fontsize=15.5, color=MUTED, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["evaluating", "selected", "report"]:
        render(s)
