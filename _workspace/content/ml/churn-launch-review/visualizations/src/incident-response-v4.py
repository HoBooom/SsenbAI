"""V4 delayed-label lane — week 1..4 predictions with label arrived vs pending.
states: labeled (weeks 1-2 mature), pending (weeks 3-4 highlighted PENDING).
data: measured practice (labels_arrived [1,1,0,0]). run: python incident-response-v4.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "incident-response-v4"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

WEEKS = [(1, 30, 1), (2, 34, 1), (3, 50, 0), (4, 55, 0)]  # week, predicted_positive, arrived


def draw(state):
    f, ax = new_canvas()
    focus_pending = (state == "pending")
    title(ax, "Delayed-label lane  (churn label arrives at month 12)",
          "do not fill a pending week with 0; only recompute mature cohorts")
    x0 = 16; w = 24; gap = 4; y = 32; h = 16
    for i, (wk, pred, arr) in enumerate(WEEKS):
        x = x0 + i * (w + gap)
        pending = (arr == 0)
        edge = ORANGE if (pending and focus_pending) else (MUTED if pending else PRIMARY)
        face = ORANGE_FILL if (pending and focus_pending) else CANVAS
        box(ax, x, y, w, h, face=face, edge=edge, lw=(3.0 if (pending and focus_pending) else 2.4), r=1.4)
        text(ax, x + w / 2, y + h - 4, "week %d" % wk, size=13.5, weight="bold")
        text(ax, x + w / 2, y + h - 10, "pred+ = %d" % pred, size=12, color=MUTED)
        if pending:
            box(ax, x + w / 2 - 12, y + 2, 24, 5, face=FAINT_FILL if not focus_pending else ORANGE_FILL,
                edge=(ORANGE if focus_pending else MUTED), lw=1.8, r=1.0)
            text(ax, x + w / 2, y + 4.5, "PENDING", size=12, color=(ORANGE if focus_pending else MUTED),
                 weight="bold")
        else:
            box(ax, x + w / 2 - 12, y + 2, 24, 5, face=GREEN_FILL, edge=GREEN, lw=1.8, r=1.0)
            text(ax, x + w / 2, y + 4.5, "LABEL ARRIVED", size=11, color=GREEN, weight="bold")
    msg = ("weeks 3-4 are pending: exclude them from metric recompute, keep product effect undecided"
           if focus_pending else "weeks 1-2 labels arrived: only these mature cohorts are recomputed")
    text(ax, W / 2, 16, msg, size=13, color=(ORANGE if focus_pending else MUTED),
         weight="bold" if focus_pending else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["labeled", "pending"]:
        draw(s)


if __name__ == "__main__":
    render()
