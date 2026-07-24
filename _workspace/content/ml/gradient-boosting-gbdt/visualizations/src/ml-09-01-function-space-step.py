#!/usr/bin/env python3
"""V9-1-2 A small step in function space (bound_section residual-boosting).

Loss contour (concentric ellipses) around the target F*. Start F0 fixed.
Each boosting round adds eta*h_m: a step from the current point toward F*.
States eta-1.0 / 0.4 / 0.1: step length + landing change; contours & target fixed.
All coordinates hardcoded (no random). ASCII/mathtext only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-01-function-space-step"
STATES = ["eta-1.0", "eta-0.4", "eta-0.1"]
ETA = {"eta-1.0": 1.0, "eta-0.4": 0.4, "eta-0.1": 0.1}

TARGET = (64.0, 34.0)          # F* (loss minimum)
F0 = (30.0, 20.0)              # fixed start


def contours(ax):
    th = np.linspace(0, 2 * np.pi, 180)
    for k in (1.0, 0.72, 0.46, 0.22):
        rx, ry = 40.0 * k, 22.0 * k
        ax.plot(TARGET[0] + rx * np.cos(th), TARGET[1] + ry * np.sin(th),
                color=FAINT, lw=1.5, zorder=1)


def dot(ax, x, y, color, r=1.4, z=5):
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor=INK, lw=1.4, zorder=z))


def steps(eta):
    """Return successive points F0,F1,F2,... each h aims from current point to F*."""
    pts = [F0]
    cur = np.array(F0, dtype=float)
    tgt = np.array(TARGET, dtype=float)
    n = {1.0: 1, 0.4: 3, 0.1: 3}[eta]
    for _ in range(n):
        cur = cur + eta * (tgt - cur)
        pts.append(tuple(cur))
    return pts


def draw(state):
    fig, ax = new_fig()
    eta = ETA[state]
    title(ax, "One boosting round = a small step in function space",
          sub=r"$F_m = F_{m-1} + \eta\, h_m$")

    contours(ax)
    # target marker (fixed)
    ax.plot([TARGET[0]], [TARGET[1]], marker="*", markersize=20,
            color=INK, zorder=6)
    text(ax, TARGET[0] + 6.5, TARGET[1] + 1.5, "$F^*$", size=17)

    pts = steps(eta)
    # draw the step vectors
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        arrow(ax, x1, y1, x2, y2, color=PRIMARY, lw=3.0)
    # first step vector label = eta*h_m
    (x1, y1), (x2, y2) = pts[0], pts[1]
    text(ax, (x1 + x2) / 2 - 2, (y1 + y2) / 2 + 3.0, r"$\eta\, h_m$",
         size=16, color=PRIMARY)

    # points F0,F1,F2...
    dot(ax, F0[0], F0[1], ORANGE)
    text(ax, F0[0] - 4.5, F0[1] - 2.5, "$F_0$", size=16, color=ORANGE)
    for i in range(1, len(pts)):
        dot(ax, pts[i][0], pts[i][1], PRIMARY)
        lab = "$F_%d$" % i if i <= 2 else "$F_%d$" % i
        text(ax, pts[i][0] + 3.8, pts[i][1] - 3.0, lab, size=14, color=PRIMARY)

    # eta badge + rounds note
    badge(ax, 105, 55, r"$\eta = %.1f$" % eta, face=PRIMARY)
    rounds_txt = {1.0: "1 big step lands on $F^*$",
                  0.4: "shorter steps: more rounds",
                  0.1: "tiny steps: many rounds"}[eta]
    text(ax, 105, 49, rounds_txt, size=13, color=MUTED, weight="normal")

    caption(ax, r"Smaller $\eta$ = a shorter, safer step that reduces over-correction but needs more rounds")
    save(fig, VIZ, state)


for s in STATES:
    draw(s)
