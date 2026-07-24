"""V3 unseen category — plan D goes to all-zero over existing one-hot columns, not error.
states: seen-A (plan A -> [1,0,0]), unseen-D (plan D -> [0,0,0], fixed shape).
data: train categories A/B/C from practice replay. run: python safe-pipeline-assembly-v3.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v3"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VEC = {"seen-A": ("plan = A", [1, 0, 0]), "unseen-D": ("plan = D  (unseen)", [0, 0, 0])}


def draw(state):
    f, ax = new_canvas()
    label_in, vec = VEC[state]
    title(ax, "Unseen category  (handle_unknown = ignore)",
          "a new serving category returns a fixed shape all-zero, not an error")
    # input
    box(ax, 12, 38, 30, 10, face=CANVAS, edge=INK, lw=2.4, r=1.4)
    text(ax, 27, 43, label_in, size=15, weight="bold",
         color=(ORANGE if state == "unseen-D" else INK))
    arrow(ax, 42, 43, 54, 43, color=INK, lw=2.6)
    # one-hot columns
    cols = ["cat__plan_A", "cat__plan_B", "cat__plan_C"]; x0 = 56; cw = 20
    for j, (cn, v) in enumerate(zip(cols, vec)):
        x = x0 + j * (cw + 1)
        on = (v == 1)
        box(ax, x, 38, cw, 10, face=(PRIMARY_FILL if on else CANVAS), edge=(PRIMARY if on else MUTED),
            lw=2.4, r=1.2)
        text(ax, x + cw / 2, 44.5, cn, size=10.5, color=MUTED)
        text(ax, x + cw / 2, 40.5, str(v), size=16, weight="bold", color=(PRIMARY if on else INK))
    text(ax, x0 + 1.5 * cw, 52.5, "output vector = [%s]  (shape stays 3)" % ", ".join(map(str, vec)),
         size=13, weight="bold")
    msg = ("all-zero is not the same as 'other'; watch the unseen rate for score trust"
           if state == "unseen-D" else "known category A maps to its one-hot column")
    text(ax, W / 2, 22, msg, size=13.5, color=(ORANGE if state == "unseen-D" else MUTED))
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["seen-A", "unseen-D"]:
        draw(s)


if __name__ == "__main__":
    render()
