"""V4 GBDT provenance card — library version / seed / fit log / output hash.
states: complete (all fields), empty (missing run -> EMPTY, not an estimate).
data: sklearn HistGradientBoosting run fields. run: python model-threshold-review-v4.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v4"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIELDS = [("library", "sklearn HistGradientBoosting"), ("version", "1.9.0"),
          ("seed", "42"), ("fit log", "180 fit rows"), ("output hash", "3c9a7f..")]


def draw(state):
    f, ax = new_canvas()
    empty = (state == "empty")
    title(ax, "GBDT provenance card",
          "report only the library actually run; leave unavailable runs empty, never estimated")
    x, y, w, h = 30, 22, 68, 34
    box(ax, x, y, w, h, face=CANVAS, edge=PRIMARY, lw=2.6, r=1.6)
    text(ax, x + w / 2, y + h - 4, "run provenance", size=14, color=PRIMARY, weight="bold")
    for i, (k, v) in enumerate(FIELDS):
        yy = y + h - 11 - i * 5.0
        missing = empty and k in ("fit log", "output hash")
        text(ax, x + 4, yy, k, size=12.5, ha="left")
        if missing:
            ec, ef = status_colors("EMPTY")
            box(ax, x + w - 24, yy - 2.2, 20, 4.4, face=ef, edge=ec, lw=1.8, r=1.0)
            text(ax, x + w - 14, yy, "EMPTY", size=12, color=ec, weight="bold")
        else:
            text(ax, x + w - 4, yy, v, size=12.5, ha="right", weight="bold")
    msg = ("no fit log or output hash: delete the result, do not fill with an estimate"
           if empty else "version, seed, fit log and hash are present: the run is verifiable")
    text(ax, W / 2, 14, msg, size=13.5, color=(ORANGE if empty else MUTED),
         weight="bold" if empty else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["complete", "empty"]:
        draw(s)


if __name__ == "__main__":
    render()
