import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np

VID = "score-plane-threshold-cut"


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def zfun(x1, x2):
    return 1.0 * x1 - 1.0 * x2 + 0.2


# 8 fixed teaching points (deterministic)
PTS = np.array([[-2.0, 1.0], [-1.0, -1.5], [0.0, 0.5], [1.0, -1.0],
                [2.0, 1.5], [-1.5, 2.0], [1.5, 2.5], [0.5, -2.5]])

STATES = {"t-03": 0.3, "t-05": 0.5, "t-07": 0.7}


def render(state):
    t = STATES[state]
    LGT = float(np.log(t / (1.0 - t)))  # logit(t)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    g = np.linspace(-3, 3, 400)
    X1, X2 = np.meshgrid(g, g)
    P = sigmoid(zfun(X1, X2))
    im = ax.imshow(P, extent=[-3, 3, -3, 3], origin="lower", cmap="Blues",
                   vmin=0, vmax=1, aspect="auto", alpha=0.92, zorder=1)

    # decision boundary: x1 - x2 + 0.2 = LGT  ->  x2 = x1 + 0.2 - LGT
    xs = np.array([-3.0, 3.0])
    ys = xs + 0.2 - LGT
    ax.plot(xs, ys, color=INK, lw=3.2, zorder=5)

    # points colored by predicted class at this threshold
    p_pts = sigmoid(zfun(PTS[:, 0], PTS[:, 1]))
    pos = p_pts >= t
    ax.scatter(PTS[pos, 0], PTS[pos, 1], s=250, facecolor=PRIMARY,
               edgecolors=INK, linewidths=2, zorder=6)
    ax.scatter(PTS[~pos, 0], PTS[~pos, 1], s=250, facecolor="white",
               edgecolors=INK, linewidths=2, zorder=6)

    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3)
    ax.set_xlabel("$x_1$", fontsize=18, color=INK)
    ax.set_ylabel("$x_2$", fontsize=18, color=INK)
    ax.tick_params(labelsize=14, colors=INK)

    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cb.set_label("$p=\\sigma(z)$", fontsize=16, color=INK)
    cb.ax.tick_params(labelsize=13)

    ax.set_title(L("같은 $w$가 방향을 고정하고  —  threshold가 평행한 절단선을 밀어 옮깁니다",
                   "Same $w$ fixes the direction  -  the threshold slides the parallel cut"),
                 fontsize=20, color=INK, fontweight="bold", pad=12)
    ax.text(-2.85, 2.6,
            L("$t = %.2f$   $\\Rightarrow$   $z=\\mathrm{logit}(t)=%+.2f$ 에서 절단",
              "$t = %.2f$   $\\Rightarrow$   cut at $z=\\mathrm{logit}(t)=%+.2f$") % (t, LGT),
            fontsize=23, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=INK, lw=1.6), zorder=7)
    ax.text(-2.85, -2.75,
            L("채움 = 양성 예측 ($p\\geq t$)     빈 원 = 음성 예측",
              "filled = predicted positive ($p\\geq t$)     open = predicted negative"),
            fontsize=15, color=INK, zorder=7)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)


for s in STATES:
    render(s)
