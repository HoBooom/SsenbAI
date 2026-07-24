"""V5 metric map — which question AUC / calibration / cost each answers.
states: auc, calibration, cost (highlight one vertex of the triangle).
data: same score/label, three metric roles. run: python model-threshold-review-v5.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v5"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VERT = {
    "auc": (64, 52, "AUC", "ranking ability", "not a threshold, not calibration"),
    "calibration": (30, 22, "calibration", "probability quality", "predicted vs observed"),
    "cost": (98, 22, "cost", "action economics", "FP/FN under a threshold"),
}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Metric map  (one metric answers one question)",
          "the same score/label answer different questions; do not swap them")
    pts = {k: (v[0], v[1]) for k, v in VERT.items()}
    order = ["auc", "calibration", "cost"]
    for i in range(3):
        a = pts[order[i]]; b = pts[order[(i + 1) % 3]]
        ax.plot([a[0], b[0]], [a[1], b[1]], color=FAINT, lw=2.0, zorder=1)
    for k, (x, y, name, role, note) in VERT.items():
        active = (k == state)
        edge, face = (PRIMARY, PRIMARY_FILL) if active else (MUTED, CANVAS)
        box(ax, x - 15, y - 6, 30, 12, face=face, edge=edge, lw=(3.2 if active else 2.2), r=1.4)
        text(ax, x, y + 2.6, name, size=14, weight="bold", color=(PRIMARY if active else INK))
        text(ax, x, y - 2.4, role, size=11, color=MUTED)
    note = VERT[state][4]
    text(ax, W / 2, 12, "%s answers: %s  (%s)" % (VERT[state][2], VERT[state][3], note),
         size=13.5, color=PRIMARY, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["auc", "calibration", "cost"]:
        draw(s)


if __name__ == "__main__":
    render()
