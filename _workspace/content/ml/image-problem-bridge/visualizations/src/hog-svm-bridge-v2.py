"""V2 · cell 크기 비교. 상태: c2·c4·c8 (pixels_per_cell).
데이터: 동일 patch, cell grid 2x2/4x4/8x8 + feature length. 실행: python hog-svm-bridge-v2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v2"
CFG = {
    "c2": (2, "fine — small strokes kept, more noise", 4 * 4 * 9),
    "c4": (4, "balanced (this lesson's setting)", 2 * 2 * 9),
    "c8": (8, "coarse — small strokes averaged out", 1 * 1 * 9),
}
IMG = 8  # 8x8 patch


def draw(ax, state):
    step, note, flen = CFG[state]
    title(ax, "cell size vs spatial resolution", "larger cell: shorter feature, lost detail")
    ox, oy, S = 3.0, 2.2, 0.62
    # 8x8 patch shaded
    for i in range(IMG):
        for j in range(IMG):
            g = 0.2 + 0.6 * ((i + j) % 3 == 0)
            v = int(255 - g * 120); shade = "#%02x%02x%02x" % (v, v, v)
            cell(ax, ox + j * S, oy + (IMG - 1 - i) * S, "", s=S, face=shade, edge="#eaeaea", lw=0.4)
    # cell grid overlay
    ncell = IMG // step
    for a in range(ncell + 1):
        ax.plot([ox, ox + IMG * S], [oy + a * step * S, oy + a * step * S], color=PRIMARY, lw=2.2, zorder=5)
        ax.plot([ox + a * step * S, ox + a * step * S], [oy, oy + IMG * S], color=PRIMARY, lw=2.2, zorder=5)
    text(ax, ox, oy + IMG * S + 0.3, f"pixels_per_cell = {step}x{step}", fs=17, col=PRIMARY, bold=True)
    text(ax, 9.4, 5.6, state, fs=22, col=INK, bold=True)
    text(ax, 9.4, 4.7, f"feature length = {flen}", fs=17, col=ORANGE, bold=True)
    text(ax, 9.4, 3.8, note, fs=14, col=INK)


for s in ["c2", "c4", "c8"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
