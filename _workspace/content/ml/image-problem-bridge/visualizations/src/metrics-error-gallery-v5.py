"""V5 · 큰 class와 작은 class. 상태: pixel-acc·miou.
데이터: per-class pixel 수·IoU 고정. 실행: python metrics-error-gallery-v5.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v5"
# (class, pixels, iou)
CLS = [("background", 900, 0.98), ("road", 80, 0.70), ("sign", 20, 0.35)]


def draw(ax, state):
    title(ax, "large class vs small class", "big area score can hide small-class failure")
    # area proportion bar
    box(ax, 2.0, 5.4, 12.0, 1.2, edge=INK, face="#ffffff", lw=2.0)
    total = sum(p for _, p, _ in CLS); x = 2.0
    cols = ["#eef1f5", PRIMARY_FILL, ORANGE_FILL]; ec = [MUTED, PRIMARY, ORANGE]
    for (name, p, iou), c, e in zip(CLS, cols, ec):
        w = p / total * 12.0
        box(ax, x, 5.4, w, 1.2, edge=e, face=c, lw=1.8)
        if w > 1.2:
            text(ax, x + w / 2, 6.0, name, fs=13, col=INK, ha="center", bold=True)
        x += w
    text(ax, 2.0, 6.9, "pixel area share", fs=14, col=MUTED, bold=True)
    # per class iou table
    for k, (name, p, iou) in enumerate(CLS):
        y = 4.2 - k * 0.9
        text(ax, 2.2, y, f"{name:<12} support {p:>4}   IoU {iou:.2f}", fs=15, col=INK, mono=True)
    if state == "pixel-acc":
        text(ax, 2.2, 1.3, "pixel accuracy = 0.94  (background dominates)", fs=17, col=PRIMARY, bold=True)
    else:
        text(ax, 2.2, 1.3, "macro mIoU = (0.98+0.70+0.35)/3 = 0.677", fs=17, col=ORANGE, bold=True)
    text(ax, 12.6, 4.0, state, fs=18, col=INK, ha="center", bold=True)


for s in ["pixel-acc", "miou"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
