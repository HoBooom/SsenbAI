import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-07-evidence-chain"

# 7 nodes: (name lines, [version, hash/value, owner]) — fixed example versions.
NODES = [
    (["data", "snapshot"],     ["v26-03", "sha:4c1a", "o:data"]),
    (["feature", "contract"],  ["v7",     "sha:8b2e", "o:ml"]),
    (["model+", "calibrator"], ["v3",     "sha:9f3a", "o:ml"]),
    (["threshold"],            ["v3",     "t=0.50",   "o:ml"]),
    (["serving", "schema"],    ["v5",     "sha:1d7c", "o:svc"]),
    (["monitoring"],           ["v2",     "sha:6e5b", "o:svc"]),
    (["approval"],             ["v1",     "sha:2a0f", "o:rev"]),
]

NW, NH = 13.0, 22.0
NY = 26.0
GAP = 4.4
X0 = 5.3
CENTERS = [X0 + NW / 2 + i * (NW + GAP) for i in range(7)]

MODE_STYLE = {
    "primary": (PRIMARY_FILL, PRIMARY, INK, PRIMARY),
    "orange":  (ORANGE_FILL, ORANGE, INK, ORANGE),
    "neutral": (CANVAS, INK, INK, MUTED),
    "dim":     (FAINT_FILL, FAINT, MUTED, MUTED),
}

STATES = {
    "model-file": {
        "modes": ["dim", "dim", "primary", "dim", "dim", "dim", "dim"],
        "sub": "a single model file is only one node of seven",
        "cap": "model.ubj alone cannot reproduce the churn service",
    },
    "full-bundle": {
        "modes": ["primary"] * 7,
        "sub": "the reproducible bundle = all seven versioned nodes",
        "cap": "version + hash + owner on every node = a replayable decision",
    },
    "threshold-change": {
        "modes": ["dim", "dim", "neutral", "orange", "orange", "dim", "dim"],
        "sub": "same model bytes, changed threshold and feature order",
        "cap": "same sha:9f3a bytes, t 0.50 -> 0.35 flips the decision",
    },
}


def fields_for(i, state):
    if i == 3 and state == "threshold-change":
        return ["v3->v4", "t .50>.35", "o:ml"]
    return NODES[i][1]


def draw_node(ax, i, mode, state):
    face, edge, tcol, ftcol = MODE_STYLE[mode]
    cx = CENTERS[i]
    x = cx - NW / 2
    box(ax, x, NY, NW, NH, face=face, edge=edge, lw=2.8)
    names = NODES[i][0]
    if len(names) == 2:
        text(ax, cx, NY + 19.0, names[0], size=11, color=tcol)
        text(ax, cx, NY + 16.0, names[1], size=11, color=tcol)
    else:
        text(ax, cx, NY + 17.5, names[0], size=11, color=tcol)
    hairline(ax, x + 1.4, NY + 13.6, x + NW - 1.4, NY + 13.6,
             color=edge if mode != "dim" else FAINT)
    f1, f2, f3 = fields_for(i, state)
    text(ax, cx, NY + 10.6, f1, size=8, color=ftcol, mono=True)
    text(ax, cx, NY + 7.4, f2, size=8, color=ftcol, mono=True)
    text(ax, cx, NY + 4.2, f3, size=8, color=ftcol, mono=True)


def frame(state):
    fig, ax = new_fig()
    spec = STATES[state]
    title(ax, "churn service: the evidence chain", sub=spec["sub"])

    modes = spec["modes"]
    for i in range(6):
        x1 = CENTERS[i] + NW / 2
        x2 = CENTERS[i + 1] - NW / 2
        if state == "full-bundle":
            acol = PRIMARY
        elif state == "threshold-change" and i == 3:
            acol = ORANGE
        elif "dim" in (modes[i], modes[i + 1]):
            acol = MUTED
        else:
            acol = INK
        arrow(ax, x1, NY + NH / 2, x2, NY + NH / 2, color=acol, lw=2.6)
        text(ax, (x1 + x2) / 2, NY + NH + 2.4, str(i + 1), size=12, color=MUTED)

    for i in range(7):
        draw_node(ax, i, modes[i], state)

    caption(ax, spec["cap"])
    save(fig, VIZ, state)


for s in ("model-file", "full-bundle", "threshold-change"):
    frame(s)
