"""V1 lineage graph — source table -> snapshot -> feature row -> label.
states: complete (all edges), broken (missing edge, MISSING dotted).
data: 4 fixed nodes. run: python data-room-audit-v1.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v1"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NODES = [("source table", "billing_raw v3"), ("snapshot", "sha256 a91f.."),
         ("feature row", "customer c2"), ("label", "month_12_churn")]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Row lineage graph",
          "audit follows source -> label, not just file existence; a broken edge means HOLD")
    n = 4; w, h, gap = 24, 15, 8
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 34; xs = []
    for i, (name, sub) in enumerate(NODES):
        x = x0 + i * (w + gap); xs.append(x)
        box(ax, x, y, w, h, face=CANVAS, edge=PRIMARY, lw=2.6, r=1.4)
        text(ax, x + w / 2, y + h - 4, name, size=14, weight="bold")
        text(ax, x + w / 2, y + 4, sub, size=11.5, color=MUTED)
    broken = 1 if state == "broken" else -1  # edge between node1 and node2
    for i in range(1, n):
        if i == broken:
            arrow(ax, xs[i - 1] + w, y + h / 2, xs[i], y + h / 2, color=ORANGE, lw=2.6, ls=":")
            text(ax, (xs[i - 1] + w + xs[i]) / 2, y + h / 2 + 4, "MISSING", size=12,
                 color=ORANGE, weight="bold")
        else:
            arrow(ax, xs[i - 1] + w, y + h / 2, xs[i], y + h / 2, color=INK, lw=2.6)
    msg = ("snapshot -> feature row edge is broken (no query hash): stop, do not read model results"
           if state == "broken" else "every edge carries source owner and query hash: results are traceable")
    text(ax, W / 2, 17, msg, size=14, color=(ORANGE if state == "broken" else MUTED),
         weight="bold" if state == "broken" else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["complete", "broken"]:
        draw(s)


if __name__ == "__main__":
    render()
