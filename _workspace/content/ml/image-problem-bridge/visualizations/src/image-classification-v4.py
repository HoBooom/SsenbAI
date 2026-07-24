"""V4 · crop 실패 overlay. 상태: original·train-crop·serving-crop.
데이터: 원본 viewport·대상 위치 고정. 실행: python image-classification-v4.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v4"
# image viewport and target position fixed
IMG = (3.0, 2.0, 8.0, 5.0)
TARGET = (5.2, 3.2, 2.0, 1.8)   # small object
CROPS = {
    "original":     (IMG, "-", INK, "full image seen"),
    "train-crop":   ((4.2, 2.6, 5.6, 3.8), "-", PRIMARY, "target kept inside crop"),
    "serving-crop": ((7.0, 2.6, 3.6, 3.8), (0, (2, 2)), ORANGE, "target CUT — shortcut risk"),
}


def draw(ax, state):
    title(ax, "crop failure overlay", "serving crop is part of train-serving parity")
    box(ax, *IMG, edge=INK, face="#eef1f5", lw=2.4)
    text(ax, IMG[0] + 0.2, IMG[1] + IMG[3] - 0.35, "IMAGE", fs=15, col=MUTED, bold=True)
    # target object
    box(ax, *TARGET, edge=PRIMARY, face=PRIMARY_FILL, lw=2.4, alpha=0.9)
    text(ax, TARGET[0] + 1.0, TARGET[1] + 0.9, "obj", fs=13, col=PRIMARY, ha="center", bold=True)
    crop, ls, col, cap = CROPS[state]
    if state != "original":
        box(ax, *crop, edge=col, face="none", lw=3.2, ls=ls)
        # hatch cut target if serving
        if state == "serving-crop":
            ax.add_patch(Rectangle(TARGET[:2], TARGET[2], TARGET[3], facecolor="none",
                         edgecolor=ORANGE, hatch="xx", lw=0.0, zorder=3))
    text(ax, 11.4, 5.6, state, fs=20, col=col, bold=True)
    text(ax, 11.4, 4.9, cap, fs=15, col=INK)


for s in ["original", "train-crop", "serving-crop"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
