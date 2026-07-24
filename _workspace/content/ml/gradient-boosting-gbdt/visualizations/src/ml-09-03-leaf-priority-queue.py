#!/usr/bin/env python3
"""ml-09-03-leaf-priority-queue (V9-3-2) — leaf gain priority queue, pick max each round.

Cards = current leaves (name, gain, support), sorted by gain descending; max is picked.
Gain dictionaries from code cell 1 (support values are fixed author fixtures).
R1 pick root/R -> R2 pick root/R/R -> R3 pick root/L (returns to root/L, not newest).
Tie rule: equal gain -> leaf-name order. All text ASCII/mathtext. Numbers hardcoded.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-03-leaf-priority-queue"

# round -> list of (leaf, gain, support). support = fixed author fixture.
ROUNDS = {
    1: [("root/L", 0.18, 62), ("root/R", 0.61, 58)],
    2: [("root/L", 0.18, 62), ("root/R/L", 0.09, 31), ("root/R/R", 0.27, 27)],
    3: [("root/L", 0.22, 62), ("root/R/L", 0.09, 31),
        ("root/R/R/L", 0.06, 15), ("root/R/R/R", 0.04, 12)],
}
PICK_ORDER = {1: "root/R", 2: "root/R/R", 3: "root/L"}

BAR_X0 = 52.0
BAR_SCALE = 62.0  # gain 0.61 -> ~37.8 units


def render(state, rnd):
    f, ax = new_fig()
    title(ax, "leaf gain priority queue",
          sub=f"round {rnd}: compare ALL current leaves, split the max-gain leaf")

    cards = sorted(ROUNDS[rnd], key=lambda c: (-c[1], c[0]))
    chosen = max(ROUNDS[rnd], key=lambda c: (c[1], c[0]))[0]

    # column headers
    text(ax, 20, 57.5, "leaf", size=14, color=MUTED, ha="left")
    text(ax, 60, 57.5, "gain", size=14, color=MUTED, ha="left")
    text(ax, 118, 57.5, "support", size=14, color=MUTED, ha="right")
    hairline(ax, 8, 55, 120, 55, color=FAINT, lw=1.6)

    card_h, gap, top = 8.4, 2.6, 53.0
    for i, (name, gain, sup) in enumerate(cards):
        yt = top - i * (card_h + gap)
        yb = yt - card_h
        yc = yt - card_h / 2
        picked = name == chosen
        if picked:
            box(ax, 8, yb, 112, card_h, face=ORANGE_FILL, edge=ORANGE, lw=3.0)
        else:
            box(ax, 8, yb, 112, card_h, face=CANVAS, edge=INK, lw=2.2)
        # rank circle
        rc = ORANGE if picked else MUTED
        box(ax, 10.5, yc - 2.6, 5.2, 5.2, face=(ORANGE if picked else FAINT_FILL),
            edge=rc, lw=2.0)
        text(ax, 13.1, yc, str(i + 1), size=13, color=("#ffffff" if picked else INK))
        # leaf name
        text(ax, 18.5, yc, name, size=14, color=INK, ha="left", mono=True)
        # gain bar
        bw = gain * BAR_SCALE
        box(ax, BAR_X0, yc - 2.1, bw, 4.2,
            face=(ORANGE if picked else PRIMARY_FILL),
            edge=(ORANGE if picked else PRIMARY), lw=1.8)
        text(ax, BAR_X0 + bw + 2.5, yc, f"{gain:.2f}", size=14,
             color=(ORANGE if picked else PRIMARY), ha="left")
        # support
        text(ax, 118, yc, f"n={sup}", size=13, color=MUTED, ha="right")
        # pick tag
        if picked:
            text(ax, 105, yc, "<- PICK", size=13, color=ORANGE, ha="right")

    # selection order (accessibility)
    parts = [f"{r}) {PICK_ORDER[r]}" for r in range(1, rnd + 1)]
    text(ax, 8, 10.2, "selection order:", size=13, color=INK, ha="left")
    text(ax, 40, 10.2, "   ".join(parts), size=13, color=INK, ha="left", mono=True)

    if rnd == 3:
        caption(ax, "round 3 returns to root/L (highest gain now) -- not the newest leaf")
    else:
        caption(ax, "every round re-ranks all current leaves by gain")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("round-1", 1)
    render("round-2", 2)
    render("round-3", 3)
