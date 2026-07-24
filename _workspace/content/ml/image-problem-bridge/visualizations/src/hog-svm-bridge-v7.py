"""V7 · CV 트랙 handoff map. 상태: classification·detection·segmentation branch.
데이터: 공통 입력 placeholder 고정. 실행: python hog-svm-bridge-v7.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v7"
BRANCH = {
    "classification": (5.9, "image-level logits", "class labels"),
    "detection":      (3.9, "box + class + conf", "bounding boxes"),
    "segmentation":   (1.9, "pixel mask", "per-pixel labels"),
}


def draw(ax, state):
    title(ax, "CV track handoff map", "one baseline does not replace three task heads")
    chip(ax, 0.6, 4.1, "HOG+SVM", w=2.6, h=1.0, face="#eef1f5", edge=MUTED, fs=15)
    arrow(ax, 3.2, 4.6, 4.0, 4.6, col=INK, lw=2.4)
    chip(ax, 4.0, 4.1, "CNN backbone", w=3.0, h=1.0, face=PRIMARY_FILL, edge=PRIMARY, fs=15)
    for name, (y, out, ann) in BRANCH.items():
        on = (name == state)
        col = PRIMARY if on else FAINT
        arrow(ax, 7.1, 4.6, 8.2, y + 0.5, col=(PRIMARY if on else FAINT), lw=(2.6 if on else 1.6))
        box(ax, 8.2, y, 4.0, 1.0, edge=col, face=(PRIMARY_FILL if on else "#ffffff"), lw=(3.0 if on else 1.6))
        text(ax, 8.4, y + 0.62, name, fs=15, col=INK, bold=on)
        text(ax, 8.4, y + 0.25, out, fs=12, col=(PRIMARY if on else MUTED))
        if on:
            text(ax, 12.5, y + 0.5, "annotation: " + ann, fs=13, col=ORANGE, bold=True)
    text(ax, 8.0, 0.9, "each task needs its own loss, metric, annotation", fs=14, col=MUTED, ha="center")


for s in ["classification", "detection", "segmentation"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
