"""V4 ColumnTransformer branches — usage -> numeric, plan -> categorical, joined index 0..3.
states: branch (column routing), joined (final column order).
data: explicit column lists. run: python safe-pipeline-assembly-v4.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v4"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

JOINED = ["num__usage", "cat__plan_A", "cat__plan_B", "cat__plan_C"]


def draw(state):
    f, ax = new_canvas()
    joined = (state == "joined")
    title(ax, "ColumnTransformer branches",
          "explicit column lists fix roles and output order across environments")
    # source columns
    box(ax, 10, 44, 22, 9, face=CANVAS, edge=INK, lw=2.4, r=1.2)
    text(ax, 21, 48.5, "usage (float)", size=13, weight="bold")
    box(ax, 10, 28, 22, 9, face=CANVAS, edge=INK, lw=2.4, r=1.2)
    text(ax, 21, 32.5, "plan (object)", size=13, weight="bold")
    # branches
    box(ax, 42, 44, 26, 9, face=PRIMARY_FILL, edge=PRIMARY, lw=2.4, r=1.2)
    text(ax, 55, 48.5, "numeric branch", size=12.5, color=PRIMARY, weight="bold")
    box(ax, 42, 28, 26, 9, face=ORANGE_FILL, edge=ORANGE, lw=2.4, r=1.2)
    text(ax, 55, 32.5, "categorical branch", size=12.5, color=ORANGE, weight="bold")
    arrow(ax, 32, 48.5, 42, 48.5, color=PRIMARY, lw=2.4)
    arrow(ax, 32, 32.5, 42, 32.5, color=ORANGE, lw=2.4)
    if joined:
        for j, c in enumerate(JOINED):
            x = 80 + 0; y = 50 - j * 6
            box(ax, 78, y - 2.6, 34, 5.2, face=(PRIMARY_FILL if j == 0 else ORANGE_FILL),
                edge=(PRIMARY if j == 0 else ORANGE), lw=2.0, r=1.0)
            text(ax, 82, y, "%d" % j, size=12, weight="bold", ha="left")
            text(ax, 96, y, c, size=12, weight="bold")
        arrow(ax, 68, 48.5, 78, 40, color=INK, lw=2.2)
        arrow(ax, 68, 32.5, 78, 40, color=INK, lw=2.2)
        text(ax, 95, 54.5, "joined index 0..3", size=12.5, weight="bold")
    else:
        text(ax, 90, 40, "usage -> numeric only\nplan -> categorical only\n(dtype + nullable checked too)",
             size=13, ha="center")
    msg = ("branch selection must not vary by environment: version the column lists"
           if not joined else "joined column order is fixed; a wrong route would silently change score meaning")
    text(ax, W / 2, 17, msg, size=13, color=MUTED)
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["branch", "joined"]:
        draw(s)


if __name__ == "__main__":
    render()
