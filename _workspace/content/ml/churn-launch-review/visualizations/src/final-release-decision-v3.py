"""V3 APPROVE path — all mandatory PASS -> human sign -> APPROVE.
states: before (pending human sign), after (human sign done -> APPROVE).
data: all mandatory PASS assumed. run: python final-release-decision-v3.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v3"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def draw(state):
    f, ax = new_canvas()
    after = (state == "after")
    title(ax, "APPROVE path  (code check, then human sign)",
          "an APPROVE string in code does not replace a human reviewer + publisher sign")
    nodes = [("all mandatory PASS", "auto check", PRIMARY, True),
             ("human reviewer sign", "person", ORANGE, after),
             ("APPROVE", "recorded state", GREEN, after)]
    n = 3; w, h, gap = 30, 16, 12
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 32; xs = []
    for i, (name, sub, col, on) in enumerate(nodes):
        x = x0 + i * (w + gap); xs.append(x)
        edge = col if on else MUTED
        face = (PRIMARY_FILL if col == PRIMARY else (ORANGE_FILL if col == ORANGE else GREEN_FILL)) if on else CANVAS
        box(ax, x, y, w, h, face=face, edge=edge, lw=(3.0 if on else 2.0), r=1.4)
        text(ax, x + w / 2, y + h - 5, name, size=13.5, weight="bold", color=(edge if on else MUTED))
        text(ax, x + w / 2, y + 4, sub, size=11, color=MUTED)
        if i == 0:
            text(ax, x + w / 2, y - 3.4, "[auto]", size=10.5, color=PRIMARY, weight="bold")
        else:
            text(ax, x + w / 2, y - 3.4, "[human]", size=10.5, color=ORANGE, weight="bold")
        if i > 0:
            arrow(ax, xs[i - 1] + w, y + h / 2, x, y + h / 2, color=INK, lw=2.4)
    msg = ("human reviewer + publisher signed -> APPROVE recorded (still no real deploy in this course)"
           if after else "before the human sign the outcome stays pending, even when the code prints APPROVE")
    text(ax, W / 2, 16, msg, size=13, color=(GREEN if after else MUTED),
         weight="bold" if after else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["before", "after"]:
        draw(s)


if __name__ == "__main__":
    render()
