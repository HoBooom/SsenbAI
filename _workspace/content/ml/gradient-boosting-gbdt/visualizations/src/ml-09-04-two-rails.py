import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-04-two-rails"

CATS = ["payg", "contract", "payg", "vip", "payg", "contract"]
Y = [1, 0, 0, 1, 1, 1]
CUR = 4                       # current row index (payg), prefix boundary before it
PRIOR_PAYG = [0, 2]          # same-category rows above current
PREFIX = [0, 1, 2, 3]        # all rows above current

PITCH = 17.7
CELL_W = 15.7
CELL_H = 10.0
CELL_Y0 = 35.0
CELL_CY = CELL_Y0 + CELL_H / 2
BOUND_X = 12 + 4 * PITCH      # 82.8


def cx_of(i):
    return 12 + i * PITCH + CELL_W / 2


def cross(ax, cx, cy, s=1.5, color=ORANGE, lw=3.0):
    hairline(ax, cx - s, cy - s, cx + s, cy + s, color=color, lw=lw)
    hairline(ax, cx - s, cy + s, cx + s, cy - s, color=color, lw=lw)


def node(ax, cx, cy, w, h, s, active, lines2=None):
    edge = PRIMARY if active else FAINT
    fill = PRIMARY_FILL if active else CANVAS
    tcol = INK if active else MUTED
    box(ax, cx - w / 2, cy - h / 2, w, h, face=fill, edge=edge,
        lw=2.6 if active else 1.8)
    if lines2 is None:
        text(ax, cx, cy, s, size=13, color=tcol, mono=True)
    else:
        text(ax, cx, cy + 1.6, s, size=12, color=tcol, mono=True)
        text(ax, cx, cy - 1.8, lines2, size=12, color=tcol, mono=True)


def render(state):
    top_on = state == "ordered-statistics"
    bot_on = state == "ordered-boosting"
    f, ax = new_fig()
    if top_on:
        sub = "top rail active: category -> ordered CTR (prior rows only)"
    else:
        sub = "bottom rail active: prefix model -> gradient -> tree"
    title(ax, "Two rails of ordering: statistics and boosting", sub=sub)

    # ---- shared row strip ----
    for i in range(6):
        cx = cx_of(i)
        if i == CUR:
            fill, edge, lw = ORANGE_FILL, ORANGE, 3.0
        elif i > CUR:
            fill, edge, lw = CANVAS, FAINT, 1.8
        elif (top_on and i in PRIOR_PAYG) or (bot_on and i in PREFIX):
            fill, edge, lw = PRIMARY_FILL, PRIMARY, 2.6
        else:
            fill, edge, lw = CANVAS, INK, 2.0
        box(ax, cx - CELL_W / 2, CELL_Y0, CELL_W, CELL_H, face=fill, edge=edge, lw=lw)
        text(ax, cx, CELL_CY + 3.0, f"r{i + 1}", size=10, color=MUTED)
        text(ax, cx, CELL_CY, CATS[i], size=12, mono=True)
        text(ax, cx, CELL_CY - 3.2, f"y={Y[i]}", size=10,
             color=ORANGE if Y[i] == 1 else INK)

    # prefix boundary
    hairline(ax, BOUND_X, 15.5, BOUND_X, 47.0, color=MUTED, lw=2.2, dashed=True)
    text(ax, BOUND_X - 1.5, 31.5, "prefix", size=11, color=MUTED, ha="right")
    text(ax, BOUND_X + 1.5, 31.5, "current ->", size=11, color=ORANGE, ha="left")

    # ---- TOP rail: category -> CTR ----
    ctr_cx, ctr_cy = cx_of(CUR), 52.5
    node(ax, ctr_cx, ctr_cy, 30, 7, "CTR = 0.500", top_on)
    tc = PRIMARY if top_on else FAINT
    for j in PRIOR_PAYG:
        arrow(ax, cx_of(j), CELL_Y0 + CELL_H, ctr_cx - 9, ctr_cy - 3.5,
              color=tc, lw=1.8 if top_on else 1.3, ms=11)
    arrow(ax, ctr_cx, ctr_cy - 3.5, ctr_cx, CELL_Y0 + CELL_H + 0.5,
          color=tc, lw=2.2 if top_on else 1.3, ms=12)
    # forbidden self-label into CTR
    if top_on:
        hairline(ax, ctr_cx + CELL_W / 2 - 1, CELL_CY + 1, ctr_cx + 12,
                 ctr_cy - 2, color=ORANGE, lw=1.8, dashed=True)
        cross(ax, ctr_cx + 10, (CELL_CY + ctr_cy) / 2)
        text(ax, ctr_cx + 12, ctr_cy - 4.0, "own y blocked", size=10,
             color=ORANGE, ha="left")

    # ---- BOTTOM rail: prefix model -> gradient -> tree ----
    C = (40, 21); D = (78, 21); E = (106, 21)
    node(ax, C[0], C[1], 34, 8.5, "prefix model", bot_on, lines2="(rows 1-4)")
    node(ax, D[0], D[1], 22, 8.5, "gradient", bot_on, lines2="g for r5")
    node(ax, E[0], E[1], 18, 8.5, "tree", bot_on)
    bc = PRIMARY if bot_on else FAINT
    arrow(ax, C[0] + 17, C[1], D[0] - 11, D[1], color=bc,
          lw=2.2 if bot_on else 1.3, ms=12)
    arrow(ax, D[0] + 11, D[1], E[0] - 9, E[1], color=bc,
          lw=2.2 if bot_on else 1.3, ms=12)
    # prefix rows feed the model
    arrow(ax, cx_of(1), CELL_Y0, C[0] + 4, C[1] + 4.3, color=bc,
          lw=1.8 if bot_on else 1.3, ms=11)
    # current row feeds the gradient (allowed)
    arrow(ax, cx_of(CUR), CELL_Y0, D[0], D[1] + 4.3, color=bc,
          lw=1.8 if bot_on else 1.3, ms=11)
    # forbidden: current label into the model
    if bot_on:
        hairline(ax, cx_of(CUR) - 3, CELL_Y0, C[0] + 10, C[1] + 4.3,
                 color=ORANGE, lw=1.8, dashed=True)
        cross(ax, (cx_of(CUR) + C[0]) / 2 - 2, (CELL_Y0 + C[1] + 4.3) / 2)
        text(ax, 58, 30.5, "own y not in model", size=10, color=ORANGE)

    if top_on:
        caption(ax, "ordered statistics: current row's CTR uses only prior same-category rows, not its own y")
    else:
        caption(ax, "ordered boosting: a prefix-trained model makes the gradient; current y never trains its own scorer")
    save(f, VIZ, state)


for s in ["ordered-statistics", "ordered-boosting"]:
    render(s)
