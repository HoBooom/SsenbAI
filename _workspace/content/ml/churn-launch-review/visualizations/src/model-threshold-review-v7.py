"""V7 threshold economics — TP/FP/FN/actions/synthetic cost per threshold.
states: t03, t05, t07 (highlight one threshold row). lowest cost row keeps green.
data: measured practice 2 (FP unit 3, FN unit 12). run: python model-threshold-review-v7.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v7"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# threshold, TP, FP, FN, actions, cost  (measured; FP unit 3, FN unit 12)
TAB = [
    ("0.3", "2", "2", "1", "4", "18"),
    ("0.5", "2", "1", "1", "3", "15"),
    ("0.7", "1", "1", "2", "2", "27"),
]
LOWEST = 1  # 0.5 -> cost 15
STATE_ROW = {"t03": 0, "t05": 1, "t07": 2}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Threshold economics  (FP unit = 3,  FN unit = 12)",
          "pick a threshold under the synthetic cost and the daily action capacity")
    headers = ["threshold", "TP", "FP", "FN", "actions", "synthetic cost"]
    col_w = [22, 12, 12, 12, 18, 28]; row_h = 8; x0 = 12; y0 = 50
    rows = []
    for i, r in enumerate(TAB):
        cost_col = (r[5], (GREEN if i == LOWEST else INK), "bold")
        rows.append([r[0], r[1], r[2], r[3], r[4], cost_col])
    hl = {STATE_ROW[state]: (PRIMARY, PRIMARY_FILL)}
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_rows=hl, cell_size=15)
    text(ax, x0 + sum(col_w) + 2, y0 - row_h * (LOWEST + 2) + row_h / 2,
         "<- lowest cost", size=13, color=GREEN, weight="bold", ha="left")
    text(ax, W / 2, 14, "fixture minimum is 0.5 (cost 15); a complaint limit or capacity may still force another threshold",
         size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["t03", "t05", "t07"]:
        draw(s)


if __name__ == "__main__":
    render()
