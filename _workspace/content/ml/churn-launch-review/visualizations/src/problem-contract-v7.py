"""V7 two-layer success metric — offline model evidence vs delayed business outcome.
states: pending (business cells empty), arrived (business values filled later).
data: fixed offline snapshot + delayed outcome. run: python problem-contract-v7.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "problem-contract-v7"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OFFLINE = [("holdout AUC", "0.86"), ("calibration", "ok (10 bins)"), ("slice recall", "watch low-N")]
DELAYED = [("retention lift", ("PENDING", "0.00")), ("complaint rate", ("PENDING", "within limit"))]


def draw(state):
    f, ax = new_canvas()
    title(ax, "Two-layer success metric",
          "offline model evidence arrives now; business outcome arrives after label + action")
    # offline card
    ox, oy, ow, oh = 10, 20, 52, 34
    box(ax, ox, oy, ow, oh, face=CANVAS, edge=PRIMARY, lw=2.6, r=1.6)
    text(ax, ox + ow / 2, oy + oh - 4, "OFFLINE model evidence (now)", size=15, color=PRIMARY, weight="bold")
    for i, (k, v) in enumerate(OFFLINE):
        yy = oy + oh - 11 - i * 6.5
        text(ax, ox + 3, yy, k, size=13, ha="left")
        text(ax, ox + ow - 3, yy, v, size=13, ha="right", weight="bold")
    # delayed card
    dx, dw = 66, 52
    box(ax, dx, oy, dw, oh, face=CANVAS, edge=MUTED, lw=2.6, r=1.6)
    text(ax, dx + dw / 2, oy + oh - 4, "DELAYED business outcome (later)", size=15, color=MUTED, weight="bold")
    for i, (k, (pend, arr)) in enumerate(DELAYED):
        yy = oy + oh - 11 - i * 6.5
        text(ax, dx + 3, yy, k, size=13, ha="left")
        if state == "pending":
            tc, tf = status_colors("PENDING")
            wv = badge  # noqa
            box(ax, dx + dw - 24, yy - 2.4, 21, 4.8, face=tf, edge=tc, lw=1.8, r=1.2)
            text(ax, dx + dw - 13.5, yy, "PENDING", size=12, color=tc, weight="bold")
        else:
            text(ax, dx + dw - 3, yy, arr, size=13, ha="right", weight="bold", color=GREEN)
    text(ax, W / 2, 13, "before launch the business column is legitimately empty; do not fill it with 0 or a predicted lift",
         size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["pending", "arrived"]:
        draw(s)


if __name__ == "__main__":
    render()
