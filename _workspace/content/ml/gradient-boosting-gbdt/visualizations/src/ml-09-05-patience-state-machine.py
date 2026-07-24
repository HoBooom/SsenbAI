#!/usr/bin/env python3
"""V9-5-2 patience counter state machine.

improved -> stale=0 ; not improved -> stale+1 ; stale==patience -> stop.
Fixed patience=2, min_delta=0.0005, trace [.681,.642,.615,.604,.603,.605,.607,.606].
best model = best round 5, not stop round 7. States: improved, not-improved, stop.
Frames 1280x720. No CJK inside frame.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-05-patience-state-machine"

# trace with per-round (loss, stale, best_round) — hardcoded from the fixture run
TRACE = [
    (1, 0.681, 0, 1),
    (2, 0.642, 0, 2),
    (3, 0.615, 0, 3),
    (4, 0.604, 0, 4),
    (5, 0.603, 0, 5),
    (6, 0.605, 1, 5),
    (7, 0.607, 2, 5),
]

NODES = {
    "improved":     (6.0, 44.0, 32.0, 15.0),
    "not-improved": (48.0, 44.0, 32.0, 15.0),
    "stop":         (90.0, 44.0, 32.0, 15.0),
}


def node(ax, key, header, l2, l3, active):
    x, y, w, h = NODES[key]
    face = ORANGE_FILL if active else FAINT_FILL
    edge = ORANGE if active else INK
    box(ax, x, y, w, h, face=face, edge=edge, lw=3.4 if active else 2.4)
    text(ax, x + w / 2, y + h - 3.6, header, size=17,
         color=ORANGE if active else INK)
    text(ax, x + w / 2, y + h - 8.6, l2, size=12, color=INK, weight="normal")
    text(ax, x + w / 2, y + 2.8, l3, size=14, color=INK)


def render(state):
    f, ax = new_fig()
    title(ax, "patience counter is a state machine",
          sub="patience=2, min_delta=0.0005  |  keep best round, not stop round")

    node(ax, "improved", "IMPROVED", "loss < best - min_delta", "stale = 0",
         state == "improved")
    node(ax, "not-improved", "NOT IMPROVED", "loss >= best - min_delta", "stale += 1",
         state == "not-improved")
    node(ax, "stop", "STOP", "stale == patience", "keep best round", state == "stop")

    ay = 51.5
    # transitions
    arrow(ax, 38.0, ay, 48.0, ay, color=INK, lw=2.6)
    text(ax, 43.0, ay + 2.6, "not improved", size=11, color=MUTED, weight="normal")
    arrow(ax, 80.0, ay, 90.0, ay, color=INK, lw=2.6)
    text(ax, 85.0, ay + 2.6, "stale==2", size=11, color=MUTED, weight="normal")
    # improve-again back edge
    arrow(ax, 64.0, 44.0, 22.0, 44.0, color=MUTED, lw=2.0, dashed=True)
    text(ax, 43.0, 41.4, "improved again", size=11, color=MUTED, weight="normal")

    # trace strip
    sx0 = 14.0
    cw = 14.0
    ty = 20.0
    text(ax, sx0 - 3.0, ty + 8.6, "round", size=11, color=MUTED, ha="right",
         weight="normal")
    text(ax, sx0 - 3.0, ty + 4.4, "loss", size=11, color=MUTED, ha="right",
         weight="normal")
    text(ax, sx0 - 3.0, ty + 0.2, "stale", size=11, color=MUTED, ha="right",
         weight="normal")

    cur = {"improved": 5, "not-improved": 6, "stop": 7}[state]
    for (r, loss, stale, best_r) in TRACE:
        cx = sx0 + (r - 1) * cw
        hot = (r == cur)
        is_best = (r == best_r == 5)
        face = ORANGE_FILL if hot else (PRIMARY_FILL if is_best else CANVAS)
        edge = ORANGE if hot else (PRIMARY if is_best else FAINT)
        box(ax, cx, ty - 2.2, cw - 2.0, 12.6, face=face, edge=edge,
            lw=3.0 if hot else 1.8)
        text(ax, cx + (cw - 2.0) / 2, ty + 8.6, str(r), size=13, color=INK)
        text(ax, cx + (cw - 2.0) / 2, ty + 4.4, f"{loss:.3f}", size=11, color=INK,
             weight="normal", mono=True)
        text(ax, cx + (cw - 2.0) / 2, ty + 0.2, str(stale), size=13,
             color=ORANGE if stale > 0 else MUTED)
    # best marker
    bx = sx0 + (5 - 1) * cw + (cw - 2.0) / 2
    text(ax, bx, ty + 13.4, "best", size=12, color=PRIMARY)

    if state == "improved":
        caption(ax, "Round 5: 0.603 < 0.604 - min_delta -> stale=0, best round = 5")
    elif state == "not-improved":
        caption(ax, "Round 6: 0.605 not below best-min_delta -> stale = 1")
    else:
        caption(ax, "Round 7: stale = 2 == patience -> STOP, restore best round 5 (not 7)")

    save(f, VIZ, state)


if __name__ == "__main__":
    for st in ["improved", "not-improved", "stop"]:
        render(st)
