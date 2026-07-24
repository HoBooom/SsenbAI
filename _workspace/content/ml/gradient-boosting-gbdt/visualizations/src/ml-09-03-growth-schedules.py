#!/usr/bin/env python3
"""ml-09-03-growth-schedules (V9-3-1) — level-wise vs leaf-wise growth, same 3 splits.

Left panel  = level-wise: fill by depth (breadth-first), horizontal depth bands.
Right panel = leaf-wise: split the max-gain leaf (gains from code cell 1).
States round-1/2/3 change which leaf splits next; leaf-wise makes one branch deeper.
All frame text is ASCII/mathtext only (no CJK). Numbers hardcoded (deterministic).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-03-growth-schedules"

# depth rows
D = {0: 55.0, 1: 45.5, 2: 36.0, 3: 26.5}
NW, NH = 7.2, 4.8

# left panel (level-wise) node positions
POS_L = {
    "root": (32, D[0]),
    "L": (20, D[1]), "R": (44, D[1]),
    "LL": (13, D[2]), "LR": (27, D[2]), "RL": (37, D[2]), "RR": (51, D[2]),
    "LLL": (9, D[3]), "LLR": (17, D[3]),
}
# right panel (leaf-wise) node positions
POS_R = {
    "root": (96, D[0]),
    "L": (84, D[1]), "R": (108, D[1]),
    "LL": (77, D[2]), "LR": (91, D[2]), "RL": (101, D[2]), "RR": (115, D[2]),
    "RRL": (111, D[3]), "RRR": (119, D[3]),
}
# split events: round -> (parent, [child, child])
EV_L = {1: ("L", ["LL", "LR"]), 2: ("R", ["RL", "RR"]), 3: ("LL", ["LLL", "LLR"])}
EV_R = {1: ("R", ["RL", "RR"]), 2: ("RR", ["RRL", "RRR"]), 3: ("L", ["LL", "LR"])}
# leaf-wise pick order + gain (code cell 1)
PICK = {1: ("R", 0.61), 2: ("RR", 0.27), 3: ("L", 0.22)}


def label_of(name):
    return "root" if name == "root" else name


def draw_panel(ax, pos, events, upto):
    # figure out existing nodes / internal (split) nodes / children highlighted this round
    nodes = {"root", "L", "R"}
    internal = {"root"}
    hi_parent, hi_children = None, set()
    edges = [("root", "L"), ("root", "R")]
    for r in range(1, upto + 1):
        p, ch = events[r]
        internal.add(p)
        for c in ch:
            nodes.add(c)
            edges.append((p, c))
        if r == upto:
            hi_parent, hi_children = p, set(ch)
    # draw edges
    for p, c in edges:
        px, py = pos[p]
        cx, cy = pos[c]
        hairline(ax, px, py - NH / 2, cx, cy + NH / 2, color=MUTED, lw=1.7)
    # draw nodes
    for name in nodes:
        x, y = pos[name]
        is_leaf = name not in internal
        if name == hi_parent:
            face, edge, tcol = ORANGE_FILL, ORANGE, INK
        elif name in hi_children:
            face, edge, tcol = ORANGE_FILL, ORANGE, INK
        elif is_leaf:
            face, edge, tcol = PRIMARY_FILL, PRIMARY, INK
        else:
            face, edge, tcol = FAINT_FILL, MUTED, INK
        box(ax, x - NW / 2, y - NH / 2, NW, NH, face=face, edge=edge, lw=2.4)
        text(ax, x, y, label_of(name), size=13, color=tcol)


def render(state, upto):
    f, ax = new_fig()
    title(ax, "level-wise vs leaf-wise: same 3 splits")

    # left depth bands + labels
    for d, yy in D.items():
        box(ax, 5, yy - 4.4, 55, 8.8, face=FAINT_FILL, edge=FAINT_FILL, lw=0.5, z=0, alpha=0.55)
        text(ax, 3.4, yy, f"d{d}", size=11, color=MUTED)

    # panel headers + round label
    text(ax, 32, 61.5, "LEVEL-WISE", size=15, color=MUTED)
    text(ax, 96, 61.5, "LEAF-WISE", size=15, color=PRIMARY)
    text(ax, 64, 61.5, f"round {upto}", size=14, color=INK)
    text(ax, 64, 57.6, "same initial\ntree: root->L,R", size=10, color=MUTED)

    hairline(ax, 64, 14, 64, 60, color=FAINT, lw=1.6, dashed=True)

    draw_panel(ax, POS_L, EV_L, upto)
    draw_panel(ax, POS_R, EV_R, upto)

    # panel notes
    text(ax, 32, 19.5, "expand depth level", size=13, color=MUTED)
    text(ax, 32, 15.8, "(gain not compared)", size=11, color=MUTED)
    p, g = PICK[upto]
    text(ax, 96, 19.5, f"pick {p}  gain {g:.2f}", size=13, color=ORANGE)
    text(ax, 96, 15.8, "(max-gain leaf first)", size=11, color=MUTED)

    # leaf-wise pick order strip
    parts = []
    for r in range(1, upto + 1):
        pk, gg = PICK[r]
        parts.append(f"{r}) {pk} {gg:.2f}")
    text(ax, 96, 10.4, "picks:  " + "   ".join(parts), size=12, color=INK)

    if upto >= 2:
        caption(ax, "leaf-wise reaches depth 3 on the max-gain branch sooner than level-wise")
    else:
        caption(ax, "same initial tree; next split target differs by growth policy")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("round-1", 1)
    render("round-2", 2)
    render("round-3", 3)
