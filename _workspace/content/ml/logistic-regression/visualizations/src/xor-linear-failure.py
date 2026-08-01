import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np

VID = "xor-linear-failure"

# XOR points and true labels
PTS = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
LAB = np.array([0, 1, 1, 0])  # class0 open, class1 filled

# each state: line as normal (a,b) and offset c  ->  f = a*x + b*y + c
LINES = {
    "line-a": (1.0, 1.0, -1.5),   # cuts off (1,1) corner
    "line-b": (1.0, 1.0, -0.5),   # cuts off (0,0) corner
    "line-c": (-1.0, 1.0, -0.5),  # cuts off (0,1) corner
}


def render(state):
    a, b, c = LINES[state]
    f = a * PTS[:, 0] + b * PTS[:, 1] + c
    side = f >= 0
    # predicted label per side = majority true label on that side
    pred = np.zeros_like(LAB)
    for s in [True, False]:
        m = side == s
        if m.any():
            vals = LAB[m]
            pred[m] = int(round(vals.mean()))  # majority (ties -> 0)
    miss = pred != LAB

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    # candidate line: a*x + b*y + c = 0
    xr = np.array([-0.6, 1.6])
    if abs(b) > 1e-9:
        yr = -(a * xr + c) / b
        ax.plot(xr, yr, color=PRIMARY, lw=3.2, zorder=3)
    else:
        xv = -c / a
        ax.plot([xv, xv], [-0.6, 1.6], color=PRIMARY, lw=3.2, zorder=3)

    # points
    c1 = LAB == 1
    c0 = LAB == 0
    ax.scatter(PTS[c1, 0], PTS[c1, 1], s=520, facecolor=PRIMARY, edgecolors=INK,
               linewidths=2, zorder=5, label=L("클래스 1", "class 1"))
    ax.scatter(PTS[c0, 0], PTS[c0, 1], s=520, facecolor="white", edgecolors=INK,
               linewidths=2, zorder=5, label=L("클래스 0", "class 0"))

    # ORANGE ring on misclassified
    ax.scatter(PTS[miss, 0], PTS[miss, 1], s=1500, facecolor="none",
               edgecolors=ORANGE, linewidths=4, zorder=6)

    ax.set_xlim(-0.6, 1.6); ax.set_ylim(-0.6, 1.6)
    ax.set_aspect("equal")
    ax.set_xlabel("$x_1$", fontsize=18, color=INK)
    ax.set_ylabel("$x_2$", fontsize=18, color=INK)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.tick_params(labelsize=15, colors=INK)
    ax.grid(True, color=FAINT, lw=0.9, zorder=0)
    ax.legend(fontsize=15, loc="upper right", framealpha=0.95)

    ax.set_title(L("XOR: 어떤 직선 하나로도 두 클래스를 나눌 수 없습니다",
                   "XOR: no single straight line separates the two classes"),
                 fontsize=20, color=INK, fontweight="bold", pad=12)
    ax.text(-0.5, 1.42, L("오분류 %d개", "%d misclassified") % int(miss.sum()),
            fontsize=23, fontweight="bold", color=ORANGE,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=ORANGE, lw=1.8), zorder=8)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    assert miss.sum() >= 1, "line must misclassify at least one point"
    print(str(p), Image.open(p).size, "miss=", int(miss.sum()))


for s in LINES:
    render(s)
