"""V1 · semantic class overlay. 상태: original·mask·overlay.
데이터: 5x6 class map(0 bg, 1 두 영역, 2 한 영역) 고정. 실행: python segmentation-masks-v1.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v1"
GRID = [
    [0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 2, 0],
    [0, 1, 1, 0, 2, 0],
    [0, 0, 0, 0, 2, 0],
    [1, 1, 0, 0, 0, 0],
]
COL = {0: ("#ffffff", "bg"), 1: (PRIMARY_FILL, "1"), 2: (ORANGE_FILL, "2")}
EDG = {0: FAINT, 1: PRIMARY, 2: ORANGE}


def draw(ax, state):
    title(ax, "semantic class overlay", "two separate areas share the same class id")
    ox, oy, s = 3.4, 1.8, 1.0
    R, C = len(GRID), len(GRID[0])
    for i in range(R):
        for j in range(C):
            v = GRID[i][j]
            if state == "original":
                face, edge, lab = "#eef1f5", FAINT, ""
            elif state == "mask":
                face, edge = COL[v][0], EDG[v]
                lab = str(v) if v else ""
            else:  # overlay
                face = COL[v][0] if v else "#eef1f5"
                edge = EDG[v]
                lab = str(v) if v else ""
            cell(ax, ox + j * s, oy + (R - 1 - i) * s, lab, s=s, face=face, edge=edge,
                 lw=1.8, fs=16, tcol=INK)
    text(ax, 10.6, 5.6, state, fs=20, col=PRIMARY, bold=True)
    text(ax, 10.6, 4.7, "class 1 pixels: 6", fs=15, col=PRIMARY, bold=True)
    text(ax, 10.6, 4.1, "class 2 pixels: 3", fs=15, col=ORANGE, bold=True)
    text(ax, 10.6, 3.2, "count needs instances,", fs=13, col=MUTED)
    text(ax, 10.6, 2.75, "not semantic alone", fs=13, col=MUTED)


for s in ["original", "mask", "overlay"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
