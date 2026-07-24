import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-6-1 · Common review grid for three GBDT candidates.
# rows = XGBoost / LightGBM / CatBoost, cols = data/metric/compute/artifact/risk.
# States highlight one deliberation axis column. All numbers/text hardcoded ASCII.

VIZ = "ml-09-06-common-review-grid"

CANDIDATES = ["XGBoost", "LightGBM", "CatBoost"]
AXES = ["data", "metric", "compute", "artifact", "risk"]
CONTRACTS = {
    "XGBoost":  ["missing route", "2nd-order",     "hist+exact",    "stable IO",   "tune budget"],
    "LightGBM": ["sparse ok",     "leaf-wise",     "histogram",     "cat support", "deep overfit"],
    "CatBoost": ["category",      "ordered stats", "ordered boost", "cat mapping", "train time"],
}

# state -> active axis column index + caption
STATES = {
    "axis-data":    (0, "compare on a common split -> advantage becomes evidence"),
    "axis-compute": (2, "same hardware budget -> compute claims are comparable"),
    "axis-risk":    (4, "same early-stop metric -> risk contracts are comparable"),
}

LABEL_X, LABEL_W = 7.0, 17.0
COL_X0, COL_W = 24.0, 19.0
TOP = 54.0
HEAD_H, ROW_H = 7.0, 12.0


def draw(state):
    active, cap = STATES[state]
    f, ax = new_fig()
    title(ax, "Common review grid", sub="official design contract, not a speed ranking")

    # header row
    text(ax, LABEL_X + LABEL_W / 2, TOP - HEAD_H / 2, "library",
         size=13, color=INK)
    for j, axis in enumerate(AXES):
        cx = COL_X0 + j * COL_W
        on = (j == active)
        box(ax, cx, TOP - HEAD_H, COL_W, HEAD_H,
            face=PRIMARY if on else FAINT_FILL,
            edge=PRIMARY if on else INK, lw=2.2)
        text(ax, cx + COL_W / 2, TOP - HEAD_H / 2, axis, size=13,
             color="#ffffff" if on else INK, mono=True)

    # body rows
    for i, cand in enumerate(CANDIDATES):
        ry = TOP - HEAD_H - (i + 1) * ROW_H
        box(ax, LABEL_X, ry, LABEL_W, ROW_H, face=FAINT_FILL, edge=INK, lw=2.2)
        text(ax, LABEL_X + LABEL_W / 2, ry + ROW_H / 2, cand, size=14, color=INK)
        for j, val in enumerate(CONTRACTS[cand]):
            cx = COL_X0 + j * COL_W
            on = (j == active)
            box(ax, cx, ry, COL_W, ROW_H,
                face=PRIMARY_FILL if on else CANVAS,
                edge=PRIMARY if on else FAINT,
                lw=2.8 if on else 1.6)
            text(ax, cx + COL_W / 2, ry + ROW_H / 2, val, size=12,
                 color=INK, weight="bold" if on else "normal", mono=True)

    caption(ax, cap)
    save(f, VIZ, state)


for s in STATES:
    draw(s)
