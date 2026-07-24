import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-07-delayed-label-dashboard"

REF = [40, 30, 20, 10]
LIVE = [25, 25, 25, 25]
PSI = "0.2282"
LABEL_READY = "after month 12"

LEFT_X, LEFT_W = 4.0, 58.0
RIGHT_X, RIGHT_W = 66.0, 58.0
PANEL_Y, PANEL_H = 11.0, 45.0

RIGHT_ROWS = ["PR-AUC", "calibration curve", "slice error"]


def panel(ax, x, w, active, title_s):
    edge = PRIMARY if active else FAINT
    box(ax, x, PANEL_Y, w, PANEL_H, face=CANVAS, edge=edge, lw=3.0,
        dashed=not active)
    box(ax, x, PANEL_Y + PANEL_H - 6.0, w, 6.0,
        face=PRIMARY_FILL if active else FAINT_FILL, edge=edge, lw=3.0,
        dashed=not active)
    text(ax, x + w / 2, PANEL_Y + PANEL_H - 3.0, title_s, size=13.5,
         color=PRIMARY if active else MUTED)


def left_panel(ax, active):
    panel(ax, LEFT_X, LEFT_W, active, "pre-label operational")
    tc = INK if active else MUTED
    text(ax, LEFT_X + 3.0, 46.0, "schema violations: 0", size=11.5,
         color=tc, ha="left", mono=True)
    text(ax, LEFT_X + 3.0, 42.4, "p95 latency: within budget", size=11.5,
         color=tc, ha="left", mono=True)
    text(ax, LEFT_X + 3.0, 38.8, "score drift PSI: " + PSI, size=11.5,
         color=ORANGE if active else MUTED, ha="left", mono=True)
    # score-bin bar chart: ref (blue) vs live (orange)
    bx0, bw, bgap = LEFT_X + 4.0, 4.6, 1.4
    base_y, scale = 15.0, 17.0 / 40.0
    for k in range(4):
        gx = bx0 + k * (2 * bw + bgap + 3.0)
        rh = REF[k] * scale
        lh = LIVE[k] * scale
        box(ax, gx, base_y, bw, rh, face=PRIMARY_FILL,
            edge=PRIMARY if active else FAINT, lw=1.8)
        box(ax, gx + bw, base_y, bw, lh, face=ORANGE_FILL,
            edge=ORANGE if active else FAINT, lw=1.8)
        text(ax, gx + bw, base_y - 2.2, "b" + str(k + 1), size=9,
             color=MUTED, mono=True)
    text(ax, LEFT_X + 3.0, 33.6, "score bins  ref vs live", size=10.5,
         color=MUTED, ha="left")
    text(ax, LEFT_X + LEFT_W - 3.0, 33.6, "[blue]ref [orange]live",
         size=9.5, color=MUTED, ha="right")


def right_panel(ax, active):
    panel(ax, RIGHT_X, RIGHT_W, active, "label-ready evaluation")
    for j, name in enumerate(RIGHT_ROWS):
        y = 44.0 - j * 7.5
        tag = "available" if active else "locked"
        tc = PRIMARY if active else MUTED
        box(ax, RIGHT_X + 3.0, y - 2.6, RIGHT_W - 6.0, 5.4,
            face=CANVAS, edge=PRIMARY if active else FAINT, lw=2.0,
            dashed=not active)
        text(ax, RIGHT_X + 6.0, y, name, size=11.5, color=INK if active else MUTED,
             ha="left")
        text(ax, RIGHT_X + RIGHT_W - 6.0, y, "[" + tag + "]", size=10.5,
             color=tc, ha="right", mono=True)
    text(ax, RIGHT_X + RIGHT_W / 2, 15.0, "label_ready: " + LABEL_READY,
         size=11.5, color=ORANGE if not active else PRIMARY, mono=True)


def frame(state):
    fig, ax = new_fig()
    active_left = state == "pre-label"
    title(ax, "delayed-label monitoring: two panels, one cohort")

    # cohort connector (state-aware label)
    conn = ("same cohort  ->  labels mature after month 12" if active_left
            else "same cohort  ->  now matured past month 12")
    arrow(ax, 33.0, 59.5, 95.0, 59.5, color=MUTED, lw=2.2, dashed=True)
    text(ax, 64.0, 62.0, conn, size=11.5, color=MUTED)

    left_panel(ax, active_left)
    right_panel(ax, not active_left)

    if active_left:
        caption(ax, "labels immature: PSI " + PSI + " is a signal, not a recall drop")
    else:
        caption(ax, "after month 12 the matured cohort gets PR-AUC and calibration")
    save(fig, VIZ, state)


for s in ("pre-label", "label-ready"):
    frame(s)
