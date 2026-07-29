"""regression-error-numberline — regression error = distance on a number line (with units);
large errors weigh more under squared error.
5 customers, actual (blue) vs predicted (orange) net-spend on the SAME number line,
error segments connecting them. Same 5 (actual,pred) pairs in both states (so MAE is equal).
2 states:
  absolute : each error shown as an EQUAL-THICKNESS bar (length = |err|)  -> MAE view.
  squared  : each error shown as a SQUARE of AREA = err^2                 -> RMSE view; big one dominates.
Each 1280x720, no Hangul, deterministic.
"""
import sys, os, math
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
plt.rcParams["font.family"] = "DejaVu Sans"

OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/regression-error-numberline"
os.makedirs(OUT, exist_ok=True)

# (id, actual, pred) GBP.  errors: 10,12,8,10,60 -> MAE=20 ; one large (P5).
PAIRS = [
    ("P1", 40, 30),
    ("P2", 80, 92),
    ("P3", 120, 112),
    ("P4", 60, 70),
    ("P5", 150, 90),
]
ERRS = [abs(a - p) for _, a, p in PAIRS]
MAE = sum(ERRS) / len(ERRS)
RMSE = math.sqrt(sum(e * e for e in ERRS) / len(ERRS))

# number line
X0, X1 = 120, 1160
VMIN, VMAX = 0, 200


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


def v2x(v):
    return X0 + (v - VMIN) / (VMAX - VMIN) * (X1 - X0)


ROWY = [600, 520, 440, 360, 280]  # top-to-bottom lanes for P1..P5


def render(active):
    f, ax = canvas()
    title = "Absolute error (MAE view)" if active == "absolute" else "Squared error (RMSE view)"
    ax.text(640, 686, title, ha="center", va="center", fontsize=25,
            fontweight="bold", color=INK)

    # number-line axis at bottom
    axis_y = 150
    ax.annotate("", xy=(X1 + 20, axis_y), xytext=(X0 - 20, axis_y),
                arrowprops=dict(arrowstyle="-|>", color=INK, linewidth=2.2))
    for v in range(0, 201, 50):
        x = v2x(v)
        ax.plot([x, x], [axis_y - 8, axis_y + 8], color=INK, linewidth=1.8)
        ax.text(x, axis_y - 26, str(v), ha="center", va="center", fontsize=13, color=MUTED)
    ax.text(X1 + 26, axis_y + 22, "GBP", ha="left", va="center", fontsize=13,
            fontweight="bold", color=MUTED)

    SC = 1.6  # px per GBP for absolute bar height
    for (cid, a, p), y in zip(PAIRS, ROWY):
        err = abs(a - p)
        xa, xp = v2x(a), v2x(p)
        big = err >= 40
        # lane label
        ax.text(X0 - 44, y, cid, ha="right", va="center", fontsize=15,
                fontweight="bold", color=INK)
        # error connecting segment on the lane
        ax.plot([xa, xp], [y, y], color=(ORANGE if big else MUTED),
                linewidth=(3.4 if big else 2.4), zorder=2, solid_capstyle="butt")
        # actual & predicted points
        ax.add_patch(Circle((xa, y), 8, facecolor=PRIMARY, edgecolor=INK, linewidth=1.5, zorder=3))
        ax.add_patch(Circle((xp, y), 8, facecolor=ORANGE, edgecolor=INK, linewidth=1.5, zorder=3))
        xm = (xa + xp) / 2

        if active == "absolute":
            # equal-thickness bar: fixed width, height = |err| (linear)
            bw = 26
            bh = err * SC
            col = ORANGE if big else PRIMARY
            fill = ORANGE_FILL if big else PRIMARY_FILL
            ax.add_patch(Rectangle((xm - bw / 2, y + 12), bw, bh, facecolor=fill,
                                   edgecolor=col, linewidth=2.4, joinstyle="miter", zorder=2))
            ax.text(xm + bw, y + 12 + bh / 2, "|e|=%d" % err, ha="left", va="center",
                    fontsize=13, fontweight="bold", color=col)
        else:
            # square with AREA = err^2 -> side length = err * s  (same s for all)
            s = 0.9
            side = err * s
            col = ORANGE if big else PRIMARY
            fill = ORANGE_FILL if big else PRIMARY_FILL
            ax.add_patch(Rectangle((xm - side / 2, y + 12), side, side, facecolor=fill,
                                   edgecolor=col, linewidth=2.4, joinstyle="miter", zorder=2))
            ax.text(xm + side / 2 + 8, y + 12 + side / 2, "e$^2$=%d" % (err * err),
                    ha="left", va="center", fontsize=13, fontweight="bold", color=col)

    # legend + metric readout
    ax.add_patch(Circle((250, 92), 8, facecolor=PRIMARY, edgecolor=INK, linewidth=1.5))
    ax.text(266, 92, "actual", ha="left", va="center", fontsize=13, color=INK)
    ax.add_patch(Circle((360, 92), 8, facecolor=ORANGE, edgecolor=INK, linewidth=1.5))
    ax.text(376, 92, "predicted", ha="left", va="center", fontsize=13, color=INK)
    if active == "absolute":
        ax.text(640, 92, "MAE = %d GBP  (all errors weigh linearly)" % MAE,
                ha="left", va="center", fontsize=16, fontweight="bold", color=PRIMARY)
    else:
        ax.text(640, 92, "RMSE = %.1f GBP  (P5 area dominates)" % RMSE,
                ha="left", va="center", fontsize=16, fontweight="bold", color=ORANGE)
    save(f, active + ".webp")


for st in ["absolute", "squared"]:
    render(st)
