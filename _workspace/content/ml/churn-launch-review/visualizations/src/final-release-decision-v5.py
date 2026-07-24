"""V5 REJECT boundary — prohibited use / legally impossible / non-actionable.
states: prohibited-use, legal, non-actionable (highlight one boundary).
data: three stop reasons (educational, not legal advice). run: python final-release-decision-v5.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v5"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REASONS = [
    ("prohibited-use", "prohibited use", "consent-less sensitive automation", "not fixed by more AUC"),
    ("legal", "legally impossible", "no lawful basis to act", "not fixed by tuning"),
    ("non-actionable", "action impossible", "no owner or channel to act", "contract must change"),
]


def draw(state):
    f, ax = new_canvas()
    title(ax, "REJECT boundary  (contract itself is unfit)",
          "REJECT is for intrinsic prohibitions, not a merely low-quality model (that is HOLD + redesign)")
    n = 3; w, h, gap = 34, 26, 6
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 24
    for i, (key, name, ex, res) in enumerate(REASONS):
        x = x0 + i * (w + gap)
        active = (key == state)
        edge, face = (ORANGE, ORANGE_FILL) if active else (MUTED, CANVAS)
        box(ax, x, y, w, h, face=face, edge=edge, lw=(3.4 if active else 2.2), r=1.4)
        text(ax, x + w / 2, y + h - 4.5, name, size=13.5, weight="bold",
             color=(ORANGE if active else INK))
        text(ax, x + w / 2, y + h - 12, ex, size=11, color=MUTED)
        text(ax, x + w / 2, y + h - 17, res, size=11, color=MUTED)
        box(ax, x + w / 2 - 12, y + 3, 24, 5, face="none", edge=(ORANGE if active else MUTED), lw=1.8, r=1.0)
        text(ax, x + w / 2, y + 5.5, "REJECT", size=12, color=(ORANGE if active else MUTED), weight="bold")
    text(ax, W / 2, 14, "%s: %s" % (REASONS[[r[0] for r in REASONS].index(state)][1],
         REASONS[[r[0] for r in REASONS].index(state)][3]), size=13.5, color=ORANGE, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["prohibited-use", "legal", "non-actionable"]:
        draw(s)


if __name__ == "__main__":
    render()
