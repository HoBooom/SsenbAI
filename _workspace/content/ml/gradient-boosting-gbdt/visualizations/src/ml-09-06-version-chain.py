import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-6-5 · Version chain: base model -> calibrator -> threshold/budget -> slice report -> approval.
# Hash-labeled edges. States highlight one node with its inputs/outputs/retrigger.
# All version IDs + partition hashes hardcoded (no external state).

VIZ = "ml-09-06-version-chain"

NODES = [
    ("base model",   "xgb@v3",      "data:9a1f"),
    ("calibrator",   "isotonic@v2", "cal:4c7e"),
    ("threshold",    "thr@v5",      "budget:1k"),
    ("slice report", "slice@v4",    "sql:7b20"),
    ("approval",     "sign@v1",     "owner:risk"),
]
EDGES = ["score:8d2a", "prob:5f10", "topk:0.15", "report:c93d"]

DETAIL = [
    ("in  : train part data:9a1f",  "out : raw score score:8d2a",  "retrigger: data drift"),
    ("in  : cal part cal:4c7e",     "out : prob prob:5f10",        "retrigger: prob shift"),
    ("in  : val budget:1k/day",     "out : action topk:0.15",      "retrigger: cost change"),
    ("in  : slice sql:7b20",        "out : report report:c93d",    "retrigger: new product"),
]

STATES = {
    "model":      (0, "base model xgb@v3 -> raw score; retrain on data drift"),
    "calibrator": (1, "calibrator isotonic@v2 needs its own fit partition"),
    "threshold":  (2, "same model file, new threshold -> new target / slice error / cost"),
    "slice":      (3, "slice@v4 sql:7b20 -> report; redefine on new product"),
}

NW, NH, NY = 20.0, 11.0, 38.0
XS = [4.0 + i * 25.0 for i in range(5)]   # 4,29,54,79,104
CY = NY + NH / 2


def draw(state):
    active, cap = STATES[state]
    f, ax = new_fig()
    title(ax, "Model / calibrator / threshold / slice version chain")

    # edges with hash labels
    for i in range(4):
        x1 = XS[i] + NW
        x2 = XS[i + 1]
        on = (i == active or i == active - 1)
        arrow(ax, x1, CY, x2, CY, color=PRIMARY if on else INK,
              lw=2.8 if on else 2.2, ms=15)
        text(ax, (x1 + x2) / 2, 53.5, EDGES[i], size=11,
             color=PRIMARY if on else MUTED, mono=True)

    # nodes
    for i, (role, vid, ph) in enumerate(NODES):
        on = (i == active)
        term = (i == 4)
        box(ax, XS[i], NY, NW, NH,
            face=PRIMARY_FILL if on else (FAINT_FILL if term else CANVAS),
            edge=PRIMARY if on else INK, lw=3.0 if on else 2.4)
        text(ax, XS[i] + NW / 2, NY + NH - 3.0, role, size=12, color=INK)
        text(ax, XS[i] + NW / 2, NY + NH / 2 - 0.5, vid, size=12,
             color=PRIMARY if on else INK, mono=True)
        text(ax, XS[i] + NW / 2, NY + 2.6, ph, size=10, color=MUTED, mono=True)

    # detail panel for active node (approval is terminal -> not a selectable state)
    box(ax, 6.0, 12.0, 116.0, 20.0, face=CANVAS, edge=PRIMARY, lw=2.4)
    role = NODES[active][0]
    vid = NODES[active][1]
    text(ax, 9.0, 28.0, f"selected: {role}  ({vid})", size=14, color=PRIMARY, ha="left")
    d = DETAIL[active]
    text(ax, 9.0, 23.2, d[0], size=12, color=INK, ha="left", mono=True)
    text(ax, 9.0, 19.4, d[1], size=12, color=INK, ha="left", mono=True)
    text(ax, 9.0, 15.6, d[2], size=12, color=ORANGE, ha="left", mono=True)

    caption(ax, cap)
    save(f, VIZ, state)


for s in STATES:
    draw(s)
