"""V2 snapshot seal — timestamp / row count / sha256 sealed card.
states: match (hashes equal), mismatch (hashes differ, != warning).
data: fixed seal card. run: python data-room-audit-v2.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "data-room-audit-v2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def seal(ax, x, y, title_s, sha):
    w, h = 44, 26
    box(ax, x, y, w, h, face=CANVAS, edge=PRIMARY, lw=2.6, r=1.6)
    text(ax, x + w / 2, y + h - 4, title_s, size=14, color=PRIMARY, weight="bold")
    rows = [("generated_at", "2026-05-01T00:00Z"), ("row count", "3150"), ("sha256", sha)]
    for i, (k, v) in enumerate(rows):
        yy = y + h - 11 - i * 5.4
        text(ax, x + 3, yy, k, size=12.5, ha="left")
        text(ax, x + w - 3, yy, v, size=12.5, ha="right", weight="bold")


def draw(state):
    f, ax = new_canvas()
    title(ax, "Snapshot seal  (timestamp / row count / sha256)",
          "seal the extraction so a re-run cannot silently read a newer file")
    same = (state == "match")
    seal(ax, 12, 28, "packet A", "a91f7c..")
    seal(ax, 72, 28, "packet B", "a91f7c.." if same else "d40be1..")
    op = "=" if same else "!="
    oc = GREEN if same else ORANGE
    box(ax, 58.5, 38, 11, 8, face=(GREEN_FILL if same else ORANGE_FILL), edge=oc, lw=2.4, r=1.2)
    text(ax, 64, 42, op, size=26, color=oc, weight="bold")
    tag = "MATCH" if same else "MISMATCH"
    msg = ("same snapshot hash: safe to reuse across the packet" if same
           else "different hash or generated_at in one packet -> HOLD, regenerate from a single snapshot")
    text(ax, W / 2, 17, "%s  -  %s" % (tag, msg), size=14, color=oc, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["match", "mismatch"]:
        draw(s)


if __name__ == "__main__":
    render()
