"""V6 label SQL card — rule version / SQL hash / raw event sample.
states: match (label == raw event), mismatch (label disagrees, reject).
data: fixed label SQL card. run: python data-room-audit-v6.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v6"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def panel(ax, x, y, w, h, head, lines, edge=PRIMARY):
    box(ax, x, y, w, h, face=CANVAS, edge=edge, lw=2.6, r=1.4)
    text(ax, x + w / 2, y + h - 4, head, size=13.5, color=edge, weight="bold")
    for i, (k, v, c) in enumerate(lines):
        yy = y + h - 10 - i * 5.2
        text(ax, x + 3, yy, k, size=12, ha="left")
        text(ax, x + w - 3, yy, v, size=12, ha="right", weight="bold", color=c)


def draw(state):
    f, ax = new_canvas()
    title(ax, "Label SQL card  (rule version / SQL hash / raw event)",
          "the label query is an artifact as important as the model code")
    match = (state == "match")
    panel(ax, 10, 30, 36, 24, "label rule",
          [("version", "v2", INK), ("SQL hash", "7be0..", INK), ("unknown policy", "keep", INK)])
    lab_val = "churn = 1"
    raw_val = "cancel @ m12" if match else "returned @ m11"
    panel(ax, 52, 42, 36, 12, "generated label", [("customer c2", lab_val, INK)], edge=PRIMARY)
    panel(ax, 52, 28, 36, 12, "raw event sample", [("customer c2", raw_val, (GREEN if match else ORANGE))],
          edge=(GREEN if match else ORANGE))
    oc = GREEN if match else ORANGE
    box(ax, 92, 33, 24, 12, face=(GREEN_FILL if match else ORANGE_FILL), edge=oc, lw=2.6, r=1.4)
    text(ax, 104, 41, "MATCH" if match else "MISMATCH", size=13, color=oc, weight="bold")
    text(ax, 104, 36, "PASS" if match else "REJECT packet", size=12.5, color=oc, weight="bold")
    msg = ("label SQL and raw event agree: reviewer signs the rule version"
           if match else "label hash disagrees with the raw event sample -> reject until human re-check")
    text(ax, W / 2, 17, msg, size=13.5, color=oc, weight="bold" if not match else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["match", "mismatch"]:
        draw(s)


if __name__ == "__main__":
    render()
