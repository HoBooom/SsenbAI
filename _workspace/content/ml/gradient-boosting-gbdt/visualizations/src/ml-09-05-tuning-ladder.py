#!/usr/bin/env python3
"""V9-5-4 tuning hypothesis ladder.

5 rungs (bottom->top): data-contract, tree-complexity, sampling/regularization,
rate/round, serving-gate. Evidence column + rollback arrow. States choose which
rung + metric to investigate: overfit, latency, underfit. No CJK inside frame.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-05-tuning-ladder"

# rung index 1..5 bottom-up: (name, evidence metric)
RUNGS = [
    (1, "1 data-contract", "split / leak / schema"),
    (2, "2 tree-complexity", "train-val gap"),
    (3, "3 sampling / regularization", "fold variance"),
    (4, "4 rate / round", "val curve, tree count"),
    (5, "5 serving-gate", "p95 latency, bytes"),
]

RY0 = 12.0
DY = 8.4
RH = 6.6
RAIL_L, RAIL_R = 9.0, 13.0
NX0, NX1 = 15.0, 74.0
EX0, EX1 = 80.0, 118.0

# per state: primary rung (orange), secondary rung (blue)
STATE = {
    "overfit":  (3, 2),
    "latency":  (5, None),
    "underfit": (2, 4),
}


def ry(i):
    return RY0 + (i - 1) * DY


def render(state):
    f, ax = new_fig()
    primary, secondary = STATE[state]
    title(ax, "Tuning ladder: one hypothesis per rung",
          sub="fix contract first, climb up; roll back if a change regresses")

    # ladder rails
    hairline(ax, RAIL_L, ry(1) - 2.0, RAIL_L, ry(5) + RH + 2.0, color=INK, lw=2.6)
    hairline(ax, RAIL_R, ry(1) - 2.0, RAIL_R, ry(5) + RH + 2.0, color=INK, lw=2.6)

    # evidence column header
    text(ax, (EX0 + EX1) / 2, ry(5) + RH + 4.0, "evidence", size=13, color=MUTED,
         weight="normal")

    for (i, name, ev) in RUNGS:
        y = ry(i)
        is_p = (i == primary)
        is_s = (secondary is not None and i == secondary)
        # rail rung connector
        hairline(ax, RAIL_L, y + RH / 2, RAIL_R, y + RH / 2, color=FAINT, lw=2.0)
        if is_p:
            face, edge, tc = ORANGE_FILL, ORANGE, ORANGE
        elif is_s:
            face, edge, tc = PRIMARY_FILL, PRIMARY, PRIMARY
        else:
            face, edge, tc = CANVAS, FAINT, MUTED
        box(ax, NX0, y, NX1 - NX0, RH, face=face, edge=edge,
            lw=3.2 if (is_p or is_s) else 2.0)
        text(ax, NX0 + 2.5, y + RH / 2, name, size=15,
             color=INK if (is_p or is_s) else MUTED, ha="left")
        # evidence cell
        active = is_p or is_s
        box(ax, EX0, y, EX1 - EX0, RH, face=face if active else CANVAS,
            edge=edge if active else FAINT, lw=2.6 if active else 1.6)
        text(ax, (EX0 + EX1) / 2, y + RH / 2, ev, size=11,
             color=tc if active else MUTED, weight="bold" if active else "normal")
        if is_p:
            badge(ax, NX1 + 3.4, y + RH / 2, "investigate", face=ORANGE, size=11,
                  pad_w=13.0)

    # rollback arrow (structural, all states) — climb up vs roll back down
    arrow(ax, 121.0, ry(5) + RH, 121.0, ry(1), color=MUTED, lw=2.4, dashed=True)
    ax.text(125.0, (ry(1) + ry(5)) / 2 + RH / 2, "rollback on regress", rotation=90,
            ha="center", va="center", fontsize=11, color=MUTED, zorder=5)

    if state == "overfit":
        caption(ax, "Overfit: work rungs 2-3; cutting learning_rate alone just grows tree count/cost")
    elif state == "latency":
        caption(ax, "Latency: serving-gate rung 5 — p95 and model bytes decide deployability")
    else:  # underfit
        caption(ax, "Underfit: raise capacity at rungs 2 & 4 (depth, more rounds / higher rate)")

    save(f, VIZ, state)


if __name__ == "__main__":
    for st in ["overfit", "latency", "underfit"]:
        render(st)
