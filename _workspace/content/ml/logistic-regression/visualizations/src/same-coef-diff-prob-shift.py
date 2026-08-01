import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import FancyArrowPatch
import numpy as np

VID = "same-coef-diff-prob-shift"

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    z = np.linspace(-6, 6, 601)
    ax.plot(z, sigmoid(z), color=PRIMARY, lw=3.0, zorder=3, solid_capstyle="round")
    ax.axhline(0.5, color=FAINT, lw=1.4, ls=(0, (5, 5)), zorder=1)

    ax.set_xlim(-6.6, 6.6)
    ax.set_ylim(-0.16, 1.20)

    # three +1 score steps: start -> end
    steps = [
        (-3, -2, 0.047, 0.119, 0.072),
        ( 0,  1, 0.500, 0.731, 0.231),
        ( 3,  4, 0.953, 0.982, 0.029),
    ]
    for z0, z1, p0, p1, dp in steps:
        # start & end dots
        ax.scatter([z0], [p0], s=120, color=MUTED, edgecolors=INK, linewidths=1.8, zorder=4)
        ax.scatter([z1], [p1], s=140, color=PRIMARY, edgecolors=INK, linewidths=2, zorder=5)
        # arrow along the curve (start point -> end point)
        arr = FancyArrowPatch((z0, p0), (z1, p1),
                              arrowstyle="-|>", mutation_scale=22,
                              color=ORANGE, lw=2.6, zorder=6,
                              shrinkA=6, shrinkB=6)
        ax.add_patch(arr)
        # delta-p annotation near the midpoint
        mx = (z0 + z1) / 2; my = (p0 + p1) / 2
        off = 0.14 if p0 < 0.6 else -0.16
        va = "bottom" if p0 < 0.6 else "top"
        ax.text(mx + 0.15, my + off, f"$\\Delta p \\approx {dp:.3f}$",
                ha="left", va=va, fontsize=16, color=INK, fontweight="bold")
        # start label
        ax.text(z0 - 0.2, p0 - 0.02, f"$z={z0:+d}$", ha="right", va="center",
                fontsize=13, color=MUTED)

    ax.text(0.0, 1.10,
            L("어디서나 같은 $+1$ log-odds 이동  (odds $\\times e^{1}=2.718$)",
              "same $+1$ log-odds step everywhere  (odds $\\times e^{1}=2.718$)"),
            ha="center", va="center", fontsize=17, color=INK, fontweight="bold")
    ax.text(0.0, -0.10,
            L("같은 log-odds 이동이라도 확률 변화는 가운데에서 가장 큽니다.",
              "Same log-odds step -> biggest probability jump in the middle."),
            ha="center", va="center", fontsize=15, color=INK)

    ax.set_yticks([0, 0.5, 1.0]); ax.set_yticklabels(["0", "0.5", "1"], fontsize=14, color=INK)
    ax.set_xticks([-6, -3, 0, 3, 6]); ax.tick_params(labelsize=12, colors=INK)
    ax.set_xlabel(L("점수  $z$", "score  $z$"), fontsize=16, color=INK)
    ax.set_ylabel("$p=\\sigma(z)$", fontsize=16, color=INK)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]:
        ax.spines[sp].set_color(MUTED)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

render("arrows")
