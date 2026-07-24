import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-04-combination-grid"
MIN_SUPPORT = 5

# interior[row][col] = (support, rate|None). None => rare (below min support)
INTERIOR = [
    [(40, 0.30), (12, 0.22), (2, None)],    # payg  x app/store/agent
    [(25, 0.10), (1, None), (8, 0.18)],     # contract
]
MARGIN_COL = [(54, 0.28), (37, 0.12)]        # tariff-only per row
MARGIN_ROW = [(65, 0.22), (13, 0.21), (10, 0.17)]  # channel-only per col

CH = ["app", "store", "agent"]
TAR = ["payg", "contract"]

CW, CHT = 22.0, 12.0
COLX = [26, 48, 70, 92]        # app, store, agent, T-only
ROWTOP = [52, 39, 26]          # payg, contract, ch-only
COLC = [x + CW / 2 for x in COLX]
ROWC = [y - CHT / 2 for y in ROWTOP]


def simple_hatch(ax, x, y, w, h, color=ORANGE, lw=1.4, step=3.5):
    # 45-degree lines clipped to the cell rectangle (drawn under the box edge)
    x1 = x - h
    while x1 < x + w:
        pxa = max(x, x1)
        pxb = min(x + w, x1 + h)
        if pxb > pxa:
            hairline(ax, pxa, y + (pxa - x1), pxb, y + (pxb - x1),
                     color=color, lw=lw)
        x1 += step


def cell(ax, cx, cy, supp, rate, active, rare):
    if rare and active:
        fill, edge, lw = "none", ORANGE, 2.8
    elif active:
        fill, edge, lw = PRIMARY_FILL, PRIMARY, 2.8
    else:
        fill, edge, lw = CANVAS, FAINT, 1.8
    box(ax, cx - CW / 2, cy - CHT / 2, CW, CHT, face=fill, edge=edge, lw=lw)
    if rare and active:
        simple_hatch(ax, cx - CW / 2, cy - CHT / 2, CW, CHT)
    tcol = INK if active else MUTED
    text(ax, cx, cy + 2.2, f"n={supp}", size=13, mono=True, color=tcol)
    if rate is None:
        text(ax, cx, cy - 2.4, "no rule", size=12, color=ORANGE if active else FAINT)
    else:
        text(ax, cx, cy - 2.4, f"{rate:.2f}", size=13, mono=True,
             color=PRIMARY if active else MUTED)


def render(state):
    combo = state == "combination"
    f, ax = new_fig()
    if combo:
        sub = "combination: tariff x channel -- interaction shows, but rare cells appear"
    else:
        sub = "single feature: tariff-only and channel-only margins, all high support"
    title(ax, "Category combinations: interaction vs sparse cells", sub=sub)

    # column headers
    heads = ["app", "store", "agent", "T-only"]
    for j, h in enumerate(heads):
        marg = j == 3
        hcol = PRIMARY if (marg and not combo) or (not marg and combo) else MUTED
        text(ax, COLC[j], 54.5, h, size=13, color=hcol)
    # row labels
    rlabs = ["payg", "contract", "ch-only"]
    for i, lab in enumerate(rlabs):
        marg = i == 2
        rcol = PRIMARY if (marg and not combo) or (not marg and combo) else MUTED
        text(ax, 22, ROWC[i], lab, size=13, color=rcol, ha="right")

    # interior 2x3 (combination active)
    for i in range(2):
        for j in range(3):
            supp, rate = INTERIOR[i][j]
            rare = supp < MIN_SUPPORT
            cell(ax, COLC[j], ROWC[i], supp, rate, active=combo, rare=rare)
    # margin col (tariff-only) rows 0,1 (single-feature active)
    for i in range(2):
        supp, rate = MARGIN_COL[i]
        cell(ax, COLC[3], ROWC[i], supp, rate, active=not combo, rare=False)
    # margin row (channel-only) cols 0,1,2
    for j in range(3):
        supp, rate = MARGIN_ROW[j]
        cell(ax, COLC[j], ROWC[2], supp, rate, active=not combo, rare=False)
    # corner blank
    box(ax, COLX[3], ROWTOP[2] - CHT, CW, CHT, face=FAINT_FILL, edge=FAINT, lw=1.6)
    text(ax, COLC[3], ROWC[2], "--", size=13, color=FAINT)

    if combo:
        # min-support legend with hatch swatch
        simple_hatch(ax, 14, 7.4, 6, 5)
        box(ax, 14, 7.4, 6, 5, face="none", edge=ORANGE, lw=2.2)
        text(ax, 23, 9.9, f"support < {MIN_SUPPORT}  =  hatched, not promoted to a rule",
             size=12, color=ORANGE, ha="left")
        caption(ax, "interaction shows (payg-app 0.30 vs contract-app 0.10), but support 1-2 cells stay non-rules")
    else:
        caption(ax, "single features keep large support -- start here before splitting into sparse combinations")
    save(f, VIZ, state)


for s in ["single-feature", "combination"]:
    render(s)
