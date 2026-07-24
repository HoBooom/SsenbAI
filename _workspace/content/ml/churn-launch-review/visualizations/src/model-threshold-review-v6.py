"""V6 slice matrix — tenure/plan slices x support/recall/calibration.
states: matrix (full), low-n (highlight small-support slice).
data: synthetic tenure/plan slice matrix. run: python model-threshold-review-v6.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v6"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# slice, support, recall, calibration
ROWS = [
    ("tenure < 6", "20", "0.41", "ok"),
    ("tenure >= 6", "160", "0.72", "ok"),
    ("plan A", "120", "0.70", "ok"),
    ("plan C", "12", "0.33", "watch"),
]
LOWN = {0, 3}  # small support rows


def draw(state):
    f, ax = new_canvas()
    lown = (state == "low-n")
    title(ax, "Slice matrix  (find failures under the average)",
          "show support next to the metric so small samples are read with caution")
    headers = ["slice", "support", "recall", "calibration"]
    col_w = [30, 22, 20, 24]; row_h = 7; x0 = 15; y0 = 54
    rows = []; hl = {}
    for i, (s, sup, rec, cal) in enumerate(ROWS):
        small = i in LOWN
        sup_cell = (sup + ("  LOW N" if small else ""), (ORANGE if small else INK), "bold" if small else "normal")
        rows.append([(s, INK, "bold"), sup_cell, rec, cal])
        if lown and small:
            hl[i] = (ORANGE, ORANGE_FILL)
    grid_table(ax, x0, y0, col_w, row_h, headers, rows, hl_rows=hl, cell_size=13, align="left")
    msg = ("low-support slices (tenure<6, plan C) can swing: check interval and business impact first"
           if lown else "each slice shows support beside recall and calibration")
    text(ax, W / 2, 12, msg, size=13, color=(ORANGE if lown else MUTED),
         weight="bold" if lown else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["matrix", "low-n"]:
        draw(s)


if __name__ == "__main__":
    render()
