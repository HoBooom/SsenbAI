import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-04-full-vs-prefix-mean"

# Fixed fixture (practice 1)
CATS = ["payg", "contract", "payg", "vip", "payg", "contract"]
Y = [1, 0, 0, 1, 1, 1]
ORDERED = [0.500, 0.500, 0.750, 0.500, 0.500, 0.250]
FULL = {"contract": 0.500, "payg": 0.667, "vip": 1.000}

# same-category prior rows (rows strictly above with same category)
PRIORS = []
for i in range(6):
    PRIORS.append([j for j in range(i) if CATS[j] == CATS[i]])

# columns
RN_C = 12.5
CAT_C = 28.5
LAB_C = 47.0
LAB_X1 = 54.0
ENC_X0 = 88.0
ENC_C = 102.0
ENC_W = 28.0

COLS = [(8, 9, RN_C, "row"), (17, 23, CAT_C, "category"),
        (40, 14, LAB_C, "y"), (ENC_X0, ENC_W, ENC_C, "encoding")]

HEAD_TOP = 54.0
ROW_H = 6.3


def row_center(i):
    return 44.55 - i * ROW_H


def cross(ax, cx, cy, s=1.7, color=ORANGE, lw=3.2):
    hairline(ax, cx - s, cy - s, cx + s, cy + s, color=color, lw=lw)
    hairline(ax, cx - s, cy + s, cx + s, cy - s, color=color, lw=lw)


def render(state):
    f, ax = new_fig()
    if state == "full-mean":
        sub = "state: full mean -- every row gets the pooled category mean"
    else:
        sub = "state: prefix only -- each row sees only the rows above it"
    title(ax, "Full category mean vs prefix-only ordered statistic", sub=sub)

    # header cells
    for x0, w, cx, name in COLS:
        box(ax, x0, HEAD_TOP - ROW_H, w, ROW_H, face=FAINT_FILL, lw=2.4)
        text(ax, cx, HEAD_TOP - ROW_H / 2, name, size=15)

    # body rows
    for i in range(6):
        cy = row_center(i)
        top = cy + ROW_H / 2
        # row number
        box(ax, 8, top - ROW_H, 9, ROW_H, lw=2.0)
        text(ax, RN_C, cy, str(i + 1), size=15, color=MUTED)
        # category
        cat_fill = PRIMARY_FILL if CATS[i] == "payg" else CANVAS
        box(ax, 17, top - ROW_H, 23, ROW_H, face=cat_fill, lw=2.0)
        text(ax, CAT_C, cy, CATS[i], size=15, mono=True)
        # label y
        box(ax, 40, top - ROW_H, 14, ROW_H, lw=2.0)
        text(ax, LAB_C, cy, str(Y[i]), size=15,
             color=ORANGE if Y[i] == 1 else INK)
        # encoding
        if state == "full-mean":
            val = FULL[CATS[i]]
        else:
            val = ORDERED[i]
        enc_fill = PRIMARY_FILL if CATS[i] == "payg" else CANVAS
        box(ax, ENC_X0, top - ROW_H, ENC_W, ROW_H, face=enc_fill, lw=2.2)
        text(ax, ENC_C, cy, f"{val:.3f}", size=16, mono=True, color=PRIMARY)

    if state == "prefix-only":
        # connecting arrows from prior same-category label cells to encoding
        for i in range(6):
            cyi = row_center(i)
            for j in PRIORS[i]:
                cyj = row_center(j)
                arrow(ax, LAB_X1 + 1, cyj, ENC_X0 - 1, cyi,
                      color=PRIMARY, lw=1.5, ms=11)
        # row 0 forbidden self-label link
        cy0 = row_center(0)
        hairline(ax, LAB_X1 + 1, cy0, ENC_X0 - 1, cy0, color=ORANGE,
                 lw=2.2, dashed=True)
        cross(ax, (LAB_X1 + ENC_X0) / 2, cy0)
        text(ax, 71, cy0 + 4.4, "self-label blocked", size=12, color=ORANGE)
        text(ax, 71, cy0 - 4.4, "uses prior a=0.5", size=12, color=MUTED)
        caption(ax, "ordered stat uses only rows ABOVE -- row 1 payg gets prior 0.5, not its own label 1")
    else:  # full-mean
        # pooled connector across payg rows (0,2,4) on left of encoding
        payg = [0, 2, 4]
        xrail = 84.0
        hairline(ax, xrail, row_center(payg[0]), xrail, row_center(payg[-1]),
                 color=PRIMARY, lw=2.2)
        for i in payg:
            hairline(ax, xrail, row_center(i), ENC_X0 - 0.5, row_center(i),
                     color=PRIMARY, lw=1.6)
        # row 0 own label is inside the pool -> leak
        cy0 = row_center(0)
        arrow(ax, LAB_X1 + 1, cy0, xrail - 0.5, cy0, color=ORANGE,
              lw=2.0, ms=11, dashed=True)
        cross(ax, 70, cy0)
        text(ax, 70, cy0 + 4.4, "own y=1 inside pool", size=12, color=ORANGE)
        text(ax, 69, row_center(3), "payg pool = 0.667", size=12,
             color=MUTED)
        caption(ax, "full mean pools ALL payg rows including this one -- own label leaks into 0.667")

    save(f, VIZ, state)


for s in ["full-mean", "prefix-only"]:
    render(s)
