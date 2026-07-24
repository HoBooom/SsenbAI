import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-2-4 · continuous points -> histogram bins -> best-gain boundary.
# 16 fixed points, 4 bins, per-bin sum G / sum H (lambda=1).
VIZ = "ml-09-02-hist-bins"
LAM = 1.0
PTS = [0.05, 0.09, 0.14, 0.20, 0.28, 0.33, 0.39, 0.44,
       0.55, 0.60, 0.66, 0.72, 0.80, 0.86, 0.92, 0.97]
BIN_G = [-8.0, -3.0, 4.0, 7.0]
BIN_H = [4.0, 4.0, 4.0, 4.0]
BOUNDS = [0.25, 0.50, 0.75]           # candidate split boundaries
AXL, AXR, AY = 14.0, 114.0, 24.0      # axis line
BAR_TOP = 46.0


def sx(v):
    return AXL + v * (AXR - AXL)


def s(g, h):
    return g * g / (h + LAM)


def cand_gain(k):
    gl = sum(BIN_G[: k + 1]); hl = sum(BIN_H[: k + 1])
    gr = sum(BIN_G[k + 1:]); hr = sum(BIN_H[k + 1:])
    gp, hp = sum(BIN_G), sum(BIN_H)
    return 0.5 * (s(gl, hl) + s(gr, hr) - s(gp, hp))


GAINS = [cand_gain(k) for k in range(3)]      # 8.8617, 13.4444, 6.7846
BEST = GAINS.index(max(GAINS))                # index 1 -> boundary 0.50


def axis(ax):
    hairline(ax, AXL, AY, AXR, AY, color=INK, lw=2.6)


def render(state):
    f, ax = new_fig()
    title(ax, "Continuous points to histogram bins",
          sub=r"16 points $\to$ 4 bins ($\Sigma G,\Sigma H$) $\to$ best-gain boundary")

    edges = [0.0, 0.25, 0.50, 0.75, 1.0]

    # bins (binned / best-boundary states)
    if state in ("binned", "best-boundary"):
        for k in range(4):
            xa, xb = sx(edges[k]), sx(edges[k + 1])
            box(ax, xa, AY, xb - xa, BAR_TOP - AY, face=PRIMARY_FILL,
                edge=PRIMARY, lw=2.4)
            cx = (xa + xb) / 2
            text(ax, cx, BAR_TOP - 3.4, f"bin {k + 1}", size=13, color=PRIMARY)
            text(ax, cx, BAR_TOP - 8.4, rf"$\Sigma G={BIN_G[k]:.0f}$", size=13, color=INK)
            text(ax, cx, BAR_TOP - 12.4, rf"$\Sigma H={BIN_H[k]:.0f}$", size=13, color=INK)

    axis(ax)

    # points on the axis
    pt_col = FAINT if state != "raw-points" else INK
    for i, v in enumerate(PTS):
        x = sx(v)
        box(ax, x - 0.5, AY - 0.5, 1.0, 1.0, face=pt_col, edge=pt_col, lw=1)
        if state == "raw-points":
            text(ax, x, AY - 3.2, str(i + 1), size=10.5, color=MUTED)

    if state == "raw-points":
        text(ax, W / 2, 15.5,
             "exact view: every gap between points is a split candidate",
             size=15, color=MUTED)

    # boundary markers + candidate gains
    if state == "best-boundary":
        for k, b in enumerate(BOUNDS):
            x = sx(b)
            best = k == BEST
            col = ORANGE if best else MUTED
            hairline(ax, x, AY, x, BAR_TOP + (4 if best else 0),
                     color=col, lw=3.2 if best else 1.8, dashed=not best)
            box(ax, x - 9, 12.5, 18, 5.6,
                face=ORANGE_FILL if best else CANVAS, edge=col,
                lw=2.8 if best else 2.0)
            text(ax, x, 16.0, f"b@{b:.2f}", size=11.5, color=col)
            text(ax, x, 13.6, f"{GAINS[k]:.4f}", size=13, color=INK, mono=True)
        text(ax, sx(BOUNDS[BEST]), BAR_TOP + 5.6, "best gain", size=13,
             color=ORANGE, weight="bold")

    caption(ax, "With bins, only bin boundaries are split candidates -- not every point gap.")
    save(f, VIZ, state)


if __name__ == "__main__":
    for st in ["raw-points", "binned", "best-boundary"]:
        render(st)
