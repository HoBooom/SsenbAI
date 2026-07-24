"""V3 timeline 9 months -> 3 month gap -> month-12 label.
states: m8 (feature ok), m9 (feature at cutoff ok), m10 (feature crosses boundary = STOP).
data: months 1..12, cutoff 9. run: python problem-contract-v3.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v3"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FEAT_MONTH = {"m8": 8, "m9": 9, "m10": 10}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Observation 9 months  ->  gap 3 months  ->  month-12 label",
          "features live in month 1..9 only; months 10..12 are the planning gap and label window")
    n = 12; cw = 8.6; gap = 0.4; x0 = (W - (n * cw + (n - 1) * gap)) / 2
    y = 36; hh = 10
    xs = []
    for m in range(1, 13):
        x = x0 + (m - 1) * (cw + gap); xs.append(x)
        if m <= 9:
            face, edge = PRIMARY_FILL, PRIMARY
        elif m < 12:
            face, edge = FAINT_FILL, MUTED
        else:
            face, edge = ORANGE_FILL, ORANGE
        box(ax, x, y, cw, hh, face=face, edge=edge, lw=2.4)
        text(ax, x + cw / 2, y + hh / 2, str(m), size=15, weight="bold")
    # band labels
    text(ax, x0 + (9 * cw + 8 * gap) / 2, y + hh + 3.4, "FEATURE band (month 1..9)",
         size=13, color=PRIMARY, weight="bold")
    text(ax, xs[9] + cw + gap, y + hh + 3.4, "GAP", size=13, color=MUTED, weight="bold", ha="left")
    text(ax, xs[11] + cw / 2, y - 3.2, "month_12_churn", size=12, color=ORANGE, weight="bold")
    # cutoff wall after month 9
    xw = xs[8] + cw + gap / 2
    ax.plot([xw, xw], [y - 5, y + hh + 6.5], color=INK, lw=2.6, ls="--", zorder=3)
    text(ax, xw, y + hh + 8.4, "cutoff = month 9", size=13, weight="bold")
    # feature marker
    fm = FEAT_MONTH[state]; fx = xs[fm - 1] + cw / 2
    ok = fm <= 9
    col = PRIMARY if ok else ORANGE
    arrow(ax, fx, y - 9, fx, y - 1.5, color=col, lw=3.0)
    tag = "feature at month %d  ->  PASS" % fm if ok else "feature at month %d crosses cutoff  ->  STOP (leakage)" % fm
    text(ax, W / 2, 16, tag, size=15, color=col, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["m8", "m9", "m10"]:
        draw(s)


if __name__ == "__main__":
    render()
