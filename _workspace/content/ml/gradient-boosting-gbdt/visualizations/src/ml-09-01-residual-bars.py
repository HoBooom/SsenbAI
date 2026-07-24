#!/usr/bin/env python3
"""V9-1-3 Residual bars: a tree outputs a correction, not the target value.

4 rows on a shared value axis. Numbers verbatim from Flow 05 / practice 1:
  target=[3,5,8,10], base=6.5, residual=[-3.5,-1.5,1.5,3.5],
  updated=[5.5,5.5,7.5,7.5], eta=0.4, MSE 7.25 -> 3.25.
States target-base / residual / updated.
Negatives = blue outline; positives = orange pattern + sign. ASCII/mathtext only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-01-residual-bars"
STATES = ["target-base", "residual", "updated"]

TARGET = [3.0, 5.0, 8.0, 10.0]
BASE = 6.5
RESID = [-3.5, -1.5, 1.5, 3.5]
UPDATED = [5.5, 5.5, 7.5, 7.5]

CX = [28.0, 52.0, 76.0, 100.0]
BW = 13.0
Y0 = 12.0            # value 0 baseline (plot y)
SCALE = 4.0          # plot units per value unit


def vy(v):
    return Y0 + v * SCALE


def axis(ax):
    hairline(ax, 16, Y0, 112, Y0, color=INK, lw=2.0)           # value-0 axis
    for v in (0, BASE, 10):
        hairline(ax, 14, vy(v), 16, vy(v), color=INK, lw=1.6)
        text(ax, 11.5, vy(v), ("%g" % v), size=12, color=MUTED, ha="right", weight="normal")
    for i, cx in enumerate(CX):
        text(ax, cx, Y0 - 3.2, "row%d" % (i + 1), size=12, color=MUTED, weight="normal")


def baseline(ax):
    hairline(ax, 16, vy(BASE), 112, vy(BASE), color=ORANGE, lw=1.8, dashed=True)
    text(ax, 16, vy(BASE) + 2.6, "base = 6.5", size=13, color=ORANGE, ha="left")


def bar(ax, cx, y_lo, y_hi, face, edge, lw=2.6, hatch=None):
    r = Rectangle((cx - BW / 2, y_lo), BW, y_hi - y_lo, facecolor=face,
                  edgecolor=edge, linewidth=lw, joinstyle="miter", zorder=3)
    if hatch:
        r.set_hatch(hatch)
    ax.add_patch(r)


def draw(state):
    fig, ax = new_fig()

    if state == "target-base":
        title(ax, "Targets and the initial prediction",
              sub=r"$F_0 =$ mean $= 6.5$")
        axis(ax)
        for cx, t in zip(CX, TARGET):
            bar(ax, cx, Y0, vy(t), FAINT_FILL, INK, lw=2.4)
            text(ax, cx, vy(t) + 2.4, "%g" % t, size=14)
        baseline(ax)
        caption(ax, "Every row starts from the same flat prediction 6.5")

    elif state == "residual":
        title(ax, "Residual = what the weak tree is asked to learn",
              sub=r"$r_i = y_i - F_0$")
        axis(ax)
        baseline(ax)
        b = vy(BASE)
        for cx, t, r in zip(CX, TARGET, RESID):
            if r < 0:      # negative -> blue outline
                bar(ax, cx, vy(t), b, CANVAS, PRIMARY, lw=3.0)
                text(ax, cx, vy(t) - 2.6, "%.1f" % r, size=14, color=PRIMARY)
            else:          # positive -> orange pattern + sign
                bar(ax, cx, b, vy(t), ORANGE_FILL, ORANGE, lw=3.0, hatch="///")
                text(ax, cx, vy(t) + 2.6, "+%.1f" % r, size=14, color=ORANGE)
        caption(ax, "Blue outline = negative residual,  orange pattern = positive residual")

    else:  # updated
        title(ax, "Shrunk update moves each prediction partway",
              sub=r"$F_1 = F_0 + \eta\, h,\ \ \eta = 0.4$")
        axis(ax)
        for cx, t in zip(CX, TARGET):        # target as faint outline behind
            bar(ax, cx, Y0, vy(t), CANVAS, FAINT, lw=2.0)
            text(ax, cx, vy(t) + 2.4, "%g" % t, size=12, color=MUTED, weight="normal")
        for cx, u in zip(CX, UPDATED):
            bar(ax, cx, Y0, vy(u), PRIMARY_FILL, PRIMARY, lw=3.0)
            text(ax, cx, vy(u) - 3.0, "%g" % u, size=13, color=PRIMARY)
        baseline(ax)
        caption(ax, "Errors are not all zero, but the sum of squares drops: MSE 7.25 -> 3.25")

    save(fig, VIZ, state)


for s in STATES:
    draw(s)
