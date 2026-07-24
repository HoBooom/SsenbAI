"""V3 duplicate matrix 2x2 — exact duplicate vs same-customer-different-month.
states: exact (delete candidate), valid-repeat (keep as two cutoffs).
data: 5-row fixture expanded to 2x2. run: python data-room-audit-v3.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v3"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cell(ax, x, y, w, h, head, body, key, active):
    edge, face = (ORANGE, ORANGE_FILL) if active else (MUTED, CANVAS)
    lw = 3.2 if active else 2.0
    box(ax, x, y, w, h, face=face, edge=edge, lw=lw, r=1.2)
    text(ax, x + w / 2, y + h - 4, head, size=13.5, weight="bold", color=(ORANGE if active else INK))
    for i, ln in enumerate(body):
        text(ax, x + w / 2, y + h - 10 - i * 5, ln, size=12, color=MUTED)
    text(ax, x + w / 2, y + 3.4, key, size=12.5, weight="bold",
         color=(ORANGE if active else MUTED))


def draw(state):
    f, ax = new_canvas()
    title(ax, "Duplicate matrix  (exact vs same-customer different-month)",
          "duplicated() count alone must not trigger auto-delete")
    w, h = 52, 22; x0, y0 = 12, 26
    cell(ax, x0, y0 + h + 4, w, h, "exact duplicate", ["c2 row copied verbatim", "rows: 1"],
         "DELETE candidate", state == "exact")
    cell(ax, x0 + w + 4, y0 + h + 4, w, h, "same customer, different month",
         ["c2 @ m6 and c2 @ m9", "rows: 2"], "KEEP (two cutoffs)", state == "valid-repeat")
    cell(ax, x0, y0, w, h, "exact duplicate, no key defined",
         ["cannot confirm without timestamp"], "HOLD until key rule", False)
    cell(ax, x0 + w + 4, y0, w, h, "valid repeat, key = id x cutoff",
         ["preserved by design"], "PASS", False)
    msg = ("exact duplicate is a delete candidate only after an entity x cutoff key is approved"
           if state == "exact" else "a legitimate repeat entity is preserved, not silently removed")
    text(ax, W / 2, 10, msg, size=13, color=(ORANGE if state == "exact" else MUTED))
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["exact", "valid-repeat"]:
        draw(s)


if __name__ == "__main__":
    render()
