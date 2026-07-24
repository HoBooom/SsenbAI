"""V5 leakage calendar — months 1..12, cutoff 9, feature event marker.
states: m8 (ok), m9 (at cutoff, ok), m10 (blocked, STOP).
data: months 1..12, cutoff 9, violation row [c2, m10]. run: python data-room-audit-v5.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v5"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FM = {"m8": 8, "m9": 9, "m10": 10}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Leakage calendar  (cutoff = month 9)",
          "'last 3 months' can hide a month-10 value; check the base month, not the name")
    n = 12; cw = 8.6; gap = 0.4; x0 = (W - (n * cw + (n - 1) * gap)) / 2; y = 38; hh = 10; xs = []
    for m in range(1, 13):
        x = x0 + (m - 1) * (cw + gap); xs.append(x)
        face, edge = (PRIMARY_FILL, PRIMARY) if m <= 9 else (FAINT_FILL, MUTED)
        box(ax, x, y, cw, hh, face=face, edge=edge, lw=2.4)
        text(ax, x + cw / 2, y + hh / 2, str(m), size=15, weight="bold")
    xw = xs[8] + cw + gap / 2
    ax.plot([xw, xw], [y - 6, y + hh + 5], color=INK, lw=2.6, ls="--", zorder=3)
    text(ax, xw, y + hh + 3.4, "cutoff 9", size=13, weight="bold")
    fm = FM[state]; fx = xs[fm - 1] + cw / 2; ok = fm <= 9; col = PRIMARY if ok else ORANGE
    arrow(ax, fx, y - 9, fx, y - 1.5, color=col, lw=3.0)
    text(ax, fx, y - 12, "feature event", size=11.5, color=col, weight="bold")
    if not ok:
        text(ax, W / 2, 20, "violation row: [customer c2, month 10]  ->  time gate HOLD",
             size=15, color=ORANGE, weight="bold")
    else:
        text(ax, W / 2, 20, "feature event at month %d is inside the observation band  ->  PASS" % fm,
             size=15, color=PRIMARY, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["m8", "m9", "m10"]:
        draw(s)


if __name__ == "__main__":
    render()
