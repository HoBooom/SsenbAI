#!/usr/bin/env python3
"""V9-1-4 From logit to probability (bound_section residual-boosting).

Left: a vertical logit number line. Right: the sigmoid curve p = sigma(z),
with the three fixed logits -0.15 / 0 / 0.15 mapped to their exact probabilities
0.4626 / 0.5000 / 0.5374. States logit-neg / logit-zero / logit-pos highlight one.
Sigmoid computed from the fixed formula (no random). ASCII/mathtext only.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-01-logit-to-prob"
STATES = ["logit-neg", "logit-zero", "logit-pos"]

# fixed trio: (logit, exact prob, plot label)
TRIO = [(-0.15, 0.4626), (0.0, 0.5000), (0.15, 0.5374)]
IDX = {"logit-neg": 0, "logit-zero": 1, "logit-pos": 2}

# left logit axis mapping
LX = 16.0
L0Y = 36.0
LSCALE = 53.3          # plot units per logit unit

# right sigmoid panel mapping
ZC = 80.0              # z=0 x-position
ZSCALE = 14.8          # x per unit z
PY0 = 16.0             # p=0 y
PSCALE = 40.0          # y per unit p


def ly(logit):
    return L0Y + logit * LSCALE


def px(z):
    return ZC + z * ZSCALE


def py(p):
    return PY0 + p * PSCALE


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def draw(state):
    fig, ax = new_fig()
    active = IDX[state]
    title(ax, "Boosting adds to the logit; sigmoid maps it to a probability",
          sub=r"$p = \sigma(F(x))$")

    # ---- left logit number line ----
    hairline(ax, LX, ly(-0.32), LX, ly(0.32), color=INK, lw=2.4)
    text(ax, LX, ly(0.32) + 3.0, "logit", size=14)
    for i, (z, _) in enumerate(TRIO):
        col = ORANGE if i == active else MUTED
        hairline(ax, LX - 2.2, ly(z), LX + 2.2, ly(z), color=col, lw=2.2)
        ax.add_patch(Circle((LX, ly(z)), 1.3 if i == active else 1.0,
                            facecolor=col, edgecolor=INK, lw=1.2, zorder=5))
        text(ax, LX - 4.5, ly(z), "%+.2f" % z if z != 0 else "0.00",
             size=13, color=col, ha="right")

    # ---- right sigmoid panel ----
    hairline(ax, px(-2.5), py(0), px(2.5), py(0), color=INK, lw=2.0)        # z-axis
    hairline(ax, px(-2.5), py(0), px(-2.5), py(1), color=INK, lw=2.0)       # p-axis
    hairline(ax, px(-2.5), py(0.5), px(2.5), py(0.5), color=FAINT, lw=1.4, dashed=True)
    for p in (0.0, 0.5, 1.0):
        text(ax, px(-2.5) - 2.2, py(p), "%.1f" % p, size=12, color=MUTED, ha="right", weight="normal")
    text(ax, px(-2.5) - 2.2, py(1) + 3.0, "$p$", size=14, ha="right")

    zz = np.linspace(-2.5, 2.5, 240)
    ax.plot(px(zz), py(sigmoid(zz)), color=PRIMARY, lw=3.0, zorder=3)

    # three probability points on the curve + fan-out labels
    label_pos = [(58, 26), (56, 46), (105, 40)]
    for i, (z, p) in enumerate(TRIO):
        act = (i == active)
        col = ORANGE if act else PRIMARY
        r = 1.7 if act else 1.1
        ax.add_patch(Circle((px(z), py(p)), r, facecolor=col, edgecolor=INK,
                            lw=1.4, zorder=6))
        lx, lyp = label_pos[i]
        hairline(ax, px(z), py(p), lx + (6 if i == 2 else 4), lyp,
                 color=(col if act else FAINT), lw=1.4)
        text(ax, lx, lyp, "$z=%s$" % (("%+.2f" % z) if z != 0 else "0"),
             size=13, color=col, ha="center")
        text(ax, lx, lyp - 3.6, "$p=%.4f$" % p, size=12, color=col, ha="center",
             weight="normal" if not act else "bold")

    # active bridge arrow: logit line -> curve point
    z, p = TRIO[active]
    arrow(ax, LX + 2.5, ly(z), px(z) - 2.0, py(p), color=ORANGE, lw=2.0, dashed=True)

    caption(ax, r"The same $0.15$ logit step moves $p$ most where the sigmoid is steepest (near $p=0.5$)")
    save(fig, VIZ, state)


for s in STATES:
    draw(s)
