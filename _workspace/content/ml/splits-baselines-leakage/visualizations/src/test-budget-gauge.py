#!/usr/bin/env python3
"""test-budget-gauge — 'test budget' 4-state frames (splits-baselines-leakage).

Teaches: checking the test set consumes a one-shot budget. Once you VIEW the
score and then CHANGE a feature, the number can no longer serve as a clean
final report. A battery-style gauge counts the budget down 1 -> 0 -> -1(over),
warning flags accumulate.

States: stage-1 / stage-2 / stage-3 / stage-4.
DESIGN.md: angular (miter) rectangles, high-contrast INK borders, ASCII/mathtext
only (NO Hangul in any plotted label), signal never carried by color alone
(numeric readouts + "!" boxes + "OVER" text).

Canvas: 16 x 9 data units in an axes filling the full 1280x720 figure, so every
state shares fixed xlim/ylim and never resizes. Run:
  .venv/bin/python test-budget-gauge.py  -> ../frames/test-budget-gauge/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "test-budget-gauge"

# 4 timeline stops
STOP_X = [2.0, 6.0, 10.0, 14.0]
STOP_Y = 6.7
STOP_TITLE = ["START", "VIEW #1", "CHANGE", "VIEW #2"]
STOP_SUB = [r"$test$ sealed", "read score", "a feature", "read score"]

# per-state config
STATES = {
    "stage-1": dict(active=0, budget="1 / 1", gauge=1.0, over=False,
                    head="BUDGET  1 / 1", note=r"$test$ sealed",
                    warns=[]),
    "stage-2": dict(active=1, budget="0 / 1", gauge=0.0, over=False,
                    head="VIEW test #1", note="score seen",
                    warns=["score seen"]),
    "stage-3": dict(active=2, budget="0 / 1", gauge=0.0, over=False,
                    head="CHANGE feature", note="test now used for tuning",
                    warns=["score seen", "test now used for tuning",
                           "not a clean final score"]),
    "stage-4": dict(active=3, budget="-1 / 1", gauge=-1.0, over=True,
                    head="VIEW test #2", note="over budget",
                    warns=["score seen", "test used for tuning",
                           "cannot report as final"]),
}


def warn_box(ax, x, y, text, strong=False):
    """[!] icon + label, drawn angular. strong -> ORANGE."""
    ec = ORANGE if strong else MUTED
    fc = ORANGE_FILL if strong else CANVAS
    ax.add_patch(Rectangle((x, y - 0.28), 0.56, 0.56, facecolor=fc, edgecolor=ec,
                           linewidth=2.4, zorder=4, joinstyle="miter"))
    ax.text(x + 0.28, y, "!", ha="center", va="center", fontsize=20,
            color=ec, fontweight="bold", zorder=5)
    ax.text(x + 0.85, y, text, ha="left", va="center", fontsize=16.5,
            color=INK if strong else MUTED, fontweight="bold", zorder=5)


def render(state):
    cfg = STATES[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    # ---- title ----
    ax.text(8.0, 8.45, "TEST BUDGET  =  one shot", ha="center", va="center",
            fontsize=24, color=INK, fontweight="bold")

    # ---- timeline baseline ----
    ax.plot([STOP_X[0], STOP_X[-1]], [STOP_Y, STOP_Y], color=FAINT,
            linewidth=3.0, zorder=1, solid_capstyle="butt")
    # progress up to active stop
    ax.plot([STOP_X[0], STOP_X[cfg["active"]]], [STOP_Y, STOP_Y],
            color=PRIMARY, linewidth=3.0, zorder=1, solid_capstyle="butt")

    for i, x in enumerate(STOP_X):
        active = i == cfg["active"]
        done = i <= cfg["active"]
        if active:
            ec, fc, tc = PRIMARY, PRIMARY_FILL, PRIMARY
        elif done:
            ec, fc, tc = PRIMARY, CANVAS, PRIMARY
        else:
            ec, fc, tc = FAINT, CANVAS, MUTED
        ax.add_patch(Rectangle((x - 0.32, STOP_Y - 0.32), 0.64, 0.64,
                               facecolor=fc, edgecolor=ec, linewidth=2.8,
                               zorder=3, joinstyle="miter"))
        ax.text(x, STOP_Y, str(i + 1), ha="center", va="center", fontsize=19,
                color=tc, fontweight="bold", zorder=4)
        ax.text(x, STOP_Y - 0.78, STOP_TITLE[i], ha="center", va="top",
                fontsize=16, color=INK if done else MUTED, fontweight="bold")
        # STOP_SUB intentionally not plotted (kept in source as scenario doc)

    # ---- battery gauge ----
    bx, by, bw, bh = 4.6, 3.5, 6.8, 1.15
    # nub
    ax.add_patch(Rectangle((bx + bw, by + bh * 0.28), 0.28, bh * 0.44,
                           facecolor=INK, edgecolor=INK, linewidth=1.0,
                           zorder=2, joinstyle="miter"))
    # outline
    ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=CANVAS, edgecolor=INK,
                           linewidth=3.0, zorder=3, joinstyle="miter"))
    # fill
    pad = 0.14
    inx, iny, inw, inh = bx + pad, by + pad, bw - 2 * pad, bh - 2 * pad
    if cfg["gauge"] >= 1.0:
        ax.add_patch(Rectangle((inx, iny), inw, inh, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.4, zorder=3,
                               joinstyle="miter"))
    elif cfg["over"]:
        ax.add_patch(Rectangle((inx, iny), inw, inh, facecolor=ORANGE_FILL,
                               edgecolor=ORANGE, linewidth=2.4, zorder=3,
                               joinstyle="miter", hatch="//"))
        ax.text(bx + bw / 2, by + bh / 2, "OVER", ha="center", va="center",
                fontsize=22, color=ORANGE, fontweight="bold", zorder=4)
    else:  # empty
        ax.text(bx + bw / 2, by + bh / 2, "empty", ha="center", va="center",
                fontsize=17, color=MUTED, fontweight="bold", zorder=4)

    # readout above battery
    head_color = ORANGE if cfg["over"] else (PRIMARY if cfg["gauge"] >= 1 else INK)
    ax.text(8.0, 5.35, cfg["head"], ha="center", va="center", fontsize=20,
            color=head_color, fontweight="bold")
    # numeric budget under battery
    ax.text(8.0, 2.95, "budget " + cfg["budget"], ha="center", va="center",
            fontsize=18, color=head_color, fontweight="bold")

    # ---- warning stack ----
    wy = [2.15, 1.5, 0.85]
    for k, w in enumerate(cfg["warns"]):
        strong = (k == len(cfg["warns"]) - 1) and (state in ("stage-3", "stage-4"))
        warn_box(ax, 4.6, wy[k], w, strong=strong)

    if not cfg["warns"]:
        ax.text(8.0, 1.5, r"clean: $test$ untouched", ha="center", va="center",
                fontsize=16.5, color=MUTED, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["stage-1", "stage-2", "stage-3", "stage-4"]:
        render(s)
