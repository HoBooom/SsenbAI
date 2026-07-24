import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-07-manifest-checksum"

MANIFEST_SHA = "sha256:9f3a..."
MANIFEST_FIELDS = [
    "framework: xgboost==2.0.3",
    "objective: binary:logistic",
    "best_iteration: 41",
    "feature_order: [4 cols]",
    "threshold: 0.50",
    "model_sha: " + MANIFEST_SHA,
]
STATES = {
    "match": {
        "model_sha": MANIFEST_SHA, "acol": PRIMARY, "afill": PRIMARY_FILL,
        "verify": "MATCH", "mark": "== ok",
        "status": ["deploy: OK", "canary: pass", "rollback: v11"],
        "sub": "manifest checksum equals the model checksum",
        "cap": "matched checksum lets canary and score comparison proceed",
    },
    "mismatch": {
        "model_sha": "sha256:7b0e...", "acol": ORANGE, "afill": ORANGE_FILL,
        "verify": "MISMATCH", "mark": "!= fail",
        "status": ["deploy: STOP", "canary: block", "rollback: n/a"],
        "sub": "manifest checksum disagrees with the model checksum",
        "cap": "manifest != checksum -> reject deploy before comparing scores",
    },
}

SIDE_CARDS = [
    ("calibrator", "isotonic v3", 46.0),
    ("threshold", "v3   t=0.50", 30.5),
    ("schema", "response v5", 15.0),
]


def wbadge(ax, x, y, s, face, size=14):
    badge(ax, x, y, s, face=face, size=size, pad_w=1.22 * len(s) + 3.0)


def frame(state):
    fig, ax = new_fig()
    spec = STATES[state]
    acol, afill = spec["acol"], spec["afill"]
    title(ax, "manifest bound to the model checksum", sub=spec["sub"])

    # model artifact card (top-left)
    box(ax, 6.0, 46.0, 64.0, 11.0, face=afill, edge=acol, lw=2.8)
    text(ax, 38.0, 53.6, "model.ubj  (XGBoost JSON / UBJ)", size=12.5, color=INK)
    text(ax, 38.0, 49.0, spec["model_sha"], size=13, color=acol, mono=True)

    # manifest card (bottom-left)
    box(ax, 6.0, 13.0, 64.0, 28.0, face=CANVAS, edge=INK, lw=2.8)
    text(ax, 38.0, 37.6, "manifest.json", size=14, color=INK)
    hairline(ax, 9.0, 35.2, 67.0, 35.2, color=FAINT)
    for j, s in enumerate(MANIFEST_FIELDS):
        fc = acol if s.startswith("model_sha") else INK
        text(ax, 12.0, 32.0 - j * 3.4, s, size=11, color=fc, ha="left", mono=True)

    # verify link between manifest sha and model checksum
    arrow(ax, 38.0, 41.4, 38.0, 45.6, color=acol, lw=2.8)
    wbadge(ax, 55.0, 43.5, spec["verify"], face=acol)
    text(ax, 22.0, 43.5, spec["mark"], size=12, color=acol, mono=True)

    # side context cards (right)
    for name, val, y in SIDE_CARDS:
        box(ax, 76.0, y, 46.0, 11.0, face=CANVAS, edge=FAINT, lw=2.4)
        text(ax, 99.0, y + 7.4, name, size=12.5, color=MUTED)
        text(ax, 99.0, y + 3.2, val, size=12, color=INK, mono=True)

    # status row
    xs = [26.0, 64.0, 102.0]
    for xc, s in zip(xs, spec["status"]):
        wbadge(ax, xc, 8.4, s, face=acol if state == "mismatch" else PRIMARY)

    caption(ax, spec["cap"])
    save(fig, VIZ, state)


for s in ("match", "mismatch"):
    frame(s)
