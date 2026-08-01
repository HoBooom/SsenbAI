import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np

VID = "prob-odds-logodds-scales"

# reference values for p = 0.1, 0.5, 0.9
REF = {
    "p-low":  {"p": 0.1, "odds": 0.111, "logodds": -2.197},
    "p-mid":  {"p": 0.5, "odds": 1.000, "logodds":  0.000},
    "p-high": {"p": 0.9, "odds": 9.000, "logodds":  2.197},
}
ALL_P = [0.1, 0.5, 0.9]

# geometry of the three horizontal scales (axis fraction coords, data range 0..1 x 0..1)
X0, X1 = 0.08, 0.60          # left/right of each scale bar
Y_PROB, Y_ODDS, Y_LOG = 0.78, 0.50, 0.22

def prob_x(p):        # probability axis 0..1 -> x
    return X0 + (X1 - X0) * (p - 0.0) / (1.0 - 0.0)

# odds axis: use log scale for placement so ticks 0.11,1,9 spread symmetrically
ODDS_LO, ODDS_HI = 0.111, 9.0
def odds_x(o):
    lo, hi = np.log(ODDS_LO), np.log(ODDS_HI)
    return X0 + (X1 - X0) * (np.log(o) - lo) / (hi - lo)

# log-odds axis -3..3
LOG_LO, LOG_HI = -3.0, 3.0
def log_x(l):
    return X0 + (X1 - X0) * (l - LOG_LO) / (LOG_HI - LOG_LO)

def draw_scale(ax, y, label, ticks, tickfmt, xfn, sub):
    # baseline
    ax.plot([X0, X1], [y, y], color=INK, lw=2.4, zorder=2, solid_capstyle="round")
    for t in ticks:
        tx = xfn(t)
        ax.plot([tx, tx], [y - 0.018, y + 0.018], color=MUTED, lw=2.0, zorder=2)
        ax.text(tx, y - 0.055, tickfmt(t), ha="center", va="top",
                fontsize=14, color=MUTED)
    ax.text(X0 - 0.015, y, label, ha="right", va="center",
            fontsize=17, color=INK, fontweight="bold")

def render(state):
    d = REF[state]
    p = d["p"]
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.5, 0.955, L("확률, odds, log-odds", "Probability, Odds, and Log-odds"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(0.5, 0.905, L("서로 연결된 세 눈금 위의 한 점", "one point on three connected scales"),
            ha="center", va="center", fontsize=15, color=MUTED)

    # scales
    draw_scale(ax, Y_PROB, L("확률", "probability"),
               [0.0, 0.25, 0.5, 0.75, 1.0],
               lambda t: f"{t:.2f}", prob_x, "0..1")
    draw_scale(ax, Y_ODDS, "odds",
               [0.111, 1.0, 9.0],
               lambda t: ("0.11" if abs(t-0.111)<1e-6 else ("1" if abs(t-1)<1e-6 else "9")),
               odds_x, "log spaced")
    draw_scale(ax, Y_LOG, "log-odds",
               [-3, -2, -1, 0, 1, 2, 3],
               lambda t: f"{int(t)}", log_x, "-3..3")

    # faint reference markers for the other two p values
    for rp in ALL_P:
        col = PRIMARY if abs(rp - p) < 1e-9 else FAINT
        z = 4 if col is PRIMARY else 3
        o = rp / (1 - rp)
        l = float(np.log(o))
        xs = [prob_x(rp), odds_x(o), log_x(l)]
        ys = [Y_PROB, Y_ODDS, Y_LOG]
        if col is PRIMARY:
            ax.plot([xs[0], xs[2]], [ys[0], ys[2]], color=PRIMARY, lw=1.8,
                    ls=(0, (4, 4)), zorder=3, alpha=0.8)
        ms = 15 if col is PRIMARY else 10
        ax.scatter(xs, ys, s=ms**2 if col is PRIMARY else 70,
                   color=col, edgecolors=INK if col is PRIMARY else col,
                   linewidths=2 if col is PRIMARY else 0, zorder=z)

    # numeric annotation box for the current p
    o_cur = d["odds"]; l_cur = d["logodds"]
    tx = 0.67
    ax.text(tx, Y_PROB, f"p = {p:.1f}", ha="left", va="center",
            fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(tx, Y_ODDS, f"odds = {o_cur:.3f}", ha="left", va="center",
            fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(tx, Y_LOG, f"log-odds = {l_cur:+.3f}", ha="left", va="center",
            fontsize=22, color=PRIMARY, fontweight="bold")

    ax.text(0.5, 0.055,
            L("확률은 0.5 근처에 몰리고, log-odds는 좌우로 고르게 퍼집니다.",
              "Probability crowds near 0.5; log-odds spread out symmetrically."),
            ha="center", va="center", fontsize=15, color=INK)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

for s in ["p-low", "p-mid", "p-high"]:
    render(s)
