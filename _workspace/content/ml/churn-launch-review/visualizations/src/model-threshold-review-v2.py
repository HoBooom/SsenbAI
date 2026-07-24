"""V2 Logistic evidence — three panels: coefficients, calibration bins, holdout support.
states: coef, calibration, support (highlight one panel).
data: fixed synthetic layout (not real Iranian Churn coefficients).
run: python model-threshold-review-v2.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COEF = [("f_usage", "-0.42"), ("f_tenure", "-0.31"), ("f_complaints", "+0.55")]
CALIB = [("0.0-0.3", "0.11 / 0.10"), ("0.3-0.6", "0.44 / 0.47"), ("0.6-1.0", "0.78 / 0.75")]
SUPPORT = [("positives", "50"), ("negatives", "130"), ("total", "180")]


def panel(ax, x, head, rows, sub, active):
    w, h = 34, 30; y = 22
    edge, face = (PRIMARY, PRIMARY_FILL) if active else (MUTED, CANVAS)
    box(ax, x, y, w, h, face=CANVAS, edge=edge, lw=(3.2 if active else 2.2), r=1.4)
    text(ax, x + w / 2, y + h - 4, head, size=13.5, color=edge, weight="bold")
    for i, (k, v) in enumerate(rows):
        yy = y + h - 11 - i * 5.4
        text(ax, x + 3, yy, k, size=12, ha="left")
        text(ax, x + w - 3, yy, v, size=12, ha="right", weight="bold")
    text(ax, x + w / 2, y + 3, sub, size=10.5, color=MUTED)


def draw(state):
    f, ax = new_canvas()
    title(ax, "Logistic evidence  (interpretable linear baseline)",
          "read coefficients as correlational score contribution, not causal effect")
    panel(ax, 8, "coefficients", COEF, "sign + value", state == "coef")
    panel(ax, 47, "calibration bins", CALIB, "pred / observed", state == "calibration")
    panel(ax, 86, "holdout support", SUPPORT, "sample counts", state == "support")
    msg = {"coef": "coefficients show direction and size, but interactions can cap performance",
           "calibration": "predicted vs observed per bin checks probability quality, not ranking",
           "support": "support counts warn about small-sample variability in each slice"}[state]
    text(ax, W / 2, 14, msg, size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["coef", "calibration", "support"]:
        draw(s)


if __name__ == "__main__":
    render()
