"""V7 · 오류 gallery taxonomy. 상태: localization·class-swap·duplicate·miss·boundary·hole.
데이터: prediction version·sampling seed 고정. 실행: python metrics-error-gallery-v7.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v7"
ORDER = ["localization", "class-swap", "duplicate", "miss", "boundary", "hole"]
DESC = {
    "localization": "box shifted off the object",
    "class-swap": "right box, wrong class",
    "duplicate": "two boxes on one object",
    "miss": "object not detected (FN)",
    "boundary": "mask edge off by pixels",
    "hole": "gap inside a filled mask",
}


def scene(ax, kind):
    # draw a small schematic for the selected bucket in the left panel
    box(ax, 2.0, 2.2, 6.0, 4.4, edge=FAINT, face="#fbfcfe", lw=1.6)
    if kind == "localization":
        box(ax, 3.2, 3.4, 2.2, 2.0, edge=INK, face="none", lw=2.6)
        box(ax, 4.4, 4.0, 2.2, 2.0, edge=ORANGE, face="none", lw=2.6, ls=(0, (3, 2)))
    elif kind == "class-swap":
        box(ax, 3.6, 3.4, 2.6, 2.2, edge=PRIMARY, face="none", lw=2.6)
        text(ax, 4.9, 4.5, "cat->dog", fs=15, col=ORANGE, ha="center", bold=True)
    elif kind == "duplicate":
        box(ax, 3.4, 3.4, 2.4, 2.2, edge=PRIMARY, face="none", lw=2.6)
        box(ax, 3.7, 3.7, 2.4, 2.2, edge=ORANGE, face="none", lw=2.6, ls=(0, (3, 2)))
    elif kind == "miss":
        box(ax, 3.6, 3.4, 2.6, 2.2, edge=INK, face="none", lw=2.6)
        text(ax, 4.9, 4.5, "(no pred)", fs=15, col=ORANGE, ha="center", bold=True)
    elif kind == "boundary":
        ax.add_patch(Polygon([(3.4, 3.4), (6.4, 3.4), (6.4, 5.6), (3.4, 5.6)], closed=True,
                     facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.4))
        ax.plot([3.4, 6.4], [5.6, 5.9], color=ORANGE, lw=2.6, ls=(0, (3, 2)))
    elif kind == "hole":
        ax.add_patch(Polygon([(3.4, 3.4), (6.4, 3.4), (6.4, 5.6), (3.4, 5.6)], closed=True,
                     facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.4))
        box(ax, 4.4, 4.1, 0.9, 0.9, edge=ORANGE, face="#ffffff", lw=2.2)


def draw(ax, state):
    title(ax, "error gallery taxonomy", "same metric drop, different spatial cause")
    scene(ax, state)
    # bucket list
    for k, b in enumerate(ORDER):
        y = 6.4 - k * 0.75
        on = (b == state)
        box(ax, 9.4, y, 5.6, 0.65, edge=(ORANGE if on else FAINT),
            face=(ORANGE_FILL if on else "#ffffff"), lw=(2.6 if on else 1.4))
        text(ax, 9.6, y + 0.32, b, fs=14, col=INK, bold=on)
        if on:
            text(ax, 12.1, y + 0.32, DESC[b], fs=12, col=ORANGE, bold=True)


for s in ORDER:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
