"""V1 baseline ladder — Dummy/Logistic/RF/GBDT holdout AUC on the same synthetic split.
states: dummy, logistic, rf, gbdt (highlight one model bar). Dummy 0.5 is the floor.
data: measured (tools/viz venv, seed 42): 0.500/0.858/0.914/0.931.
run: python model-threshold-review-v1.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "model-threshold-review-v1"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODELS = [("Dummy", 0.500), ("Logistic", 0.858), ("RF", 0.914), ("GBDT", 0.931)]
STATES = {"dummy": 0, "logistic": 1, "rf": 2, "gbdt": 3}


def draw(state):
    f, ax = new_canvas()
    title(ax, "Baseline ladder  (holdout AUC, same synthetic split, seed 42)",
          "every candidate must clear the Dummy 0.5 floor before complexity is discussed")
    ai = STATES[state]
    n = 4; bw = 16; gap = 12; x0 = 18; ybase = 22; hmax = 34
    # axis floor line at AUC 0.5
    y05 = ybase + (0.5 / 1.0) * hmax
    ax.plot([x0 - 4, 120], [y05, y05], color=ORANGE, lw=2.0, ls="--", zorder=1)
    text(ax, 119, y05 + 2.4, "Dummy floor 0.5", size=12, color=ORANGE,
         weight="bold", ha="right")
    for i, (name, auc) in enumerate(MODELS):
        x = x0 + i * (bw + gap)
        hh = auc * hmax
        active = (i == ai)
        face, edge = (PRIMARY_FILL, PRIMARY) if active else (FAINT_FILL, MUTED)
        box(ax, x, ybase, bw, hh, face=face, edge=edge, lw=(3.2 if active else 2.2))
        text(ax, x + bw / 2, ybase + hh + 2.6, "%.3f" % auc, size=15, weight="bold",
             color=(PRIMARY if active else INK))
        text(ax, x + bw / 2, ybase - 3.2, name, size=13.5, weight="bold")
        if i > 0:
            text(ax, x + bw / 2, ybase + hh - 4, "+%.3f" % (auc - 0.5), size=11,
                 color=MUTED)
    name, auc = MODELS[ai]
    text(ax, W / 2, 12, "%s AUC = %.3f  (gain over baseline %.3f)" % (name, auc, auc - 0.5),
         size=14, color=PRIMARY, weight="bold")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["dummy", "logistic", "rf", "gbdt"]:
        draw(s)


if __name__ == "__main__":
    render()
