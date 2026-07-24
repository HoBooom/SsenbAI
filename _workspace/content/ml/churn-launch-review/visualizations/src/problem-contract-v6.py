"""V6 threshold cost curve — FP/FN/actions/synthetic cost per threshold.
states: t03, t05, t07 (highlight one threshold row). lowest cost row keeps bold border.
data: score/label/FP=2/FN=10 fixture (same as practice 2). run: python problem-contract-v6.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v6"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# threshold, FP, FN, actions, cost  (FP unit 2, FN unit 10; measured in practice cell)
TAB = [
    ("0.3", "1", "0", "3", "2"),
    ("0.5", "1", "1", "2", "12"),
    ("0.7", "0", "1", "1", "10"),
]
LOWEST = 0
STATE_ROW = {"t03": 0, "t05": 1, "t07": 2}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Threshold cost curve  (FP unit = 2,  FN unit = 10)",
          "threshold turns score into a contact action; compare FP/FN cost, not accuracy")
    headers = ["threshold", "FP", "FN", "actions", "synthetic cost"]
    col_w = [24, 14, 14, 18, 28]; row_h = 8.0; x0 = 15; y0 = 50
    rows = []
    for i, r in enumerate(TAB):
        cell = list(r)
        cost_col = (cell[4], (GREEN if i == LOWEST else INK), "bold")
        rows.append([cell[0], cell[1], cell[2], cell[3], cost_col])
    hl = {}
    r = STATE_ROW[state]
    hl[r] = (PRIMARY, PRIMARY_FILL)
    if r != LOWEST:
        # keep lowest highlighted lightly via cell border
        pass
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_rows=hl, cell_size=15)
    # mark lowest cost
    text(ax, x0 + sum(col_w) + 2, y0 - row_h * (LOWEST + 2) + row_h / 2,
         "<- lowest cost", size=13, color=GREEN, weight="bold", ha="left")
    text(ax, W / 2, 13, "highest accuracy and lowest cost need not be the same threshold; do not copy fixture cost to real policy",
         size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["t03", "t05", "t07"]:
        draw(s)


if __name__ == "__main__":
    render()
