"""V3 score drift panel — baseline vs current score histogram + missing-rate.
states: baseline (mean 0.31), current (mean 0.52, missing-rate up).
data: fixed histogram bins, same axis. run: python incident-response-v3.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v3"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BINS = ["0.0", "0.2", "0.4", "0.6", "0.8"]
BASELINE = [30, 34, 20, 10, 6]   # mean ~0.31
CURRENT = [8, 16, 26, 30, 20]    # mean ~0.52
MISS = {"baseline": "0.02", "current": "0.11"}
MEAN = {"baseline": "0.31", "current": "0.52"}


def draw(state):
    f, ax = new_canvas()
    data = BASELINE if state == "baseline" else CURRENT
    col = PRIMARY if state == "baseline" else ORANGE
    title(ax, "Score drift panel  (same bins, same axis)",
          "a score shift can be input drift, pipeline skew, or real change: investigate first")
    x0 = 16; bw = 14; gap = 4; ybase = 20; hmax = 30
    mx = 34
    for i, (b, v) in enumerate(zip(BINS, data)):
        x = x0 + i * (bw + gap)
        hh = v / mx * hmax
        box(ax, x, ybase, bw, hh, face=(PRIMARY_FILL if state == "baseline" else ORANGE_FILL),
            edge=col, lw=2.2)
        text(ax, x + bw / 2, ybase - 3, b, size=11.5, color=MUTED)
        text(ax, x + bw / 2, ybase + hh + 2, str(v), size=11.5, weight="bold")
    # side card
    cx = 100
    box(ax, cx, 30, 22, 18, face=CANVAS, edge=col, lw=2.4, r=1.4)
    text(ax, cx + 11, 44, "score mean", size=12, ha="center")
    text(ax, cx + 11, 39, MEAN[state], size=17, weight="bold", color=col, ha="center")
    text(ax, cx + 11, 35, "missing-rate", size=11, ha="center")
    text(ax, cx + 11, 32, MISS[state], size=13, weight="bold", ha="center")
    msg = ("current mean 0.52 does NOT confirm more churn; check missing-rate and schema first"
           if state == "current" else "baseline distribution: score mean 0.31")
    text(ax, W / 2, 13, msg, size=13, color=(ORANGE if state == "current" else MUTED),
         weight="bold" if state == "current" else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["baseline", "current"]:
        draw(s)


if __name__ == "__main__":
    render()
