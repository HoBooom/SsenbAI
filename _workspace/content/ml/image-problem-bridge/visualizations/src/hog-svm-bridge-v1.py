"""V1 · gradient에서 orientation bin으로. 상태: raw·gradient·histogram.
데이터: 한 8x8 patch·orientation 9 bin 고정. 실행: python hog-svm-bridge-v1.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v1"
# simple diagonal-edge patch intensities (0..1)
PATCH = [
    [0.1, 0.1, 0.1, 0.2, 0.6, 0.9, 0.9, 0.9],
    [0.1, 0.1, 0.2, 0.6, 0.9, 0.9, 0.9, 0.8],
    [0.1, 0.2, 0.6, 0.9, 0.9, 0.9, 0.8, 0.6],
    [0.2, 0.6, 0.9, 0.9, 0.9, 0.8, 0.6, 0.2],
]
HIST = [0.1, 0.15, 0.6, 0.9, 0.7, 0.3, 0.15, 0.1, 0.2]  # 9 bins illustrative


def draw(ax, state):
    title(ax, "gradient -> orientation histogram", "HOG summarizes edge directions")
    ox, oy, s = 1.6, 3.0, 0.55
    R, C = len(PATCH), len(PATCH[0])
    for i in range(R):
        for j in range(C):
            g = PATCH[i][j]
            v = int(255 - g * 150); shade = "#%02x%02x%02x" % (v, v, v)
            cell(ax, ox + j * s, oy + (R - 1 - i) * s, "", s=s, face=shade, edge=FAINT, lw=0.8)
    text(ax, ox, oy + R * s + 0.3, "8x8 patch", fs=15, col=MUTED, bold=True)
    if state in ("gradient", "histogram"):
        # gradient arrows over patch
        for i in range(0, R, 1):
            for j in range(0, C, 2):
                cx = ox + j * s + s / 2; cy = oy + (R - 1 - i) * s + s / 2
                arrow(ax, cx - 0.18, cy - 0.18, cx + 0.18, cy + 0.18, col=PRIMARY, lw=1.6, ms=8)
        text(ax, 6.6, 6.0, "gradient gx, gy", fs=15, col=PRIMARY, bold=True)
    if state == "histogram":
        # 9-bin histogram
        bx, by = 8.4, 2.6
        for k, h in enumerate(HIST):
            bar(ax, bx + k * 0.62, by, 0.5, h * 3.6, face=(PRIMARY if h == max(HIST) else FAINT), edge=INK)
        text(ax, bx, by + 4.0, "orientation bins (9)", fs=15, col=INK, bold=True)
        text(ax, bx, by - 0.5, "0   20  40  60 ...  160 deg", fs=12, col=MUTED, mono=True)
    text(ax, 1.6, 1.5, "state: " + state, fs=15, col=MUTED)
    text(ax, 1.6, 1.0, "edge direction, not object meaning", fs=14, col=MUTED)


for s in ["raw", "gradient", "histogram"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
