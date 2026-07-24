"""V2 · mAP 평균 matrix. 상태: class-avg·iou-avg (두 평균 축).
데이터: class(3) x IoU threshold(0.5..0.9) AP matrix 고정. 실행: python metrics-error-gallery-v2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v2"
CLASSES = ["cat", "dog", "car"]
IOUS = ["0.50", "0.75", "0.90"]
AP = [[0.90, 0.72, 0.40], [0.85, 0.66, 0.31], [0.78, 0.55, 0.22]]


def draw(ax, state):
    title(ax, "mAP averaging axes", "name which axis you averaged")
    ox, oy, s = 3.2, 2.6, 1.5
    text(ax, ox + 1.5 * s, oy + 3 * s + 0.4, "IoU threshold ->", fs=15, col=MUTED, ha="center")
    for j, iv in enumerate(IOUS):
        text(ax, ox + j * s + s / 2, oy + 3 * s + 0.1, iv, fs=14, col=INK, ha="center", bold=True)
    for i, cv in enumerate(CLASSES):
        text(ax, ox - 0.5, oy + (2 - i) * s + s / 2, cv, fs=14, col=INK, ha="center", va="center", bold=True)
    for i in range(3):
        for j in range(3):
            hi_row = (state == "class-avg" and j == 0)
            hi_col = (state == "iou-avg" and i == 0)
            face = PRIMARY_FILL if (hi_row or hi_col) else "#ffffff"
            cell(ax, ox + j * s, oy + (2 - i) * s, f"{AP[i][j]:.2f}", s=s,
                 face=face, edge=INK, lw=1.8, fs=17)
    # averaging arrow / result
    if state == "class-avg":
        arrow(ax, ox + 0.75 * 1, oy + 3 * s + 0.05, ox + 0.75, oy - 0.2, col=ORANGE, lw=2.6)
        text(ax, 11.4, 5.2, "average over classes", fs=17, col=ORANGE, bold=True)
        text(ax, 11.4, 4.4, "at IoU 0.50 -> AP50", fs=15, col=INK)
        text(ax, 11.4, 3.7, "(0.90+0.85+0.78)/3", fs=14, col=MUTED)
        text(ax, 11.4, 3.2, "= 0.843", fs=16, col=PRIMARY, bold=True)
    else:
        arrow(ax, ox - 0.1, oy + 2 * s + s / 2, ox + 3 * s + 0.1, oy + 2 * s + s / 2, col=ORANGE, lw=2.6)
        text(ax, 11.4, 5.2, "average over IoU", fs=17, col=ORANGE, bold=True)
        text(ax, 11.4, 4.4, "cat: 0.50..0.90 mean", fs=15, col=INK)
        text(ax, 11.4, 3.7, "(0.90+0.72+0.40)/3", fs=14, col=MUTED)
        text(ax, 11.4, 3.2, "= 0.673", fs=16, col=PRIMARY, bold=True)
    text(ax, 8.0, 1.4, "AP50 != 0.50:0.95 mean", fs=15, col=MUTED, ha="center")


for s in ["class-avg", "iou-avg"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
