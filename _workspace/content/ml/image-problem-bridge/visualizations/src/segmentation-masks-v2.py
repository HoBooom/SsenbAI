"""V2 · semantic과 instance 대조. 상태: semantic·instance.
데이터: 같은 class의 떨어진 두 영역 고정. 실행: python segmentation-masks-v2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v2"
GRID = [
    [0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 0],
    [0, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 1, 0],
]
# instance id per cell (0 bg, else instance)
INST = [
    [0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 2, 0],
    [0, 1, 1, 0, 2, 0],
    [0, 0, 0, 0, 2, 0],
]


def draw(ax, state):
    title(ax, "semantic vs instance", "same class, different identity ids")
    ox, oy, s = 4.0, 2.2, 1.0
    R, C = len(GRID), len(GRID[0])
    for i in range(R):
        for j in range(C):
            v = GRID[i][j]
            if not v:
                cell(ax, ox + j * s, oy + (R - 1 - i) * s, "", s=s, face="#ffffff", edge=FAINT, lw=1.6)
                continue
            if state == "semantic":
                cell(ax, ox + j * s, oy + (R - 1 - i) * s, "1", s=s, face=PRIMARY_FILL,
                     edge=PRIMARY, lw=1.8, fs=16)
            else:
                iid = INST[i][j]
                face = PRIMARY_FILL if iid == 1 else ORANGE_FILL
                edge = PRIMARY if iid == 1 else ORANGE
                cell(ax, ox + j * s, oy + (R - 1 - i) * s, str(iid), s=s, face=face, edge=edge, lw=1.8, fs=16)
    text(ax, 11.4, 5.6, state, fs=20, col=INK, bold=True)
    if state == "semantic":
        text(ax, 11.4, 4.7, "all class 1", fs=15, col=PRIMARY, bold=True)
        text(ax, 11.4, 4.1, "count unknown", fs=14, col=MUTED)
    else:
        text(ax, 11.4, 4.7, "instance 1 and 2", fs=15, col=INK, bold=True)
        text(ax, 11.4, 4.1, "ids have no order", fs=14, col=MUTED)


for s in ["semantic", "instance"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
