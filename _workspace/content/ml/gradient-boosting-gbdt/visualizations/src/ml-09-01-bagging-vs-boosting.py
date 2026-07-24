#!/usr/bin/env python3
"""V9-1-1 Bagging vs Boosting: information flow (bound_section residual-boosting).

Top band  = bagging: same data feeds 3 independent trees, then average.
Bottom band = boosting: F0 -> residual r1 -> tree1 -> F1 -> r2 -> tree2 -> ... chain.
States step-1/2/3 highlight the current boosting round (its residual arrow + tree).
Fixed: same 4-row data, 3 trees. Numbers/eta hardcoded. ASCII/mathtext only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-01-bagging-vs-boosting"
STATES = ["step-1", "step-2", "step-3"]

# boosting chain node centers (x), y row = 22
MX = [8, 25, 42, 59, 76, 93, 110]     # F0 T1 F1 T2 F2 T3 F3
MODEL_W, TREE_W, NODE_H, ROW_Y = 10.0, 12.0, 8.0, 22.0


def model_node(ax, cx, label, active=False):
    edge = INK
    face = CANVAS
    box(ax, cx - MODEL_W / 2, ROW_Y - NODE_H / 2, MODEL_W, NODE_H, face=face, edge=edge, lw=2.4)
    text(ax, cx, ROW_Y, label, size=16)


def tree_node(ax, cx, label, active):
    face = ORANGE_FILL if active else FAINT_FILL
    edge = ORANGE if active else MUTED
    box(ax, cx - TREE_W / 2, ROW_Y - NODE_H / 2, TREE_W, NODE_H, face=face, edge=edge, lw=3.0 if active else 2.2)
    text(ax, cx, ROW_Y, label, size=15, color=(ORANGE if active else INK))


def draw(state):
    fig, ax = new_fig()
    title(ax, "Bagging vs Boosting: how information flows",
          sub="same 4-row data, 3 trees")

    # ---------- top band: BAGGING (parallel, independent trees) ----------
    by = 49.5
    badge(ax, 19, 58.0, "BAGGING", face=MUTED, pad_w=22)
    # data source (left)
    box(ax, 6, by - 5.0, 15, 10.0, face=FAINT_FILL, edge=MUTED, lw=2.2)
    text(ax, 13.5, by, "data", size=15)
    text(ax, 13.5, by - 7.0, "4 rows", size=12, color=MUTED, weight="normal")
    # three trees stacked vertically = independent branches
    tcx, tw, th = 61.0, 14.0, 4.2
    tys = [55.0, 49.5, 44.0]
    for ty in tys:
        box(ax, tcx - tw / 2, ty - th / 2, tw, th, face=FAINT_FILL, edge=MUTED, lw=2.2)
        text(ax, tcx, ty, "tree", size=12, color=INK)
        arrow(ax, 21, by, tcx - tw / 2, ty, color=MUTED, lw=1.7)   # fan out
        arrow(ax, tcx + tw / 2, ty, 99, by, color=MUTED, lw=1.7)   # fan in
    # average (right)
    box(ax, 99, by - 5.0, 18, 10.0, face=PRIMARY_FILL, edge=PRIMARY, lw=2.6)
    text(ax, 108, by, "average", size=14, color=PRIMARY)
    text(ax, 61, 59.0, "independent", size=11, color=MUTED, weight="normal")

    hairline(ax, 4, 39.5, 124, 39.5, color=FAINT, lw=1.4)

    # ---------- bottom band: BOOSTING ----------
    badge(ax, 21, 33.5, "BOOSTING", face=PRIMARY, pad_w=25)
    active_round = STATES.index(state) + 1     # 1,2,3
    labels = ["$F_0$", "tree1", "$F_1$", "tree2", "$F_2$", "tree3", "$F_3$"]
    for i, cx in enumerate(MX):
        if i % 2 == 0:
            model_node(ax, cx, labels[i])
        else:
            round_idx = (i + 1) // 2           # tree1->1, tree2->2, tree3->3
            tree_node(ax, cx, labels[i], active=(round_idx == active_round))

    # residual arrows (model -> next tree) and update arrows (tree -> next model)
    for i in range(len(MX) - 1):
        x1 = MX[i] + (MODEL_W if i % 2 == 0 else TREE_W) / 2
        x2 = MX[i + 1] - (TREE_W if i % 2 == 0 else MODEL_W) / 2
        if i % 2 == 0:   # model -> tree : residual feed
            r = i // 2 + 1
            act = (r == active_round)
            col = ORANGE if act else FAINT
            arrow(ax, x1, ROW_Y, x2, ROW_Y, color=col, lw=3.0 if act else 1.8, dashed=True)
            text(ax, (x1 + x2) / 2, ROW_Y + 5.2, "$r_%d$" % r, size=14,
                 color=(ORANGE if act else MUTED))
        else:            # tree -> model : shrunk update
            r = (i + 1) // 2
            act = (r == active_round)
            col = PRIMARY if act else FAINT
            arrow(ax, x1, ROW_Y, x2, ROW_Y, color=col, lw=2.8 if act else 1.8)
            text(ax, (x1 + x2) / 2, ROW_Y - 5.6, r"$+\eta h_%d$" % r, size=12,
                 color=(PRIMARY if act else MUTED), weight="normal")

    caption(ax, r"Boosting tree $m$ learns $r_m = y - F_{m-1}$ : the previous model's residual, not the raw target $y$")
    save(fig, VIZ, state)


for s in STATES:
    draw(s)
