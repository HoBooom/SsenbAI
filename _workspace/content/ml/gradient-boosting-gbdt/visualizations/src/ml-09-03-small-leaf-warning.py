#!/usr/bin/env python3
"""ml-09-03-small-leaf-warning (V9-3-3) — small-leaf warning map.

Asymmetric tree, 6 leaves, 120 train rows total. Per-leaf train/val support + churn.
States min-data-1 / min-data-5 change which leaves are splittable (train >= min_data).
Leaves with train support < 5 get a color-independent hatch + 'small-sample' label.
Support / churn are fixed author fixtures. All text ASCII/mathtext. Numbers hardcoded.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-03-small-leaf-warning"

# depth rows
Y = {0: 57.0, 1: 50.0, 2: 43.0, 3: 36.0}
NW, NH = 7.4, 4.6

POS = {
    "root": (64, Y[0]),
    "A": (34, Y[1]), "C": (94, Y[1]),
    "L1": (18, Y[2]), "B": (50, Y[2]), "L4": (78, Y[2]), "D": (110, Y[2]),
    "L2": (42, Y[3]), "L3": (58, Y[3]), "L5": (102, Y[3]), "L6": (118, Y[3]),
}
INTERNAL = {"root", "A", "B", "C", "D"}
EDGES = [("root", "A"), ("root", "C"), ("A", "L1"), ("A", "B"),
         ("B", "L2"), ("B", "L3"), ("C", "L4"), ("C", "D"),
         ("D", "L5"), ("D", "L6")]

# leaf -> (train, val, churn). train sums to 120.
LEAF = {
    "L1": (42, 14, 0.19), "L4": (30, 10, 0.28),
    "L2": (24, 8, 0.17), "L3": (17, 5, 0.41),
    "L5": (4, 1, 0.75), "L6": (3, 0, 1.00),
}
LEAF_ORDER = ["L1", "L4", "L2", "L3", "L5", "L6"]


def hatch_box(ax, x, y, w, h):
    # color-independent 45deg diagonal hatch using allowed hairline() strokes.
    # line: points where (px - x) - (py - y) = off, clipped to the box.
    step = 1.5
    off = -h + step
    while off < w:
        # entry on left/bottom, exit on right/top
        ex = x + max(off, 0.0)
        ey = y + max(-off, 0.0)
        fx = x + min(off + h, w)
        fy = y + min(h, w - off)
        hairline(ax, ex, ey, fx, fy, color=INK, lw=1.0)
        off += step


def render(state, md):
    f, ax = new_fig()
    title(ax, "small-leaf warning map",
          sub=f"min_data_in_leaf = {md}   |   120 train rows, 6 leaves")

    # edges
    for p, c in EDGES:
        px, py = POS[p]
        cx, cy = POS[c]
        hairline(ax, px, py - NH / 2, cx, cy + NH / 2, color=MUTED, lw=1.7)

    # nodes
    for name, (x, y) in POS.items():
        if name in INTERNAL:
            box(ax, x - NW / 2, y - NH / 2, NW, NH, face=FAINT_FILL, edge=MUTED, lw=2.0)
            text(ax, x, y, "root" if name == "root" else name, size=12, color=INK)
            continue
        train, val, churn = LEAF[name]
        small = train < 5
        splittable = train >= md
        face = ORANGE_FILL if small else PRIMARY_FILL
        edge = ORANGE if small else PRIMARY
        box(ax, x - NW / 2, y - NH / 2, NW, NH, face=face, edge=edge, lw=2.4,
            dashed=(not splittable))
        if small:
            hatch_box(ax, x - NW / 2, y - NH / 2, NW, NH)
        text(ax, x, y + 0.4, name, size=12, color=INK)
        text(ax, x, y - 1.6, f"tr{train}", size=9, color=MUTED)
        if small:
            text(ax, x, y - NH / 2 - 1.9, "small-sample", size=9, color=ORANGE)
        if not splittable and not small:
            text(ax, x, y - NH / 2 - 1.9, "blocked", size=9, color=MUTED)

    # ---- mini-table ----
    cols = {"leaf": 10, "train": 34, "val": 52, "churn": 70, "status": 98}
    hy = 30.0
    text(ax, cols["leaf"], hy, "leaf", size=12, color=MUTED, ha="left")
    text(ax, cols["train"], hy, "train", size=12, color=MUTED, ha="center")
    text(ax, cols["val"], hy, "val", size=12, color=MUTED, ha="center")
    text(ax, cols["churn"], hy, "churn", size=12, color=MUTED, ha="center")
    text(ax, cols["status"], hy, f"min_data={md}", size=12, color=MUTED, ha="center")
    hairline(ax, 6, 28.2, 122, 28.2, color=FAINT, lw=1.6)

    ys = [25.4, 22.0, 18.6, 15.2, 11.8, 8.4]
    for name, ry in zip(LEAF_ORDER, ys):
        train, val, churn = LEAF[name]
        small = train < 5
        splittable = train >= md
        nm = name + ("*" if small else "")
        text(ax, cols["leaf"], ry, nm, size=12, color=(ORANGE if small else INK),
             ha="left", mono=True)
        text(ax, cols["train"], ry, str(train), size=12, color=INK, ha="center")
        text(ax, cols["val"], ry, str(val), size=12,
             color=(ORANGE if val == 0 else INK), ha="center")
        text(ax, cols["churn"], ry, f"{churn:.2f}", size=12,
             color=(ORANGE if churn >= 0.5 else INK), ha="center")
        if splittable:
            text(ax, cols["status"], ry, "split OK", size=12, color=PRIMARY, ha="center")
        else:
            text(ax, cols["status"], ry, "BLOCK", size=12, color=ORANGE, ha="center")

    text(ax, 122, 8.4, "* small-sample (train<5)", size=10, color=MUTED, ha="right")

    if md == 5:
        caption(ax, "min_data=5 blocks L5, L6 -- tiny deep leaves cannot split further")
    else:
        caption(ax, "min_data=1 leaves every tiny leaf splittable -- overfit risk")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("min-data-1", 1)
    render("min-data-5", 5)
