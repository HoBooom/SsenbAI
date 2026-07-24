"""V1 request translation chain — product goal to delayed outcome.
states: chain (complete), shortcut (goal->outcome bypass = score != churn reduction).
data: fixed 6-node chain (goal, unit, cutoff, score, action, outcome). run: python problem-contract-v1.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v1"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NODES = [
    ("1", "product_goal", "owner PM"),
    ("2", "prediction_unit", "customer x cutoff"),
    ("3", "cutoff", "month 9"),
    ("4", "score", "model output"),
    ("5", "action", "contact policy"),
    ("6", "delayed_outcome", "retention (later)"),
]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Request translation chain",
          "product goal -> prediction unit -> cutoff -> score -> action -> delayed outcome")
    n = len(NODES); w, h, gap = 17.0, 15.0, 2.0
    x0 = (W - (n * w + (n - 1) * gap)) / 2
    y = 34
    xs = []
    for i, (num, name, sub) in enumerate(NODES):
        x = x0 + i * (w + gap); xs.append(x)
        face = PRIMARY_FILL if name == "score" else CANVAS
        box(ax, x, y, w, h, face=face, edge=PRIMARY, lw=2.6, r=1.4)
        text(ax, x + w / 2, y + h - 3.4, num, size=14, color=PRIMARY, weight="bold")
        text(ax, x + w / 2, y + h / 2, name, size=13, weight="bold")
        text(ax, x + w / 2, y + 3.0, sub, size=10.5, color=MUTED)
        if i > 0:
            arrow(ax, xs[i - 1] + w, y + h / 2, x, y + h / 2, color=INK, lw=2.6)
    if state == "shortcut":
        yb = y + h + 6
        arrow(ax, xs[0] + w / 2, y + h, xs[0] + w / 2, yb, color=ORANGE, lw=2.6, ls="--")
        arrow(ax, xs[0] + w / 2, yb, xs[5] + w / 2, yb, color=ORANGE, lw=2.6, ls="--")
        arrow(ax, xs[5] + w / 2, yb, xs[5] + w / 2, y + h, color=ORANGE, lw=2.6, ls="--")
        text(ax, W / 2, yb + 2.6, "score  !=  churn reduction   (STOP: needs action + control + delay)",
             size=14, color=ORANGE, weight="bold")
    else:
        text(ax, W / 2, 20, "every link is explicit and reproducible under the 9->gap->12 time contract",
             size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["chain", "shortcut"]:
        draw(s)


if __name__ == "__main__":
    render()
