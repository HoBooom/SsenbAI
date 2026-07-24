"""V1 pipeline DAG — raw schema -> numeric/categorical branch -> joined matrix -> model.
states: fit (train-only statistics stage), transform (serving replay stage).
data: usage(numeric) + plan(categorical), 4 nodes. run: python safe-pipeline-assembly-v1.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "safe-pipeline-assembly-v1"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def node(ax, x, y, w, h, s, sub, active, edge=PRIMARY):
    e, fa = (ORANGE, ORANGE_FILL) if active else (edge, CANVAS)
    box(ax, x, y, w, h, face=fa, edge=e, lw=(3.2 if active else 2.4), r=1.4)
    text(ax, x + w / 2, y + h - 3.6, s, size=13, weight="bold")
    text(ax, x + w / 2, y + 3.2, sub, size=10.5, color=MUTED)


def draw(state):
    f, ax = new_canvas()
    fit = (state == "fit")
    title(ax, "Pipeline DAG  (preprocess is part of the model artifact)",
          "fit statistics are learned on train only; transform replays them at serving")
    node(ax, 8, 34, 22, 14, "raw schema", "usage, plan", False)
    node(ax, 38, 46, 22, 12, "num branch", "impute+scale", fit)
    node(ax, 38, 24, 22, 12, "cat branch", "one-hot plan", fit)
    node(ax, 70, 34, 22, 14, "joined matrix", "4 columns", False)
    node(ax, 100, 34, 20, 14, "model", "score", False)
    arrow(ax, 30, 41, 38, 52, color=INK, lw=2.4)
    arrow(ax, 30, 41, 38, 30, color=INK, lw=2.4)
    arrow(ax, 60, 52, 70, 44, color=INK, lw=2.4)
    arrow(ax, 60, 30, 70, 40, color=INK, lw=2.4)
    arrow(ax, 92, 41, 100, 41, color=INK, lw=2.4)
    msg = ("FIT: medians and scale come from train rows only (holdout blocked)"
           if fit else "TRANSFORM: the same frozen statistics replay on serving rows")
    text(ax, W / 2, 15, msg, size=14, color=(ORANGE if fit else PRIMARY), weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["fit", "transform"]:
        draw(s)


if __name__ == "__main__":
    render()
