"""V7 · 미표기 후보 조사. 상태: model-error·missing-annotation·ambiguous.
데이터: model-only candidate 고정. 실행: python object-detection-v7.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v7"
CFG = {
    "model-error":       (ORANGE, "false positive", "model saw nothing real"),
    "missing-annotation":(PRIMARY, "true, un-annotated", "dataset was incomplete"),
    "ambiguous":         (MUTED, "needs review", "reviewer cannot decide"),
}


def draw(ax, state):
    col, verdict, why = CFG[state]
    title(ax, "un-annotated candidate review", "model-only box is not auto false positive")
    box(ax, 1.8, 2.4, 6.4, 4.4, edge=INK, face="#eef1f5", lw=2.4)
    # annotation box (solid) + model-only candidate (dashed ?)
    box(ax, 2.6, 3.4, 2.0, 1.8, edge=INK, face="none", lw=2.8)
    text(ax, 3.6, 3.15, "annotated", fs=12, col=INK, ha="center")
    box(ax, 5.4, 4.0, 2.0, 1.8, edge=ORANGE, face="none", lw=2.8, ls=(0, (3, 2)))
    text(ax, 6.4, 4.9, "?", fs=26, col=ORANGE, ha="center", va="center", bold=True)
    text(ax, 6.4, 3.75, "model-only", fs=12, col=ORANGE, ha="center")
    # three review branches, selected highlighted
    ys = [6.2, 4.7, 3.2]
    names = ["model error", "missing annotation", "ambiguous"]
    keys = ["model-error", "missing-annotation", "ambiguous"]
    for y, nm, ky in zip(ys, names, keys):
        on = (ky == state)
        c = CFG[ky][0]
        box(ax, 9.6, y, 5.4, 1.2, edge=(c if on else FAINT),
            face=(ORANGE_FILL if on and ky == "model-error" else (PRIMARY_FILL if on and ky != "model-error" else "#ffffff")), lw=(3.0 if on else 1.8))
        text(ax, 9.85, y + 0.75, nm, fs=15, col=INK, bold=on)
        if on:
            text(ax, 9.85, y + 0.32, CFG[ky][1] + " — " + CFG[ky][2], fs=13, col=c, bold=True)
    text(ax, 8.0, 1.4, "human reviewer decides the bucket", fs=15, col=MUTED, ha="center")


for s in ["model-error", "missing-annotation", "ambiguous"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
