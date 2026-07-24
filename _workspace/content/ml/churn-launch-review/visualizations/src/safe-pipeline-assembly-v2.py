"""V2 train-only statistics — median/mean/scale fit on train, holdout blocked.
states: train-only (leak-free), leaked (holdout entered statistics, optimistic).
data: train rows [10,20,nan,40], holdout blocked. run: python safe-pipeline-assembly-v2.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def draw(state):
    f, ax = new_canvas()
    leaked = (state == "leaked")
    title(ax, "Train-only statistics",
          "impute median and scaler are fit on train; holdout must stay out of the statistics")
    # train box
    box(ax, 10, 30, 44, 24, face=PRIMARY_FILL, edge=PRIMARY, lw=2.6, r=1.6)
    text(ax, 32, 50, "TRAIN rows  usage = [10, 20, nan, 40]", size=13, weight="bold", color=PRIMARY)
    stats = [("median", "20.0"), ("mean(imp)", "22.5"), ("scale", "12.5")]
    for i, (k, v) in enumerate(stats):
        text(ax, 14, 44 - i * 5, k, size=12.5, ha="left")
        text(ax, 50, 44 - i * 5, v, size=12.5, ha="right", weight="bold")
    # holdout box
    hedge = ORANGE if leaked else MUTED
    box(ax, 62, 30, 44, 24, face=(ORANGE_FILL if leaked else FAINT_FILL), edge=hedge, lw=2.6, r=1.6)
    text(ax, 84, 50, "HOLDOUT rows", size=13, weight="bold", color=hedge)
    if leaked:
        arrow(ax, 62, 42, 54, 42, color=ORANGE, lw=2.6, style="-|>")
        text(ax, 84, 42, "values flow into stats", size=12, color=ORANGE, weight="bold")
        text(ax, 84, 36, "-> optimistic evidence", size=12, color=ORANGE)
    else:
        ax.plot([58, 58], [30, 54], color=INK, lw=2.6, ls="--", zorder=3)
        text(ax, 84, 42, "blocked from statistics", size=12, color=MUTED)
        text(ax, 58, 56, "block", size=11.5, weight="bold")
    msg = ("HOLD: holdout entered the fit -> re-fit on train only and log the row manifest"
           if leaked else "leak-free: fit log records train row manifest and statistics")
    text(ax, W / 2, 17, msg, size=13.5, color=(ORANGE if leaked else MUTED),
         weight="bold" if leaked else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["train-only", "leaked"]:
        draw(s)


if __name__ == "__main__":
    render()
