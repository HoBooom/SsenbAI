import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

VID = "score-plane-prob-contour"

WHITE_BLUE = LinearSegmentedColormap.from_list("wb", ["#ffffff", PRIMARY])

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

STATES = {"b-neg": -1.0, "b-zero": 0.0, "b-pos": 1.0}
# w = (1, -1)
W1, W2 = 1.0, -1.0

def render(state):
    b = STATES[state]
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)

    g = np.linspace(-3, 3, 240)
    X1, X2 = np.meshgrid(g, g)
    Z = W1 * X1 + W2 * X2 + b
    P = sigmoid(Z)
    extent = [-3, 3, -3, 3]

    # ---- Left: score z ----
    axL = axes[0]
    axL.set_facecolor(CANVAS)
    imL = axL.imshow(Z, origin="lower", extent=extent, cmap="Blues",
                     aspect="equal", vmin=-7, vmax=7)
    cs = axL.contour(X1, X2, Z, levels=[-4, -2, 2, 4], colors=[MUTED],
                     linewidths=1.4, linestyles="dashed")
    axL.clabel(cs, inline=True, fontsize=11, fmt="%d")
    # z = 0 line (bold)
    axL.contour(X1, X2, Z, levels=[0], colors=[INK], linewidths=3.0)
    axL.set_title(L("점수  $z = x_1 - x_2 + b$", "score  $z = x_1 - x_2 + b$"),
                  fontsize=19, color=INK, fontweight="bold", pad=10)
    cb = fig.colorbar(imL, ax=axL, fraction=0.046, pad=0.03)
    cb.set_label("$z$", fontsize=15, color=INK)
    cb.ax.tick_params(labelsize=11)

    # ---- Right: probability ----
    axR = axes[1]
    axR.set_facecolor(CANVAS)
    imR = axR.imshow(P, origin="lower", extent=extent, cmap=WHITE_BLUE,
                     aspect="equal", vmin=0, vmax=1)
    csR = axR.contour(X1, X2, P, levels=[0.25, 0.75], colors=[MUTED],
                      linewidths=1.4, linestyles="dashed")
    axR.clabel(csR, inline=True, fontsize=11, fmt="%.2f")
    # 0.5 boundary == z=0 line, bold PRIMARY
    axR.contour(X1, X2, P, levels=[0.5], colors=[PRIMARY], linewidths=3.2)
    axR.set_title(L("확률  $\\sigma(z)$", "probability  $\\sigma(z)$"),
                  fontsize=19, color=INK, fontweight="bold", pad=10)
    cb2 = fig.colorbar(imR, ax=axR, fraction=0.046, pad=0.03)
    cb2.set_label("$p$", fontsize=15, color=INK)
    cb2.ax.tick_params(labelsize=11)

    for ax in axes:
        ax.set_xlabel("$x_1$", fontsize=16, color=INK)
        ax.set_ylabel("$x_2$", fontsize=16, color=INK)
        ax.set_xticks([-3, 0, 3]); ax.set_yticks([-3, 0, 3])
        ax.tick_params(labelsize=12, colors=INK)
        for sp in ax.spines.values():
            sp.set_color(MUTED)

    fig.suptitle(L("bias  b = %+.0f   —  0.5 경계가 평행하게 이동합니다",
                   "bias  b = %+.0f   -  the 0.5 boundary shifts parallel") % b,
                 fontsize=20, color=INK, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

for s in ["b-neg", "b-zero", "b-pos"]:
    render(s)
