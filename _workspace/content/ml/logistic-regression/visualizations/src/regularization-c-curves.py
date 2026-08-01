import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle
from sklearn.linear_model import LogisticRegression
import numpy as np

VID = "regularization-c-curves"

X = np.array([[-2], [-1], [0], [1], [2], [3]], dtype=float)
Y = np.array([0, 0, 0, 1, 1, 1])

STATES = {"c-low": 0.1, "c-mid": 1.0, "c-high": 100.0}

# fit all three so the coefficient bar can be scaled consistently
FITS = {}
for name, C in STATES.items():
    clf = LogisticRegression(C=C, solver="lbfgs")
    clf.fit(X, Y)
    FITS[name] = (C, float(clf.coef_[0][0]), float(clf.intercept_[0]))
MAX_COEF = max(abs(c) for _, c, _ in FITS.values())

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def render(state):
    C, coef, intercept = FITS[state]
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    xs = np.linspace(-4, 5, 400)
    probs = sigmoid(coef * xs + intercept)

    # faint reference: the other two fitted curves
    for nm, (Cc, cc, ii) in FITS.items():
        if nm == state:
            continue
        ax.plot(xs, sigmoid(cc * xs + ii), color=FAINT, lw=2.0, zorder=2)

    ax.plot(xs, probs, color=PRIMARY, lw=3.4, zorder=4, solid_capstyle="round")
    ax.axhline(0.5, color=FAINT, lw=1.4, ls=(0, (5, 5)), zorder=1)

    # training points
    ax.scatter(X[:, 0], Y, s=140, color=INK, edgecolors=CANVAS,
               linewidths=1.5, zorder=5)

    ax.set_xlim(-4.4, 5.4)
    ax.set_ylim(-0.16, 1.20)
    ax.set_yticks([0, 0.5, 1.0]); ax.set_yticklabels(["0", "0.5", "1"], fontsize=14, color=INK)
    ax.set_xticks([-4, -2, 0, 2, 4]); ax.tick_params(labelsize=12, colors=INK)
    ax.set_xlabel("$x$", fontsize=16, color=INK)
    ax.set_ylabel("$p=\\sigma(wx+b)$", fontsize=16, color=INK)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]:
        ax.spines[sp].set_color(MUTED)

    # coefficient magnitude bar (inset, upper-left region)
    bx0, by0, bw, bh = -3.9, 0.62, 2.4, 0.30
    frac = abs(coef) / MAX_COEF
    ax.add_patch(Rectangle((bx0, by0), bw, bh, facecolor="none",
                           edgecolor=MUTED, lw=1.6, zorder=6))
    ax.add_patch(Rectangle((bx0, by0), bw * frac, bh, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, lw=2.0, zorder=6))
    ax.text(bx0, by0 + bh + 0.05, L("계수 크기", "coef magnitude"), ha="left", va="bottom",
            fontsize=13, color=MUTED)
    ax.text(bx0 + bw + 0.12, by0 + bh / 2, f"$|w|={abs(coef):.2f}$",
            ha="left", va="center", fontsize=15, color=INK, fontweight="bold")

    # numeric annotations
    ax.text(5.2, 0.16,
            f"C = {C:g}\n$w$ = {coef:.2f}\n$b$ = {intercept:.2f}",
            ha="right", va="bottom", fontsize=22, color=PRIMARY, fontweight="bold",
            linespacing=1.4)

    ax.set_title(L("정규화 강도 C  —  C가 클수록 곡선이 가팔라지고 $|w|$가 커집니다",
                   "Regularization strength C  -  larger C means steeper curve, larger $|w|$"),
                 fontsize=20, color=INK, fontweight="bold", pad=12)
    fig.subplots_adjust(bottom=0.16)
    fig.text(0.5, 0.035,
             L("가파르다고 해서 확신이 더 잘 보정되는 것은 아닙니다.",
               "Steeper is not automatically better calibrated confidence."),
             ha="center", va="center", fontsize=14, color=INK)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

for s in ["c-low", "c-mid", "c-high"]:
    render(s)
