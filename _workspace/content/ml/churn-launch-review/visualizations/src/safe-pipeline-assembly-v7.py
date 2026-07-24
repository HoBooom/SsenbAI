"""V7 single-row replay — one request must yield the same 4-column tensor as batch.
states: batch (4 rows -> (4,4)), single (1 row -> (1,4)).
data: golden request usage=25, plan=D -> [0.229,0,0,0]. run: python safe-pipeline-assembly-v7.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v7"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def draw(state):
    f, ax = new_canvas()
    single = (state == "single")
    title(ax, "Single-row replay",
          "one request must produce the same 4 columns as a batch, no per-request re-fit")
    stages = ["request", "impute+scale", "one-hot", "tensor"]
    shapes = ["(1, 2)" if single else "(4, 2)", "(1, 1)" if single else "(4, 1)",
              "(1, 3)" if single else "(4, 3)", "(1, 4)" if single else "(4, 4)"]
    n = 4; w, gap = 24, 6; x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 36; h = 12; xs = []
    for i, (st, sh) in enumerate(zip(stages, shapes)):
        x = x0 + i * (w + gap); xs.append(x)
        box(ax, x, y, w, h, face=(PRIMARY_FILL if i == 3 else CANVAS), edge=PRIMARY, lw=2.4, r=1.4)
        text(ax, x + w / 2, y + h - 3.6, st, size=12.5, weight="bold")
        text(ax, x + w / 2, y + 3.4, sh, size=13, color=MUTED, weight="bold")
        if i > 0:
            arrow(ax, xs[i - 1] + w, y + h / 2, x, y + h / 2, color=INK, lw=2.4)
    if single:
        text(ax, W / 2, 24, "golden request usage=25, plan=D  ->  [0.229, 0.0, 0.0, 0.0]",
             size=13.5, weight="bold")
        text(ax, W / 2, 18, "single row keeps the same 4 columns as batch  ->  PASS",
             size=14, color=PRIMARY, weight="bold")
    else:
        text(ax, W / 2, 20, "batch replay: 4 rows flow through the fitted preprocess to a (4,4) matrix",
             size=13.5, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["batch", "single"]:
        draw(s)


if __name__ == "__main__":
    render()
