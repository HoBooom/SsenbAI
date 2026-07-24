import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-6-3 · Reliability curve with bin support (from practice cell 1).
# mean_pred=[0.188,0.516,0.833], observed=[0.250,0.600,1.000], supports=[4,5,3].
# Point size encodes support. States highlight one bin.

VIZ = "ml-09-06-reliability-curve"

MEAN = [0.188, 0.516, 0.833]
OBS = [0.250, 0.600, 1.000]
SUP = [4, 5, 3]
GAP = ["+0.062", "+0.084", "+0.167"]
NAMES = ["low", "mid", "high"]

PX0, PX1 = 16.0, 64.0
PY0, PY1 = 14.0, 54.0

STATES = {
    "bin-low":  (0, "bin low: mean 0.188 obs 0.250 gap +0.062 (n=4)"),
    "bin-mid":  (1, "bin mid: mean 0.516 obs 0.600 gap +0.084 (n=5)"),
    "bin-high": (2, "bin high: obs 1.000 but n=3 -> do not generalize"),
}


def mapx(v):
    return PX0 + v * (PX1 - PX0)


def mapy(v):
    return PY0 + v * (PY1 - PY0)


def axes(ax):
    # frame + grid
    for g in (0.0, 0.25, 0.5, 0.75, 1.0):
        hairline(ax, mapx(g), PY0, mapx(g), PY1, color=FAINT_FILL, lw=1.2)
        hairline(ax, PX0, mapy(g), PX1, mapy(g), color=FAINT_FILL, lw=1.2)
    hairline(ax, PX0, PY0, PX1, PY0, color=INK, lw=2.4)
    hairline(ax, PX0, PY0, PX0, PY1, color=INK, lw=2.4)
    # identity diagonal
    hairline(ax, mapx(0), mapy(0), mapx(1), mapy(1), color=MUTED, lw=2.0, dashed=True)
    text(ax, mapx(0.86), mapy(0.78), "y = x", size=13, color=MUTED, italic=True)
    # ticks
    for g in (0.0, 0.5, 1.0):
        text(ax, mapx(g), PY0 - 2.6, f"{g:.1f}", size=12, color=MUTED, mono=True)
        text(ax, PX0 - 2.6, mapy(g), f"{g:.1f}", size=12, color=MUTED, mono=True, ha="right")
    text(ax, (PX0 + PX1) / 2, PY0 - 6.2, "mean predicted", size=13, color=MUTED)
    text(ax, PX0 - 1, PY1 + 3.0, "observed fraction", size=13, color=MUTED, ha="left")


def points(ax, active):
    cx = [mapx(m) for m in MEAN]
    cy = [mapy(o) for o in OBS]
    # connecting curve
    for i in range(2):
        hairline(ax, cx[i], cy[i], cx[i + 1], cy[i + 1], color=FAINT, lw=1.8)
    for i in range(3):
        side = 2.0 + SUP[i] * 0.95
        on = (i == active)
        box(ax, cx[i] - side / 2, cy[i] - side / 2, side, side,
            face=PRIMARY_FILL if on else CANVAS,
            edge=PRIMARY if on else FAINT, lw=3.0 if on else 1.8)
        text(ax, cx[i], cy[i], f"n{SUP[i]}", size=12,
             color=PRIMARY if on else MUTED, mono=True)


def panel(ax, active):
    x0, w = 72.0, 50.0
    text(ax, x0, 54.0, "bin support", size=14, color=INK, ha="left")
    cols = ["bin", "mean", "obs", "n"]
    cw = [12, 13, 13, 8]
    hx = x0
    for j, c in enumerate(cols):
        box(ax, hx, 47.0, cw[j], 5.5, face=FAINT_FILL, edge=INK, lw=1.8)
        text(ax, hx + cw[j] / 2, 49.75, c, size=12, color=INK, mono=True)
        hx += cw[j]
    for i in range(3):
        ry = 47.0 - (i + 1) * 5.5
        on = (i == active)
        vals = [NAMES[i], f"{MEAN[i]:.3f}", f"{OBS[i]:.3f}", str(SUP[i])]
        hx = x0
        for j, v in enumerate(vals):
            box(ax, hx, ry, cw[j], 5.5,
                face=PRIMARY_FILL if on else CANVAS,
                edge=PRIMARY if on else FAINT, lw=2.6 if on else 1.4)
            text(ax, hx + cw[j] / 2, ry + 2.75, v, size=12, color=INK,
                 weight="bold" if on else "normal", mono=True)
            hx += cw[j]
    # active detail
    box(ax, x0, 14.0, w, 13.0, face=CANVAS, edge=PRIMARY, lw=2.4)
    text(ax, x0 + 2, 24.0, f"gap = obs - mean = {GAP[active]}", size=13, color=INK, ha="left")
    if active == 2:
        text(ax, x0 + 2, 19.6, "obs 1.000 but support = 3", size=12, color=ORANGE, ha="left")
        text(ax, x0 + 2, 16.4, "small n -> do not generalize", size=12, color=ORANGE, ha="left")
    else:
        text(ax, x0 + 2, 19.6, f"support n = {SUP[active]}", size=12, color=MUTED, ha="left")
        text(ax, x0 + 2, 16.4, "slight over-forecast on the bin", size=12, color=MUTED, ha="left")


def draw(state):
    active, cap = STATES[state]
    f, ax = new_fig()
    title(ax, "Reliability curve and bin support")
    axes(ax)
    points(ax, active)
    panel(ax, active)
    caption(ax, cap)
    save(f, VIZ, state)


for s in STATES:
    draw(s)
