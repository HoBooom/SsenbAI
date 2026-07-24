import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import FancyArrowPatch
import numpy as np

VID = "boundary-normal-steepness"

STATES = {"w-small": 0.6, "w-large": 3.0}


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def render(state):
    k = STATES[state]

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    g = np.linspace(-3, 3, 400)
    X1, X2 = np.meshgrid(g, g)
    P = sigmoid(k * (X1 - X2))
    im = ax.imshow(P, extent=[-3, 3, -3, 3], origin="lower", cmap="Blues",
                   vmin=0, vmax=1, aspect="auto", alpha=0.92, zorder=1)

    # boundary x1 - x2 = 0  (same in both states)
    ax.plot([-3, 3], [-3, 3], color=INK, lw=3.2, zorder=5)

    # transition band |z|<1 : x1 - x2 = +-1/k  ->  x2 = x1 -+ 1/k
    d = 1.0 / k
    ax.plot([-3, 3], [-3 + d, 3 + d], color=INK, lw=1.8, ls=(0, (5, 4)), zorder=4)
    ax.plot([-3, 3], [-3 - d, 3 - d], color=INK, lw=1.8, ls=(0, (5, 4)), zorder=4)

    # w normal arrow, perpendicular to boundary, along (1,-1)/sqrt2, length ~ k
    n = np.array([1.0, -1.0]) / np.sqrt(2.0)
    length = 0.5 * k  # short for small k, long for large k
    tail = np.array([0.0, 0.0])
    head = tail + length * n
    ax.add_patch(FancyArrowPatch(tuple(tail), tuple(head), arrowstyle="-|>",
                                 mutation_scale=26, lw=3.2, color=INK, zorder=7))
    ax.text(head[0] + 0.12, head[1] - 0.12, "$w$", fontsize=23,
            fontweight="bold", color=INK, ha="left", va="top", zorder=8)

    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3)
    ax.set_xlabel("$x_1$", fontsize=18, color=INK)
    ax.set_ylabel("$x_2$", fontsize=18, color=INK)
    ax.tick_params(labelsize=14, colors=INK)

    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cb.set_label("$p=\\sigma(k(x_1-x_2))$", fontsize=16, color=INK)
    cb.ax.tick_params(labelsize=13)

    band = "wide" if k < 1 else "narrow"
    ax.set_title("Same boundary, different confidence steepness",
                 fontsize=20, color=INK, fontweight="bold", pad=12)
    ax.text(-2.85, 2.55,
            "$\\|w\\| = %.1f$   $\\Rightarrow$   %s transition band" % (k, band),
            fontsize=23, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=INK, lw=1.6), zorder=8)
    ax.text(-2.85, -2.75,
            "dashed lines mark $0.27<p<0.73$   (band half-width $=1/\\|w\\|=%.2f$)" % d,
            fontsize=15, color=INK, zorder=8)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)


for s in STATES:
    render(s)
