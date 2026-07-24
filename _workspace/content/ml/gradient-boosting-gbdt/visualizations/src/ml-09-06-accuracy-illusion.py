import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-6-2 · Accuracy illusion under class imbalance.
# 3150 dots (495 churn positives), confusion matrix + accuracy/recall/precision.
# Fixed UCI counts: total 3150, positive 495, negative 2655 (15.7%).

VIZ = "ml-09-06-accuracy-illusion"

TOTAL, POS, NEG = 3150, 495, 2655
N_COLS, N_ROWS = 70, 45            # 70*45 = 3150
POS_COLS = 11                      # 11 cols * 45 rows = 495 positives (last 11 columns)

# grid area
GX0, GX1 = 6.0, 58.0
GY0, GY1 = 12.0, 53.0
COLSTEP = (GX1 - GX0) / N_COLS
ROWSTEP = (GY1 - GY0) / N_ROWS
SIDE = 0.52

# fixed plausible confusion matrices (hardcoded)
# all-negative: predict 0 for everyone -> TP0 FN495 FP0 TN2655
# threshold-0.5: TP300 FN195 FP250 TN2405 (TP+FN=495, FP+TN=2655)
STATES = {
    "all-negative": dict(tp=0,   fn=495, fp=0,   tn=2655,
                         acc="0.843", rec="0.000", prec="n/a",
                         cap="all-negative: acc 0.843 high, recall 0.000 -> finds no churner"),
    "threshold-0.5": dict(tp=300, fn=195, fp=250, tn=2405,
                          acc="0.859", rec="0.606", prec="0.545",
                          cap="threshold 0.5: acc 0.859, recall 0.606, precision 0.545"),
}


def dots(ax):
    for c in range(N_COLS):
        is_pos = c >= (N_COLS - POS_COLS)
        col = ORANGE if is_pos else FAINT
        cx = GX0 + (c + 0.5) * COLSTEP
        for r in range(N_ROWS):
            cy = GY1 - (r + 0.5) * ROWSTEP
            box(ax, cx - SIDE / 2, cy - SIDE / 2, SIDE, SIDE,
                face=col, edge=col, lw=0.0)


def legend(ax):
    box(ax, 8, 55.4, 2.2, 2.2, face=ORANGE, edge=ORANGE, lw=0)
    text(ax, 11.5, 56.5, "churn 495", size=13, color=INK, ha="left")
    box(ax, 33, 55.4, 2.2, 2.2, face=FAINT, edge=FAINT, lw=0)
    text(ax, 36.5, 56.5, "stay 2655", size=13, color=INK, ha="left")


def matrix(ax, d):
    # 2x2 : cols pred+/pred-, rows act+/act-
    xp1, xp0, cw = 80.0, 97.0, 17.0
    ya1, ya0, ch = 41.0, 31.0, 9.0
    text(ax, xp1 + cw / 2, ya1 + ch + 2.4, "pred +", size=13, color=MUTED, mono=True)
    text(ax, xp0 + cw / 2, ya1 + ch + 2.4, "pred -", size=13, color=MUTED, mono=True)
    text(ax, xp1 - 3.6, ya1 + ch / 2, "act +", size=13, color=MUTED, mono=True, ha="right")
    text(ax, xp1 - 3.6, ya0 + ch / 2, "act -", size=13, color=MUTED, mono=True, ha="right")

    cells = [
        (xp1, ya1, "TP", d["tp"], PRIMARY_FILL, PRIMARY),
        (xp0, ya1, "FN", d["fn"], ORANGE_FILL, ORANGE),
        (xp1, ya0, "FP", d["fp"], ORANGE_FILL, ORANGE),
        (xp0, ya0, "TN", d["tn"], FAINT_FILL, INK),
    ]
    for x, y, lab, val, face, edge in cells:
        box(ax, x, y, cw, ch, face=face, edge=edge, lw=2.4)
        text(ax, x + cw / 2, y + ch / 2 + 1.6, lab, size=13, color=edge, mono=True)
        text(ax, x + cw / 2, y + ch / 2 - 2.2, str(val), size=17, color=INK)


def metrics(ax, d):
    xs = [76.0, 92.0, 108.0]
    mw = 14.0
    items = [("accuracy", d["acc"]), ("recall", d["rec"]), ("precision", d["prec"])]
    for x, (name, val) in zip(xs, items):
        hi = (name == "recall")
        box(ax, x, 15.0, mw, 10.0,
            face=PRIMARY_FILL if hi else CANVAS,
            edge=PRIMARY if hi else INK, lw=2.4)
        text(ax, x + mw / 2, 22.0, name, size=12, color=MUTED, mono=True)
        text(ax, x + mw / 2, 17.6, val, size=18, color=INK)


def draw(state):
    d = STATES[state]
    f, ax = new_fig()
    title(ax, "Accuracy illusion (churn 15.7%)")
    legend(ax)
    dots(ax)
    box(ax, GX0 - 1, GY0 - 1, (GX1 - GX0) + 2, (GY1 - GY0) + 2,
        face="none", edge=FAINT, lw=1.6)
    matrix(ax, d)
    metrics(ax, d)
    caption(ax, d["cap"])
    save(f, VIZ, state)


for s in STATES:
    draw(s)
