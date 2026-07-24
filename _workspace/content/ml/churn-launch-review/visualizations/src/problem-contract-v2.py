"""V2 prediction unit card — row unit = customer_id x cutoff_month.
states: unit (rows), overlap (same customer in train AND holdout = leakage).
data: 4 customers, 2 cutoffs (fixed). run: python problem-contract-v2.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ROWS = [  # customer_id, cutoff_month, split
    ("c1", "6", "train"),
    ("c1", "9", "holdout"),
    ("c2", "6", "train"),
    ("c3", "9", "holdout"),
    ("c4", "6", "train"),
    ("c4", "9", "train"),
]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Prediction unit card",
          "one row = customer_id x cutoff_month  (fix the unit before feature or label)")
    headers = ["customer_id", "cutoff_month", "split"]
    col_w = [26, 26, 26]; row_h = 6.4; x0 = 14; y0 = 57
    hl_rows = {}
    if state == "overlap":
        hl_rows = {0: (ORANGE, ORANGE_FILL), 1: (ORANGE, ORANGE_FILL)}
    grid_table(ax, x0, y0, col_w, row_h, headers, ROWS, hl_rows=hl_rows, cell_size=14)
    if state == "overlap":
        yl = y0 - row_h * 2 - row_h / 2
        arrow(ax, x0 - 2, yl, x0 - 2, yl - row_h, color=ORANGE, lw=2.6, style="<|-|>")
        text(ax, W / 2, 7.5, "same customer c1 sits in train AND holdout  ->  leakage: HOLD until ID grouping",
             size=14, color=ORANGE, weight="bold")
    else:
        text(ax, W / 2, 7.5, "a plain customer row is not the unit: family lines and repeat snapshots need group split",
             size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["unit", "overlap"]:
        draw(s)


if __name__ == "__main__":
    render()
