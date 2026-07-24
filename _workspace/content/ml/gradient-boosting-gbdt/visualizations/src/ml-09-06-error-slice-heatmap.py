import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-6-4 · Error slice heatmap + support (from practice cell 2, threshold 0.5).
# Fixed slice results (author fixture scores, UCI real slice columns):
#   age<35      n=19 pos=10 recall=0.800 fpr=0.111  (TP8 FN2 FP1 TN8)
#   age>=35     n= 5 pos= 2 recall=0.500 fpr=0.667  (TP1 FN1 FP2 TN1)
#   complains=0 n=16 pos= 5 recall=0.400 fpr=0.182  (TP2 FN3 FP2 TN9)
#   complains=1 n= 8 pos= 7 recall=1.000 fpr=1.000  (TP7 FN0 FP1 TN0)

VIZ = "ml-09-06-error-slice-heatmap"

ROWS = [
    dict(name="age<35",      n=19, pos=10, rec=0.800, fpr=0.111, tp=8, fn=2, fp=1, tn=8),
    dict(name="age>=35",     n=5,  pos=2,  rec=0.500, fpr=0.667, tp=1, fn=1, fp=2, tn=1),
    dict(name="complains=0", n=16, pos=5,  rec=0.400, fpr=0.182, tp=2, fn=3, fp=2, tn=9),
    dict(name="complains=1", n=8,  pos=7,  rec=1.000, fpr=1.000, tp=7, fn=0, fp=1, tn=0),
]
SMALL_N = 10

STATES = {
    "age-slices":       ([0, 1], "age>=35: n=5 recall 0.500 fpr 0.667 -> small support"),
    "complaint-slices": ([2, 3], "complains=1: recall 1.000 but fpr 1.000, n=8 -> not approvable"),
}

# table geometry
LX, LW = 5.0, 22.0
CX = [27.0, 40.0, 53.0, 68.0]
CW = [13.0, 13.0, 15.0, 15.0]
HEADERS = ["support", "positive", "recall", "FPR"]
TOP = 53.0
HH, RH = 7.0, 9.0


def afill(v):
    return 0.15 + v * 0.85


def draw(state):
    active, cap = STATES[state]
    f, ax = new_fig()
    title(ax, "Error slice heatmap and support")

    # header
    text(ax, LX + LW / 2, TOP - HH / 2, "slice", size=13, color=INK, mono=True)
    for j, h in enumerate(HEADERS):
        box(ax, CX[j], TOP - HH, CW[j], HH, face=FAINT_FILL, edge=INK, lw=2.0)
        text(ax, CX[j] + CW[j] / 2, TOP - HH / 2, h, size=12, color=INK, mono=True)

    for i, r in enumerate(ROWS):
        ry = TOP - HH - (i + 1) * RH
        on = i in active
        small = r["n"] < SMALL_N
        # label cell
        box(ax, LX, ry, LW, RH,
            face=PRIMARY_FILL if on else CANVAS,
            edge=PRIMARY if on else FAINT, lw=2.8 if on else 1.4)
        text(ax, LX + 1.5, ry + RH / 2 + (1.4 if (on and small) else 0),
             r["name"], size=12, color=INK if on else MUTED,
             weight="bold" if on else "normal", mono=True, ha="left")
        if on and small:
            text(ax, LX + 1.5, ry + RH / 2 - 2.6, "small n", size=10,
                 color=ORANGE, mono=True, ha="left")
        # support / positive (counts)
        base_alpha = 1.0 if on else 0.4
        for j, key in enumerate(("n", "pos")):
            box(ax, CX[j], ry, CW[j], RH, face=CANVAS,
                edge=INK if on else FAINT, lw=2.0 if on else 1.2)
            text(ax, CX[j] + CW[j] / 2, ry + RH / 2, str(r[key]), size=14,
                 color=INK if on else MUTED, weight="bold" if on else "normal", mono=True)
        # recall (blue heat)
        box(ax, CX[2], ry, CW[2], RH, face=PRIMARY_FILL, edge=INK if on else FAINT,
            lw=2.0 if on else 1.2, alpha=afill(r["rec"]) * base_alpha)
        text(ax, CX[2] + CW[2] / 2, ry + RH / 2, f"{r['rec']:.3f}", size=13,
             color=INK if on else MUTED, weight="bold" if on else "normal", mono=True)
        # fpr (orange heat)
        box(ax, CX[3], ry, CW[3], RH, face=ORANGE_FILL, edge=INK if on else FAINT,
            lw=2.0 if on else 1.2, alpha=afill(r["fpr"]) * base_alpha)
        text(ax, CX[3] + CW[3] / 2, ry + RH / 2, f"{r['fpr']:.3f}", size=13,
             color=INK if on else MUTED, weight="bold" if on else "normal", mono=True)

    # detail panel (confusion counts for active pair)
    px = 86.0
    text(ax, px, TOP + 1.5, "confusion (thr 0.5)", size=13, color=INK, ha="left", mono=True)
    for k, i in enumerate(active):
        r = ROWS[i]
        by = 34.0 - k * 20.0
        box(ax, px, by, 36.0, 16.0,
            face=CANVAS, edge=PRIMARY, lw=2.4)
        tag = "  small n" if r["n"] < SMALL_N else ""
        text(ax, px + 1.6, by + 12.6, r["name"] + tag, size=12,
             color=ORANGE if r["n"] < SMALL_N else INK, ha="left", mono=True)
        text(ax, px + 1.6, by + 8.4,
             f"TP {r['tp']}  FN {r['fn']}", size=12, color=INK, ha="left", mono=True)
        text(ax, px + 1.6, by + 4.6,
             f"FP {r['fp']}  TN {r['tn']}", size=12, color=INK, ha="left", mono=True)
        text(ax, px + 20.0, by + 8.4,
             f"rec {r['rec']:.2f}", size=12, color=PRIMARY, ha="left", mono=True)
        text(ax, px + 20.0, by + 4.6,
             f"fpr {r['fpr']:.2f}", size=12, color=ORANGE, ha="left", mono=True)

    caption(ax, cap)
    save(f, VIZ, state)


for s in STATES:
    draw(s)
