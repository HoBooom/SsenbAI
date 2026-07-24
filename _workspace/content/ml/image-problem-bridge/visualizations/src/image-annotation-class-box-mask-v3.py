"""V3 · normalized box 좌표. 상태: normalized(0..1)·pixel(640x480).
데이터: box_norm [0.10,0.20,0.50,0.75], canvas 640x480 → pixel [64,96,320,360].
실행: python image-annotation-class-box-mask-v3.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v3"
NORM = [0.10, 0.20, 0.50, 0.75]
PIX = [64, 96, 320, 360]


def draw(ax, state):
    title(ax, "normalized box -> pixel box", "x uses width, y uses height")
    # canvas region on screen: map [0,1] or [0,W] onto a 7-wide, 5.25-tall panel (4:3)
    ox, oy, pw, ph = 3.0, 1.6, 7.0, 5.25
    box(ax, ox, oy, pw, ph, edge=INK, face="#f5f7fa", lw=2.6)
    if state == "normalized":
        b = NORM; ax_lab = "0.0 .. 1.0"; coords = "[0.10, 0.20, 0.50, 0.75]"; W, H = 1.0, 1.0
    else:
        b = [v / m for v, m in zip(PIX, [640, 480, 640, 480])]
        ax_lab = "640 x 480 px"; coords = "[64, 96, 320, 360]"; W, H = 640, 480
    # box in panel coords (y down in image space -> invert)
    bx = ox + b[0] * pw; bw = (b[2] - b[0]) * pw
    by = oy + (1 - b[3]) * ph; bh = (b[3] - b[1]) * ph
    box(ax, bx, by, bw, bh, edge=PRIMARY, face=PRIMARY_FILL, lw=3.0, alpha=0.85)
    text(ax, bx + 0.15, by + bh - 0.3, "obj", fs=15, col=PRIMARY, bold=True)
    # axis labels
    text(ax, ox, oy - 0.4, "origin (0,0) top-left", fs=13, col=MUTED)
    text(ax, ox + pw, oy + ph + 0.25, ax_lab, fs=16, col=INK, ha="right", bold=True)
    # side panel
    text(ax, 11.0, 6.0, state, fs=22, col=PRIMARY, bold=True)
    text(ax, 11.0, 5.2, "xyxy = " + coords, fs=15, col=INK, mono=True)
    text(ax, 11.0, 4.4, f"scale x by {int(W)}", fs=15, col=INK)
    text(ax, 11.0, 3.8, f"scale y by {int(H)}", fs=15, col=INK)
    text(ax, 11.0, 2.9, "area (half-open)", fs=14, col=MUTED)
    text(ax, 11.0, 2.4, "67584 px", fs=16, col=ORANGE, bold=True)


for s in ["normalized", "pixel"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
