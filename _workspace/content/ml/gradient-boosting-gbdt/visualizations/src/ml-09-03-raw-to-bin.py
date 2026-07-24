#!/usr/bin/env python3
"""ml-09-03-raw-to-bin (V9-3-4) — raw values -> histogram bins -> simple boundaries.

24 real UCI 'Seconds of Use' values, 5 bins on edges [0,1000,3000,6000,10000,20000].
States raw-points / bin-support / churn-rate reveal points, per-bin support, churn rate.
Bin results (code cell 2, side='right'):
  [0,1000) n=6 churn=0.667 / [1000,3000) n=12 churn=0.667 / [3000,6000) n=3 churn=0.000 /
  [6000,10000) n=1 churn=0.000 / [10000,20000) n=2 churn=0.000. Empty bins -> NA.
All frame text ASCII/mathtext. Numbers hardcoded (deterministic).
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-03-raw-to-bin"

SECONDS = [4370, 960, 2955, 15850, 3833, 700, 1553, 1933, 9318, 1243, 15445, 4695,
           875, 1215, 0, 2268, 1183, 0, 535, 1892, 1733, 1613, 1602, 1792]
Y = [0] * 12 + [1] * 12  # churn label; first 12 = 0, last 12 = 1
EDGES = [0, 1000, 3000, 6000, 10000, 20000]
# bin summary from code cell 2
BINS = [(0, 1000, 6, 0.667), (1000, 3000, 12, 0.667), (3000, 6000, 3, 0.000),
        (6000, 10000, 1, 0.000), (10000, 20000, 2, 0.000)]

AX0, AX1 = 14.0, 122.0
CELLW = (AX1 - AX0) / 5.0  # 5 equal-width bin cells


def bin_of(sec):
    # np.searchsorted(edges, sec, side="right") - 1, clipped to [0,4]
    import bisect
    idx = bisect.bisect_right(EDGES, sec) - 1
    return max(0, min(idx, 4))


def cell_edge(i):
    return AX0 + i * CELLW


def xof(sec):
    # piecewise: equal cell per bin, linear position within the bin range
    i = bin_of(sec)
    lo, hi = EDGES[i], EDGES[i + 1]
    frac = (sec - lo) / (hi - lo)
    frac = min(max(frac, 0.03), 0.97)
    return cell_edge(i) + frac * CELLW


def edge_label(v):
    return "0" if v == 0 else f"{v // 1000}k"


def render(state):
    f, ax = new_fig()
    sub = {"raw-points": "24 raw values on a log seconds axis",
           "bin-support": "count rows per bin (support)",
           "churn-rate": "churn rate per bin (empty bin -> NA)"}[state]
    title(ax, "raw values -> histogram bins", sub=sub)

    # legend for point color
    box(ax, 14, 55.5, 2.2, 2.2, face=ORANGE, edge=ORANGE, lw=1.0)
    text(ax, 17, 56.6, "churn = 1", size=12, color=INK, ha="left")
    box(ax, 34, 55.5, 2.2, 2.2, face=PRIMARY, edge=PRIMARY, lw=1.0)
    text(ax, 37, 56.6, "churn = 0", size=12, color=INK, ha="left")

    # baseline + edge ticks (equal-width cells)
    hairline(ax, AX0, 41.5, AX1, 41.5, color=INK, lw=2.0)
    for i, v in enumerate(EDGES):
        ex = cell_edge(i)
        hairline(ax, ex, 41.5, ex, 30.5, color=FAINT, lw=1.5, dashed=True)
        text(ax, ex, 39.6, edge_label(v), size=11, color=MUTED)
    text(ax, 120, 56.6, "Seconds of Use (equal-width bins)", size=12, color=MUTED, ha="right")

    # 24 points
    for i, s in enumerate(SECONDS):
        px = xof(s)
        row = 49.6 if Y[i] == 1 else 44.6
        py = row + ((i % 3) - 1) * 0.95
        col = ORANGE if Y[i] == 1 else PRIMARY
        box(ax, px - 0.7, py - 0.7, 1.4, 1.4, face=col, edge=col, lw=0.8, z=4)

    # bin cells (equal width)
    for i, (lo, hi, n, churn) in enumerate(BINS):
        x0, x1 = cell_edge(i), cell_edge(i + 1)
        w = x1 - x0
        if state == "raw-points":
            face = CANVAS
        elif state == "bin-support":
            face = PRIMARY_FILL
        else:
            face = ORANGE_FILL if churn > 0 else FAINT_FILL
        box(ax, x0, 30.5, w, 7.0, face=face, edge=INK, lw=2.0)
        text(ax, (x0 + x1) / 2, 36.2, f"B{i}", size=12, color=INK)
        if state == "bin-support":
            text(ax, (x0 + x1) / 2, 33.2, f"n={n}", size=12, color=PRIMARY)
        elif state == "churn-rate":
            text(ax, (x0 + x1) / 2, 33.2, f"{churn:.2f}", size=11, color=ORANGE)

    # summary table
    cx = {"bin": 12, "range": 42, "n": 80, "churn": 104}
    hy = 24.5
    active = {"raw-points": None, "bin-support": "n", "churn-rate": "churn"}[state]
    text(ax, cx["bin"], hy, "bin", size=13, color=MUTED, ha="left")
    text(ax, cx["range"], hy, "seconds range", size=13, color=MUTED, ha="center")
    text(ax, cx["n"], hy, "support n",
         size=13, color=(PRIMARY if active == "n" else MUTED), ha="center")
    text(ax, cx["churn"], hy, "churn rate",
         size=13, color=(ORANGE if active == "churn" else MUTED), ha="center")
    hairline(ax, 8, 22.7, 120, 22.7, color=FAINT, lw=1.6)

    ys = [19.4, 16.2, 13.0, 9.8, 6.6]
    for (lo, hi, n, churn), ry in zip(BINS, ys):
        text(ax, cx["bin"], ry, f"B{BINS.index((lo, hi, n, churn))}", size=12,
             color=INK, ha="left", mono=True)
        text(ax, cx["range"], ry, f"[{lo}, {hi})", size=12, color=INK, ha="center",
             mono=True)
        nstr = str(n) if state in ("bin-support", "churn-rate") else "-"
        text(ax, cx["n"], ry, nstr, size=12,
             color=(PRIMARY if active == "n" else INK), ha="center")
        if state == "churn-rate":
            cstr = f"{churn:.3f}" if n > 0 else "NA"
            text(ax, cx["churn"], ry, cstr, size=12,
                 color=(ORANGE if churn > 0 else MUTED), ha="center")
        else:
            text(ax, cx["churn"], ry, "-", size=12, color=INK, ha="center")

    if state == "raw-points":
        caption(ax, "stratified 12:12 sample -- bin rates show structure, not base rate")
    elif state == "bin-support":
        caption(ax, "most rows land in [0,3000); high bins are sparse (n=1, n=2)")
    else:
        caption(ax, "coarse bins merge nearby values -- speed is not accuracy-free")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("raw-points")
    render("bin-support")
    render("churn-rate")
