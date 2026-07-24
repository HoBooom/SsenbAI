"""V7 security triad — security / privacy / rollback as three independent mandatory gates.
states: all-pass (three PASS), one-fail (rollback MISSING -> whole table HOLD).
data: three independent owners. run: python final-release-decision-v7.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v7"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GATES = [("security", "team-sec", "signed artifact + scan"),
         ("privacy", "team-legal", "purpose limit + SLA"),
         ("rollback", "team-infra", "schema-compat + drill")]


def draw(state):
    f, ax = new_canvas()
    fail = (state == "one-fail")
    title(ax, "Security triad  (three independent mandatory gates)",
          "security, privacy, rollback are separate from model metrics; all must PASS")
    n = 3; w, h, gap = 34, 30, 6
    x0 = (W - (n * w + (n - 1) * gap)) / 2; y = 24
    for i, (g, owner, ev) in enumerate(GATES):
        x = x0 + i * (w + gap)
        bad = fail and g == "rollback"
        stat = "MISSING" if bad else "PASS"
        sc, sf = status_colors(stat)
        box(ax, x, y, w, h, face=CANVAS, edge=(sc if bad else PRIMARY), lw=(3.2 if bad else 2.4), r=1.4)
        text(ax, x + w / 2, y + h - 5, g, size=14, weight="bold", color=(sc if bad else PRIMARY))
        text(ax, x + w / 2, y + h - 12, "owner: %s" % owner, size=11, color=MUTED)
        text(ax, x + w / 2, y + h - 17, ev, size=10.5, color=MUTED)
        box(ax, x + w / 2 - 12, y + 3, 24, 6, face=sf, edge=sc, lw=2.0, r=1.0)
        text(ax, x + w / 2, y + 6, stat, size=12.5, color=sc, weight="bold")
    msg = ("rollback evidence is MISSING -> the whole approval table is HOLD (model owner cannot sign for it)"
           if fail else "three independent owners each PASS -> the safety triad is complete")
    text(ax, W / 2, 13, msg, size=13, color=(ORANGE if fail else GREEN), weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["all-pass", "one-fail"]:
        draw(s)


if __name__ == "__main__":
    render()
