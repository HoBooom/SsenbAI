"""V7 split wall — customer groups must not cross the train/holdout wall.
states: group-split (no overlap), row-split (same customer both sides, X).
data: customer groups g1..g4 in time order. run: python data-room-audit-v7.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v7"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def draw(state):
    f, ax = new_canvas()
    group = (state == "group-split")
    title(ax, "Split wall  (entity + time boundary)",
          "keep a customer's snapshots on one side; changing the seed does not fix grouping")
    # wall
    wx = 64
    ax.plot([wx, wx], [20, 52], color=INK, lw=3.0, zorder=3)
    text(ax, 34, 54, "TRAIN", size=16, color=PRIMARY, weight="bold")
    text(ax, 94, 54, "HOLDOUT", size=16, color=ORANGE, weight="bold")
    # train customers
    train = ["c1", "c2", "c3"]
    hold = ["c4", "c5"] if group else ["c4", "c1"]
    for i, c in enumerate(train):
        box(ax, 18 + i * 14, 34, 12, 8, face=PRIMARY_FILL, edge=PRIMARY, lw=2.4, r=1.2)
        text(ax, 24 + i * 14, 38, c, size=14, weight="bold")
    for i, c in enumerate(hold):
        overlap = (c in train)
        edge, face = (ORANGE, ORANGE_FILL) if overlap else (MUTED, CANVAS)
        box(ax, 74 + i * 14, 34, 12, 8, face=face, edge=edge, lw=(3.2 if overlap else 2.4), r=1.2)
        text(ax, 80 + i * 14, 38, c, size=14, weight="bold")
        if overlap:
            arrow(ax, 24, 44, 80 + i * 14, 44, color=ORANGE, lw=2.4, style="<|-|>", ls="--")
            text(ax, wx, 47, "X", size=20, color=ORANGE, weight="bold")
    if group:
        text(ax, W / 2, 24, "group split: overlap count = 0  ->  PASS", size=15, color=PRIMARY, weight="bold")
    else:
        text(ax, W / 2, 24, "c1 appears in train AND holdout: overlap count = 1  ->  HOLD",
             size=15, color=ORANGE, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["group-split", "row-split"]:
        draw(s)


if __name__ == "__main__":
    render()
