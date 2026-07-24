import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np

VID = "threshold-cost-curve-limits"

# Fixture shared across 5.4
y_true = np.array([1, 0, 1, 0, 1, 0, 1, 0])
proba  = np.array([0.90, 0.80, 0.70, 0.60, 0.55, 0.40, 0.20, 0.10])

grid = np.round(np.arange(0.05, 0.951, 0.05), 2)   # 0.05 .. 0.95

def counts(t):
    pred_pos = proba >= t
    tp = int(np.sum(pred_pos & (y_true == 1)))
    fp = int(np.sum(pred_pos & (y_true == 0)))
    fn = int(np.sum(~pred_pos & (y_true == 1)))
    return tp, fp, fn, int(np.sum(pred_pos))

cost = np.array([2 * counts(t)[1] + 8 * counts(t)[2] for t in grid])
ppos = np.array([counts(t)[3] for t in grid])       # predicted-positive count

# loose: high cap -> few thresholds forbidden; tight: low cap -> many forbidden,
# blocking the cheapest region.
CAP = {"loose": 7, "tight": 5}
STEP = 0.05

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    cap = CAP[state]
    forbidden = ppos > cap
    feasible = ~forbidden

    ax.set_xlim(0.0, 1.0)
    ymax = cost.max() + 5
    ax.set_ylim(0, ymax)

    # forbidden capacity zone (shade contiguous forbidden grid intervals)
    first = True
    for t, bad in zip(grid, forbidden):
        if bad:
            ax.axvspan(t - STEP / 2, t + STEP / 2, color=ORANGE_FILL, zorder=1,
                       label=("capacity exceeded (forbidden)" if first else None))
            first = False

    # cost curve
    ax.plot(grid, cost, color=PRIMARY, lw=3.0, marker="o", markersize=8,
            markerfacecolor=PRIMARY, markeredgecolor=INK, markeredgewidth=1.6,
            zorder=4, label="cost = $2\\cdot FP(t) + 8\\cdot FN(t)$")

    # global cheapest (ignoring capacity)
    gmin = cost.min()
    g_idx = int(np.argmin(cost))          # leftmost global min
    gt = grid[g_idx]

    # minimum-cost FEASIBLE threshold
    feas_cost = np.where(feasible, cost, np.inf)
    f_idx = int(np.argmin(feas_cost))
    ft = grid[f_idx]
    fc = cost[f_idx]

    # mark the feasible minimum with a dot
    ax.scatter([ft], [fc], s=320, color=PRIMARY, edgecolors=INK, linewidths=2.4,
               zorder=6)
    ax.annotate(f"feasible min\n$t={ft:.2f}$, cost={fc:.0f}",
                xy=(ft, fc), xytext=(ft + 0.10, fc + 0.16 * ymax),
                fontsize=16, fontweight="bold", color=INK, ha="left",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8), zorder=7)

    # if the cheapest overall is forbidden, flag it
    if forbidden[g_idx]:
        ax.scatter([gt], [gmin], s=300, facecolor="none", edgecolors=ORANGE,
                   linewidths=2.8, marker="X", zorder=6)
        ax.annotate(f"cheapest ($t={gt:.2f}$, cost={gmin:.0f})\nbut over capacity",
                    xy=(gt, gmin), xytext=(gt + 0.04, gmin + 0.22 * ymax),
                    fontsize=15, fontweight="bold", color=ORANGE, ha="left",
                    arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.8), zorder=7)

    ax.axhline(0, color=FAINT, lw=1.2, zorder=1)
    ax.set_xlabel("threshold  $t$   (predict positive if $p \\geq t$)",
                  fontsize=17, color=INK)
    ax.set_ylabel("total cost", fontsize=17, color=INK)
    ax.set_xticks(np.arange(0.0, 1.01, 0.1))
    ax.tick_params(labelsize=14, colors=INK)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]:
        ax.spines[sp].set_color(MUTED)

    title = ("Loose capacity (cap = %d selected): cheapest threshold is allowed"
             % cap) if state == "loose" else \
            ("Tight capacity (cap = %d selected): cheapest region is blocked"
             % cap)
    ax.set_title(title, fontsize=20, fontweight="bold", color=INK, pad=14)
    ax.legend(loc="upper center", fontsize=14, frameon=False)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for st in ["loose", "tight"]:
    render(st)
