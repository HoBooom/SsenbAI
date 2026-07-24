"""output-conversion-info-loss — converting number -> class -> rank drops information
at each step.
Three customers with amounts 120, 45, 0. A staircase flow of three steps; the active state
highlights that step, and beside it lists what info was discarded.
3 states:
  amount : raw amounts 120 / 45 / 0            (regression, full information).
  class  : threshold (>=40) -> BUY / NO         (amount differences lost).
  rank   : sort -> #1 / #2 / #3                 (score gaps and absolute units lost).
Each 1280x720, no Hangul, deterministic.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams["font.family"] = "DejaVu Sans"

OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/output-conversion-info-loss"
os.makedirs(OUT, exist_ok=True)

CUST = [("Ca", 120), ("Cb", 45), ("Cc", 0)]
THRESH = 40


def canvas():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1280); ax.set_ylim(0, 720)
    ax.set_facecolor(CANVAS); ax.axis("off")
    return f, ax


def save(f, name):
    p = os.path.join(OUT, name)
    f.savefig(p, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    print("saved", p)


def box(ax, x, y, w, h, edge, face, lw=2.4):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=2))


# staircase step geometry: 3 steps descending left->right
STEPS = [
    ("amount", "AMOUNT", "regression"),
    ("class",  "CLASS",  "classification"),
    ("rank",   "RANK",   "ranking"),
]
STEP_X = [70, 470, 870]
STEP_Y = [430, 300, 170]   # descending staircase
STEP_W, STEP_H = 340, 250


def cell_values(step):
    if step == "amount":
        return [("%d GBP" % amt) for _, amt in CUST]
    if step == "class":
        return [("BUY" if amt >= THRESH else "NO") for _, amt in CUST]
    # rank
    order = sorted(CUST, key=lambda c: -c[1])
    rankmap = {c[0]: i + 1 for i, c in enumerate(order)}
    return [("#%d" % rankmap[cid]) for cid, _ in CUST]


DISCARD = {
    "amount": "keeps full value",
    "class":  "lost: 120 vs 45 gap  (both -> BUY)",
    "rank":   "lost: units & gaps  (only order left)",
}


def render(active):
    f, ax = canvas()
    ax.text(640, 686, "number -> class -> rank : information drops each step",
            ha="center", va="center", fontsize=24, fontweight="bold", color=INK)

    for (skey, stitle, ssub), sx, sy in zip(STEPS, STEP_X, STEP_Y):
        on = (skey == active)
        edge = PRIMARY if on else FAINT
        face = "#f2f7fd" if on else "#ffffff"
        tcol = INK if on else FAINT
        # step panel
        box(ax, sx, sy, STEP_W, STEP_H, edge, face, lw=(3.2 if on else 1.8))
        ax.text(sx + 18, sy + STEP_H - 30, stitle, ha="left", va="center", fontsize=19,
                fontweight="bold", color=(PRIMARY if on else FAINT))
        ax.text(sx + 18, sy + STEP_H - 58, ssub, ha="left", va="center", fontsize=13,
                color=(MUTED if on else FAINT))
        vals = cell_values(skey)
        ry = sy + STEP_H - 96
        for (cid, amt), v in zip(CUST, vals):
            ax.text(sx + 26, ry, cid, ha="left", va="center", fontsize=15,
                    fontweight="bold", color=tcol)
            vcol = tcol
            if on and skey == "class":
                vcol = PRIMARY if v == "BUY" else ORANGE
            box(ax, sx + 150, ry - 20, 150, 40, (edge if on else FAINT),
                (PRIMARY_FILL if on else "#ffffff"), lw=(2.6 if on else 1.4))
            ax.text(sx + 225, ry, v, ha="center", va="center", fontsize=17,
                    fontweight="bold", color=vcol)
            ry -= 52
        # discarded-info note under active step
        if on:
            ax.text(sx + STEP_W / 2, sy - 26, DISCARD[skey], ha="center", va="center",
                    fontsize=14, fontweight="bold", color=ORANGE)

    # staircase connector arrows between step panels
    for i in range(2):
        x0 = STEP_X[i] + STEP_W
        y0 = STEP_Y[i] + STEP_H / 2
        x1 = STEP_X[i + 1]
        y1 = STEP_Y[i + 1] + STEP_H / 2
        arr = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=22,
                              linewidth=2.6, color=INK, zorder=1)
        ax.add_patch(arr)
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 18, "convert", ha="center", va="center",
                fontsize=12, color=MUTED, fontweight="bold")
    save(f, active + ".webp")


for st in ["amount", "class", "rank"]:
    render(st)
