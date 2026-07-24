"""V3 RF complexity — tree count / max depth / AUC / synthetic latency comparison.
states: cfg-a (small), cfg-b (large) highlight one config row.
data: fixed RF configs; latency is synthetic, not a benchmark.
run: python model-threshold-review-v3.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v3"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# n_estimators, max_depth, AUC, synthetic p95 latency
ROWS = [("80", "5", "0.914", "18 ms"), ("300", "12", "0.921", "61 ms")]
STATES = {"cfg-a": 0, "cfg-b": 1}


def draw(state):
    f, ax = new_canvas()
    title(ax, "RF complexity vs cost  (seed 42)",
          "a higher AUC can still lose on latency or small-slice performance")
    headers = ["n_estimators", "max_depth", "holdout AUC", "synthetic p95"]
    col_w = [26, 22, 26, 24]; row_h = 9; x0 = 15; y0 = 46
    r = STATES[state]
    grid_table(ax, x0, y0, col_w, row_h, headers, ROWS, hl_rows={r: (PRIMARY, PRIMARY_FILL)}, cell_size=15)
    msg = ("small config: AUC 0.914 at 18 ms synthetic p95" if state == "cfg-a"
           else "larger config gains +0.007 AUC but ~3x synthetic latency: confirm the cost budget")
    text(ax, W / 2, 18, msg, size=13.5, color=MUTED)
    text(ax, W / 2, 12, "latency values are synthetic fixtures, not a real benchmark",
         size=12, color=ORANGE, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["cfg-a", "cfg-b"]:
        draw(s)


if __name__ == "__main__":
    render()
