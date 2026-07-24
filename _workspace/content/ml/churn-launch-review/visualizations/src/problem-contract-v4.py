"""V4 label decision tree — month-12 business status to explicit label value.
states: contract-end, long-suspend, return, unknown (each highlights one leaf).
data: 4 fixed status events + versioned policy. run: python problem-contract-v4.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v4"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LEAVES = [  # state key, event, label value
    ("contract-end", "contract ended", "churn = 1"),
    ("long-suspend", "long suspension", "churn = 1"),
    ("return", "suspended then returned", "churn = 0"),
    ("unknown", "ambiguous case", "label = unknown"),
]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Label decision tree  (month-12 status, versioned rule)",
          "label = explicit business state at month 12, not 'churned some day'")
    # root
    rx, ry = W / 2 - 16, 50
    box(ax, rx, ry, 32, 8, face=PRIMARY_FILL, edge=PRIMARY, lw=2.6, r=1.4)
    text(ax, rx + 16, ry + 4, "month-12 status?", size=15, weight="bold", color=PRIMARY)
    n = len(LEAVES); w = 26; y = 24
    x0 = (W - (n * w + (n - 1) * 3)) / 2
    for i, (key, ev, lab) in enumerate(LEAVES):
        x = x0 + i * (w + 3)
        active = (key == state)
        edge, face = (ORANGE, ORANGE_FILL) if active else (MUTED, CANVAS)
        lw = 3.2 if active else 2.0
        arrow(ax, rx + 16, ry, x + w / 2, y + 12, color=(ORANGE if active else FAINT),
              lw=(2.8 if active else 1.8))
        box(ax, x, y, w, 12, face=face, edge=edge, lw=lw, r=1.2)
        text(ax, x + w / 2, y + 8.6, ev, size=12.5, weight="bold")
        tcol = ORANGE if "unknown" in lab else INK
        text(ax, x + w / 2, y + 3.4, lab, size=13, weight="bold", color=tcol)
        if key == "unknown":
            text(ax, x + w / 2, y - 3, "?", size=20, color=MUTED, weight="bold")
    text(ax, W / 2, 12, "same event maps to a different label by policy; forcing unknown to negative warps cost and calibration",
         size=12.5, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s, _, _ in LEAVES:
        draw(s)


if __name__ == "__main__":
    render()
