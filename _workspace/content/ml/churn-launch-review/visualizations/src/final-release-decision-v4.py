"""V4 HOLD repair lane — failed gate -> owner -> new evidence -> re-review.
states: fail, owner, re-review (advance the repair lane).
data: failed security gate. run: python final-release-decision-v4.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v4"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STEPS = [("1  failed gate", "security scan missing"),
         ("2  owner + due", "team-sec, due 2026-05-10"),
         ("3  new evidence", "signed scan artifact"),
         ("4  re-review", "fresh run, new hash")]
IDX = {"fail": 0, "owner": 1, "re-review": 3}


def draw(state):
    f, ax = new_canvas()
    cur = IDX[state]
    title(ax, "HOLD repair lane  (safe stop, not a cover-up)",
          "a HOLD records owner, required artifact, due date, and re-review condition")
    n = 4; w, h, gap = 26, 15, 6
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 34; xs = []
    for i, (name, det) in enumerate(STEPS):
        x = x0 + i * (w + gap); xs.append(x)
        done = i <= cur
        edge, face = (ORANGE, ORANGE_FILL) if i == cur else ((GREEN, CANVAS) if done else (MUTED, CANVAS))
        box(ax, x, y, w, h, face=face, edge=edge, lw=(3.2 if i == cur else 2.0), r=1.4)
        text(ax, x + w / 2, y + h - 4.5, name, size=12.5, weight="bold",
             color=(ORANGE if i == cur else (GREEN if done else INK)))
        text(ax, x + w / 2, y + 4, det, size=10, color=MUTED)
        if i > 0:
            arrow(ax, xs[i - 1] + w, y + h / 2, x, y + h / 2, color=INK, lw=2.2)
    text(ax, W / 2, 18, "explaining a gate in a meeting does not flip it to PASS; only new run evidence does",
         size=12.5, color=MUTED)
    text(ax, W / 2, 12.5, "current step: %s" % STEPS[cur][0], size=13.5, color=ORANGE, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["fail", "owner", "re-review"]:
        draw(s)


if __name__ == "__main__":
    render()
