#!/usr/bin/env python3
"""V9-1-5 learning rate x tree count is one contract (bound_section residual-boosting).

x = tree count, y = cumulative correction. Three fixed staircase paths reach the
same target band via C(n) = 1 - (1-eta)^n for eta = 0.50 / 0.25 / 0.10.
Fixed: start, target line (0.9), serving budget line (n=12). States highlight one path.
Deterministic closed form (no benchmark/timing). ASCII/mathtext only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-01-lr-tree-contract"
STATES = ["eta-large", "eta-mid", "eta-small"]

ETAS = [("eta-large", 0.50, 4, "fits"),
        ("eta-mid", 0.25, 9, "fits"),
        ("eta-small", 0.10, 22, "over budget")]
NMAX = 24
BUDGET = 12
TARGET_C = 0.9


def X(n):
    return 24.0 + n * (92.0 / NMAX)


def Y(c):
    return 16.0 + c * 40.0


def path_color(active):
    return PRIMARY if active else FAINT


def draw(state):
    fig, ax = new_fig()
    title(ax, "Learning rate x tree count is a single contract",
          sub=r"same target correction, very different tree budgets")

    # ---- axes ----
    hairline(ax, X(0), Y(0), X(NMAX), Y(0), color=INK, lw=2.0)
    hairline(ax, X(0), Y(0), X(0), Y(1.02), color=INK, lw=2.0)
    for n in range(0, NMAX + 1, 4):
        hairline(ax, X(n), Y(0) - 1.4, X(n), Y(0), color=INK, lw=1.4)
        text(ax, X(n), Y(0) - 3.4, str(n), size=12, color=MUTED, weight="normal")
    for c in (0.0, 0.5, 1.0):
        text(ax, X(0) - 2.0, Y(c), "%.1f" % c, size=12, color=MUTED, ha="right", weight="normal")
    text(ax, X(NMAX) / 2 + 12, Y(0) - 7.0, "tree count $n$", size=14, color=INK)
    text(ax, X(0) - 8.5, Y(0.5) + 14, "cumulative", size=13, color=INK)
    text(ax, X(0) - 8.5, Y(0.5) + 10, "correction", size=13, color=INK)

    # ---- fixed target line ----
    hairline(ax, X(0), Y(TARGET_C), X(NMAX), Y(TARGET_C), color=ORANGE, lw=1.8, dashed=True)
    text(ax, X(1), Y(TARGET_C) + 2.4, "target ~ 0.9", size=13, color=ORANGE, ha="left")

    # ---- fixed serving budget ----
    hairline(ax, X(BUDGET), Y(0), X(BUDGET), Y(1.02), color=MUTED, lw=2.0, dashed=True)
    text(ax, X(BUDGET) + 1.0, Y(1.0) + 1.5, "serving budget", size=12, color=MUTED, ha="left")

    active_idx = [s[0] for s in ETAS].index(state)

    # ---- staircase paths (draw inactive first, active on top) ----
    nn = np.arange(0, NMAX + 1)
    order = [i for i in range(3) if i != active_idx] + [active_idx]
    for i in order:
        _, eta, reach, _ = ETAS[i]
        c = 1.0 - (1.0 - eta) ** nn
        act = (i == active_idx)
        ax.plot(X(nn), Y(c), drawstyle="steps-post",
                color=path_color(act), lw=3.2 if act else 1.8, zorder=(5 if act else 2))

    # ---- annotate active reach point ----
    _, eta, reach, fit = ETAS[active_idx]
    cr = 1.0 - (1.0 - eta) ** reach
    ax.add_patch(Circle((X(reach), Y(cr)), 1.6, facecolor=ORANGE, edgecolor=INK, lw=1.4, zorder=6))
    over = reach > BUDGET
    text(ax, X(reach), Y(cr) - 4.2 if not over else Y(cr) + 3.2,
         "n = %d" % reach, size=14, color=ORANGE)

    # ---- legend table ----
    lx, ly = 74.0, 30.0
    box(ax, lx, ly - 12.5, 50, 15.0, face=CANVAS, edge=FAINT, lw=1.8)
    text(ax, lx + 2.5, ly, r"$\eta$      trees   serving", size=12, color=MUTED, ha="left", weight="normal")
    for j, (_, e, reach, fit) in enumerate(ETAS):
        yy = ly - 3.6 - j * 3.4
        act = (j == active_idx)
        col = ORANGE if act else INK
        text(ax, lx + 2.5, yy, "%.2f   ~%2d    %s" % (e, reach, fit),
             size=12, color=col, ha="left", weight="bold" if act else "normal", mono=True)

    caption(ax, r"Same endpoint, different cost: small $\eta$ needs far more trees and can exceed the serving budget")
    save(fig, VIZ, state)


for s in STATES:
    draw(s)
