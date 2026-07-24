import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import FancyArrowPatch, Rectangle

VID = "calibration-data-boundary"

# node boxes in axis-fraction coords: (cx, cy, w, h)
LX, RX = 0.20, 0.66
BW, BH = 0.24, 0.115
YS = [0.78, 0.575, 0.37, 0.165]

# left = data partitions, right = roles/artifacts
DATA = [
    ("train",       "model-fitting split"),
    ("calibration", "held-out for scaling"),
    ("validation",  "for policy tuning"),
    ("test",        "locked / untouched"),
]
ROLE = [
    ("base model",       "learns raw scores"),
    ("calibrator",       "score -> probability"),
    ("policy / threshold", "operating point"),
    ("locked audit",     "final report only"),
]

def box(ax, cx, cy, w, h, title, sub, face, edge, tcol=INK):
    ax.add_patch(Rectangle((cx - w/2, cy - h/2), w, h, facecolor=face,
                 edgecolor=edge, linewidth=2.2, joinstyle="miter", zorder=3))
    ax.text(cx, cy + 0.018, title, ha="center", va="center",
            fontsize=18, color=tcol, fontweight="bold", zorder=4)
    ax.text(cx, cy - 0.028, sub, ha="center", va="center",
            fontsize=12.5, color=MUTED, zorder=4)

def arrow(ax, x0, y0, x1, y1, color, lw=2.4, ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                 mutation_scale=22, color=color, lw=lw, linestyle=ls,
                 shrinkA=2, shrinkB=2, zorder=2))

def render():
    state = "dag"
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.5, 0.955, "Calibration is a separate fit -- and must not consume test",
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(0.5, 0.905, "each data partition feeds exactly one role",
            ha="center", va="center", fontsize=15, color=MUTED)

    ax.text(LX, 0.86, "DATA PARTITION", ha="center", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    ax.text(RX, 0.86, "ROLE", ha="center", va="center",
            fontsize=14, color=MUTED, fontweight="bold")

    # draw allowed edges first (behind boxes)
    for i in range(4):
        arrow(ax, LX + BW/2, YS[i], RX - BW/2, YS[i], PRIMARY)

    # blocked reuse edge: fitting the calibrator on TRAIN (train -> calibrator)
    bx0, by0 = LX + BW/2, YS[0] - BH/2 + 0.01
    bx1, by1 = RX - BW/2, YS[1] + BH/2 - 0.01
    arrow(ax, bx0, by0, bx1, by1, ORANGE, lw=2.4, ls=(0, (5, 3)))
    mx, my = (bx0 + bx1) / 2, (by0 + by1) / 2
    d = 0.02
    ax.plot([mx - d, mx + d], [my - d*1.4, my + d*1.4], color=ORANGE, lw=3.2, zorder=6)
    ax.plot([mx - d, mx + d], [my + d*1.4, my - d*1.4], color=ORANGE, lw=3.2, zorder=6)
    ax.text(mx + 0.015, my - 0.055, "X  no reuse:",
            ha="left", va="center", fontsize=13.5, color=ORANGE, fontweight="bold")
    ax.text(mx + 0.015, my - 0.085, "do not fit calibrator on train",
            ha="left", va="center", fontsize=12.5, color=ORANGE)

    # boxes
    for i, (t, s) in enumerate(DATA):
        edge = ORANGE if t == "test" else INK
        box(ax, LX, YS[i], BW, BH, t, s, CANVAS, edge)
    for i, (t, s) in enumerate(ROLE):
        box(ax, RX, YS[i], BW, BH, t, s, PRIMARY_FILL, PRIMARY, tcol=INK)

    # legend
    ax.plot([0.30, 0.36], [0.055, 0.055], color=PRIMARY, lw=2.6)
    ax.text(0.37, 0.055, "allowed fit", ha="left", va="center",
            fontsize=13, color=INK)
    ax.plot([0.55, 0.61], [0.055, 0.055], color=ORANGE, lw=2.6, ls=(0, (5, 3)))
    ax.text(0.62, 0.055, "blocked reuse (test stays locked)",
            ha="left", va="center", fontsize=13, color=INK)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

render()
