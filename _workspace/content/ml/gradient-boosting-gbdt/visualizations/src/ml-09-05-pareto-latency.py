#!/usr/bin/env python3
"""V9-5-5 validation x latency Pareto board.

Scatter: x=latency(ms), y=validation metric, point size=model bytes. Fixed
candidates A/B/C. latency-cap line + score-floor line. States: batch, realtime —
surviving candidates + labels change. Fixed coords/sizes, no CJK inside frame.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-05-pareto-latency"

# fixed candidates: (name, latency_ms, val_metric, marker_area, bytes_label)
CANDS = [
    ("A", 180.0, 0.860, 1500.0, "1900 trees"),
    ("B", 90.0, 0.845, 750.0, "800 trees"),
    ("C", 40.0, 0.828, 320.0, "300 trees"),
]

# per state: (latency cap ms, score floor)
BUDGET = {
    "batch":    (200.0, 0.840),
    "realtime": (110.0, 0.820),
}

PX0, PX1 = 22.0, 112.0
PY0, PY1 = 15.0, 50.0
LAT_MAX = 220.0
V0, V1 = 0.80, 0.88


def xmap(lat):
    return PX0 + lat / LAT_MAX * (PX1 - PX0)


def ymap(v):
    return PY0 + (v - V0) / (V1 - V0) * (PY1 - PY0)


def render(state):
    f, ax = new_fig()
    cap, floor = BUDGET[state]
    title(ax, "Top validation score is not automatically deployable",
          sub="x = latency (ms)   y = validation metric   point size = model bytes")

    # budget-ok region (latency<=cap, val>=floor)
    rx0, rx1 = xmap(0.0), xmap(cap)
    ry0, ry1 = ymap(floor), PY1
    box(ax, rx0, ry0, rx1 - rx0, ry1 - ry0, face=PRIMARY_FILL, edge=PRIMARY_FILL,
        lw=0, z=1, alpha=0.5)

    # frame + grid
    box(ax, PX0, PY0, PX1 - PX0, PY1 - PY0, face="none", edge=INK, lw=2.4, z=2)
    for lat in [0, 50, 100, 150, 200]:
        gx = xmap(lat)
        hairline(ax, gx, PY0, gx, PY1, color=FAINT, lw=1.0)
        text(ax, gx, PY0 - 2.6, str(lat), size=12, color=MUTED, weight="normal")
    for v in [0.80, 0.82, 0.84, 0.86, 0.88]:
        gy = ymap(v)
        hairline(ax, PX0, gy, PX1, gy, color=FAINT, lw=1.0)
        text(ax, PX0 - 2.2, gy, f"{v:.2f}", size=11, color=MUTED, ha="right",
             weight="normal")
    text(ax, (PX0 + PX1) / 2, PY0 - 6.2, "latency (ms)", size=13, color=MUTED,
         weight="normal")

    # budget lines
    cx = xmap(cap)
    ax.plot([cx, cx], [PY0, PY1], color=ORANGE, lw=2.4, ls=(0, (5, 3)), zorder=3)
    text(ax, cx, PY1 + 2.2, f"latency cap {int(cap)}ms", size=12, color=ORANGE)
    fy = ymap(floor)
    ax.plot([PX0, PX1], [fy, fy], color="#b23b3b", lw=2.4, ls=(0, (5, 3)), zorder=3)
    text(ax, PX1 + 1.0, fy, f"score floor {floor:.2f}", size=11, color="#b23b3b",
         ha="left")

    # candidates
    for (nm, lat, val, area, blab) in CANDS:
        px, py = xmap(lat), ymap(val)
        ok = (lat <= cap) and (val >= floor)
        col = PRIMARY if ok else "#b23b3b"
        ax.scatter([px], [py], s=area, facecolor=(PRIMARY_FILL if ok else ORANGE_FILL),
                   edgecolor=col, linewidths=2.6, zorder=5)
        text(ax, px, py, nm, size=16, color=col, z=6)
        if ok:
            tag = "deploy"
        elif lat > cap:
            tag = "over budget"
        else:
            tag = "below floor"
        badge(ax, px, py - 7.2, tag, face=(PRIMARY if ok else "#b23b3b"), size=11,
              pad_w=0.62 * len(tag) + 3.0)
        text(ax, px, py + 6.4, blab, size=10, color=MUTED, weight="normal")

    if state == "batch":
        caption(ax, "Batch: A & B pass; C falls below the score floor")
    else:
        caption(ax, "Realtime: B & C pass; top-score A is over the latency budget -> cannot deploy")

    save(f, VIZ, state)


if __name__ == "__main__":
    for st in ["batch", "realtime"]:
        render(st)
