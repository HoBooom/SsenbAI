import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np

VID = "sigmoid-s-curve"

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    z = np.linspace(-6, 6, 601)
    p = sigmoid(z)

    ax.set_xlim(-6.8, 6.8)
    ax.set_ylim(-0.32, 1.28)

    # z number line above the curve
    z_line_y = 1.16
    ax.plot([-6, 6], [z_line_y, z_line_y], color=MUTED, lw=1.8, zorder=2)
    for zt in range(-6, 7, 2):
        ax.plot([zt, zt], [z_line_y - 0.02, z_line_y + 0.02], color=MUTED, lw=1.6)
        ax.text(zt, z_line_y + 0.05, f"{zt}", ha="center", va="bottom",
                fontsize=13, color=MUTED)
    ax.text(6.6, z_line_y, "$z$", ha="left", va="center", fontsize=16, color=MUTED)

    # p=0.5 and horizontal guides
    ax.axhline(0.5, color=FAINT, lw=1.4, ls=(0, (5, 5)), zorder=1)
    ax.axhline(0.0, color=FAINT, lw=1.2, zorder=1)
    ax.axhline(1.0, color=FAINT, lw=1.2, zorder=1)

    # sigmoid curve
    ax.plot(z, p, color=PRIMARY, lw=3.2, zorder=4, solid_capstyle="round")

    # marked points
    marks = [(-4, 0.018), (-1, 0.269), (0, 0.500), (1, 0.731), (4, 0.982)]
    for zm, pm in marks:
        # connector from z line down to the curve point
        ax.plot([zm, zm], [z_line_y, pm], color=FAINT, lw=1.4, ls=(0, (2, 3)), zorder=2)
        ax.scatter([zm], [pm], s=150, color=PRIMARY, edgecolors=INK,
                   linewidths=2, zorder=5)
        # tick on z-line
        ax.scatter([zm], [z_line_y], s=45, color=INK, zorder=5)
        # probability annotation
        dy = 0.10 if pm < 0.5 else -0.12
        va = "bottom" if pm < 0.5 else "top"
        ax.text(zm + 0.25, pm + dy, f"$p={pm:.3f}$", ha="left", va=va,
                fontsize=15, color=INK, fontweight="bold")

    ax.set_yticks([0, 0.5, 1.0])
    ax.set_yticklabels(["0", "0.5", "1"], fontsize=14, color=INK)
    ax.set_xticks([])
    ax.set_ylabel("$p = \\sigma(z)$", fontsize=17, color=INK)
    for sp in ["top", "right", "bottom"]:
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(MUTED)
    ax.tick_params(axis="y", length=0)

    ax.set_title(L("Sigmoid  $\\sigma(z)=1/(1+e^{-z})$   —  가운데는 가파르고 양 끝은 평평합니다",
                   "Sigmoid  $\\sigma(z)=1/(1+e^{-z})$   -  steep in the middle, flat at the extremes"),
                 fontsize=20, color=INK, fontweight="bold", pad=14)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

render("curve")
