"""one-request-three-outputs — model type is chosen by the OUTPUT the consumer needs.
Central "Campaign prep" request card branches to one of three output screens.
Selected branch bold (PRIMARY), the other two faint (FAINT). 3 states.
Frames: number.webp, class-prob.webp, ranking.webp  (each exactly 1280x720, no Hangul).
Deterministic: all content hardcoded.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams["font.family"] = "DejaVu Sans"

OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/one-request-three-outputs"
os.makedirs(OUT, exist_ok=True)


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


# three output branches: (state_key, header, content lines)
BRANCHES = [
    ("number",     "REGRESSION",     ["Expected demand", "= 128 units"]),
    ("class-prob", "CLASSIFICATION", ["Risk prob = 0.73", "Review needed"]),
    ("ranking",    "RANKING",        ["C17 > C04 > C31", "top-3 to call"]),
]
# vertical centers for the three target cards (top, mid, bottom)
YC = [540, 360, 180]
CARD_X, CARD_W, CARD_H = 820, 360, 128
REQ_X, REQ_Y, REQ_W, REQ_H = 150, 296, 300, 128


def render(active):
    f, ax = canvas()
    # request card (always solid ink)
    box(ax, REQ_X, REQ_Y, REQ_W, REQ_H, INK, "#ffffff", lw=3.0)
    ax.text(REQ_X + REQ_W / 2, REQ_Y + REQ_H - 34, "Campaign prep",
            ha="center", va="center", fontsize=23, fontweight="bold", color=INK)
    ax.text(REQ_X + REQ_W / 2, REQ_Y + 42, "one request",
            ha="center", va="center", fontsize=17, color=MUTED)
    # title
    ax.text(640, 686, "Output decides the model type",
            ha="center", va="center", fontsize=25, fontweight="bold", color=INK)

    for (key, header, lines), yc in zip(BRANCHES, YC):
        on = (key == active)
        edge = PRIMARY if on else FAINT
        face = PRIMARY_FILL if on else "#ffffff"
        tcol = INK if on else FAINT
        hcol = PRIMARY if on else FAINT
        lw = 3.2 if on else 2.0
        cy = yc
        # connector arrow from request card right edge to card left edge
        arr = FancyArrowPatch((REQ_X + REQ_W, REQ_Y + REQ_H / 2),
                              (CARD_X, cy),
                              arrowstyle="-|>", mutation_scale=22,
                              linewidth=(3.4 if on else 1.6),
                              color=(PRIMARY if on else FAINT),
                              connectionstyle="arc3,rad=0.0", zorder=1)
        ax.add_patch(arr)
        # target card
        cx = CARD_X
        cyb = cy - CARD_H / 2
        box(ax, cx, cyb, CARD_W, CARD_H, edge, face, lw=lw)
        ax.text(cx + 16, cyb + CARD_H - 26, header, ha="left", va="center",
                fontsize=16, fontweight="bold", color=hcol)
        ax.text(cx + 16, cyb + CARD_H - 66, lines[0], ha="left", va="center",
                fontsize=21, fontweight="bold", color=tcol)
        ax.text(cx + 16, cyb + 26, lines[1], ha="left", va="center",
                fontsize=16, color=(MUTED if on else FAINT))
    save(f, active + ".webp")


for st in ["number", "class-prob", "ranking"]:
    render(st)
