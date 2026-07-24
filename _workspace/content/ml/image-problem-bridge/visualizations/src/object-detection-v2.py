"""V2 · letterbox 역변환. 상태: original·letterboxed·recovered.
데이터: 원본 640x480·letterbox tensor·scale/pad 고정. 실행: python object-detection-v2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v2"
STAGES = {
    "original":    ((2.6, 2.4, 6.0, 4.4), (3.6, 3.4, 2.2, 1.8), "-", INK,
                    "original 640x480, box in original coords"),
    "letterboxed": ((2.6, 2.0, 6.0, 5.0), (3.6, 3.4, 2.2, 1.5), (0, (2, 2)), ORANGE,
                    "letterbox: scale 0.8 + pad 40px top/bottom"),
    "recovered":   ((2.6, 2.4, 6.0, 4.4), (3.6, 3.4, 2.2, 1.8), "-", PRIMARY,
                    "remove pad then divide by scale -> original box"),
}


def draw(ax, state):
    title(ax, "letterbox inverse transform", "un-pad, then un-scale, in reverse order")
    img, bx, ls, col, cap = STAGES[state]
    box(ax, *img, edge=INK, face="#eef1f5", lw=2.4)
    if state == "letterboxed":
        # pad bands
        box(ax, img[0], img[1], img[2], 0.7, edge="none", face="#dfe3ea")
        box(ax, img[0], img[1] + img[3] - 0.7, img[2], 0.7, edge="none", face="#dfe3ea")
        text(ax, img[0] + img[2] / 2, img[1] + 0.35, "pad", fs=13, col=MUTED, ha="center")
    box(ax, *bx, edge=col, face="none", lw=3.2, ls=ls)
    text(ax, bx[0] + 0.1, bx[1] + bx[3] + 0.2, "box", fs=13, col=col, bold=True)
    text(ax, 9.8, 5.6, state, fs=20, col=col, bold=True)
    text(ax, 9.8, 4.9, cap, fs=14, col=INK)
    text(ax, 9.8, 3.4, "scale = 0.8", fs=15, col=MUTED)
    text(ax, 9.8, 2.9, "pad = (0, 40)", fs=15, col=MUTED)


for s in ["original", "letterboxed", "recovered"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
