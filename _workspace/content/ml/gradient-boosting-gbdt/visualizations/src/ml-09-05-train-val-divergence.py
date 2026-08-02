#!/usr/bin/env python3
"""V9-5-1 train.validation loss divergence — round axis, train vs val curves.

Fixed validation trace = [.681,.642,.615,.604,.603,.605,.607], patience=2,
min_delta=0.0005 -> best round=5, stop round=7. Train curve stays below val and
keeps dropping. States: best-round, stop-round. Fixed layout across states.
Frames 1280x720. No CJK inside frame — ASCII + mathtext only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-05-train-val-divergence"

ROUNDS = [1, 2, 3, 4, 5, 6, 7]
VAL = [0.681, 0.642, 0.615, 0.604, 0.603, 0.605, 0.607]
TRAIN = [0.640, 0.590, 0.545, 0.512, 0.486, 0.466, 0.449]
BEST_R = 5
STOP_R = 7

# plot region in the 128x72 canvas
PX0, PX1 = 22.0, 112.0
PY0, PY1 = 16.0, 50.0
LMIN, LMAX = 0.43, 0.69


def xmap(r):
    return PX0 + (r - ROUNDS[0]) / (ROUNDS[-1] - ROUNDS[0]) * (PX1 - PX0)


def ymap(v):
    return PY0 + (v - LMIN) / (LMAX - LMIN) * (PY1 - PY0)


def render(state):
    f, ax = new_fig()
    title(ax, "Train keeps dropping, validation turns back",
          sub="round axis  |  early stopping: patience=2, min_delta=0.0005")

    # plot frame + faint horizontal grid
    box(ax, PX0, PY0, PX1 - PX0, PY1 - PY0, face=CANVAS, edge=INK, lw=2.4, z=1)
    for gv in [0.48, 0.54, 0.60, 0.66]:
        gy = ymap(gv)
        hairline(ax, PX0, gy, PX1, gy, color=FAINT, lw=1.2)
        text(ax, PX0 - 2.2, gy, f"{gv:.2f}", size=12, color=MUTED, ha="right",
             weight="normal")
    # x ticks (round numbers)
    for r in ROUNDS:
        text(ax, xmap(r), PY0 - 2.6, str(r), size=13, color=MUTED, weight="normal")
    text(ax, (PX0 + PX1) / 2, PY0 - 6.4, "boosting round", size=14, color=MUTED,
         weight="normal")
    text(ax, PX0 - 6.6, (PY0 + PY1) / 2, "loss", size=14, color=MUTED,
         weight="normal", ha="center", va="center")

    # patience window (rounds 6-7, structural in both states)
    shade_x0, shade_x1 = xmap(BEST_R), xmap(STOP_R)
    box(ax, shade_x0, PY0, shade_x1 - shade_x0, PY1 - PY0, face=ORANGE_FILL,
        edge=ORANGE_FILL, lw=0, z=1, alpha=0.5)

    # curves
    tx = [xmap(r) for r in ROUNDS]
    ax.plot(tx, [ymap(v) for v in TRAIN], color=MUTED, lw=2.4, ls=(0, (5, 3)),
            marker="s", ms=7, mfc=CANVAS, mec=MUTED, mew=2.0, zorder=3)
    ax.plot(tx, [ymap(v) for v in VAL], color=PRIMARY, lw=2.8, marker="o", ms=8,
            mfc=CANVAS, mec=PRIMARY, mew=2.2, zorder=4)

    # best round marker (round 5)
    bx, by = xmap(BEST_R), ymap(VAL[BEST_R - 1])
    ax.plot([bx], [by], marker="o", ms=13, mfc=ORANGE, mec=INK, mew=1.8, zorder=6)
    hairline(ax, bx, PY0, bx, by, color=ORANGE, lw=1.6, dashed=True)
    # stop line (round 7)
    sx = xmap(STOP_R)
    hairline(ax, sx, PY0, sx, PY1, color=ORANGE, lw=2.0, dashed=True)

    # legend (drawn marker samples + ASCII labels) — above plot, left side
    ax.plot([24, 28], [55.5, 55.5], color=PRIMARY, lw=2.8, marker="o",
            ms=8, mfc=CANVAS, mec=PRIMARY, mew=2.2, zorder=5)
    text(ax, 30, 55.5, "val", size=13, color=PRIMARY, ha="left")
    ax.plot([46, 50], [55.5, 55.5], color=MUTED, lw=2.4, ls=(0, (5, 3)),
            marker="s", ms=7, mfc=CANVAS, mec=MUTED, mew=2.0, zorder=5)
    text(ax, 52, 55.5, "train", size=13, color=MUTED, ha="left")

    if state == "best-round":
        badge(ax, 62.0, 45.5, "best r=5", face=ORANGE, pad_w=20.0)
        text(ax, 62.0, 41.0, "val 0.603", size=13, color=ORANGE)
        text(ax, sx + 1.2, PY1 - 2.0, "patience window", size=12, color=ORANGE,
             ha="left", weight="normal")
        caption(ax, "Round 5 is the lowest validation loss = best model to keep")
    else:  # stop-round
        badge(ax, sx, PY1 + 3.4, "STOP r=7", face=ORANGE, pad_w=20.0)
        text(ax, bx, by + 5.4, "best r=5", size=13, color=ORANGE)
        text(ax, 95.9, 45.5, "6: stale=1", size=11, color=INK, weight="normal")
        text(ax, 95.9, 41.5, "7: stale=2", size=11, color=INK, weight="normal")
        caption(ax, "Rounds 6 & 7 do not improve -> stale hits patience=2 -> stop at 7")

    save(f, VIZ, state)


if __name__ == "__main__":
    for st in ["best-round", "stop-round"]:
        render(st)
