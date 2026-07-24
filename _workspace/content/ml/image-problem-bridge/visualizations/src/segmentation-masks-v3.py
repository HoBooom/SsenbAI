"""V3 · label map과 palette. 상태: palette(색)·raw(숫자 ID).
데이터: raw ID grid 0·1·2·255 고정. 실행: python segmentation-masks-v3.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v3"
GRID = [
    [0, 0, 1, 1],
    [0, 2, 2, 1],
    [255, 2, 2, 255],
    [255, 0, 0, 255],
]
PAL = {0: "#eef1f5", 1: PRIMARY_FILL, 2: ORANGE_FILL, 255: "#d9d9d9"}
EDG = {0: FAINT, 1: PRIMARY, 2: ORANGE, 255: MUTED}
LEG = [(0, "background"), (1, "class 1"), (2, "class 2"), (255, "ignore")]


def draw(ax, state):
    title(ax, "label map vs palette", "stored id is not the display color")
    ox, oy, s = 3.2, 2.4, 1.1
    R, C = len(GRID), len(GRID[0])
    for i in range(R):
        for j in range(C):
            v = GRID[i][j]
            if state == "palette":
                cell(ax, ox + j * s, oy + (R - 1 - i) * s, "", s=s, face=PAL[v], edge=EDG[v], lw=2.0)
            else:
                cell(ax, ox + j * s, oy + (R - 1 - i) * s, str(v), s=s, face="#ffffff",
                     edge=INK, lw=1.8, fs=17)
    # legend
    text(ax, 9.4, 6.6, "legend", fs=16, col=INK, bold=True)
    for k, (v, name) in enumerate(LEG):
        y = 5.7 - k * 0.9
        box(ax, 9.4, y, 0.7, 0.7, edge=EDG[v], face=PAL[v], lw=2.0)
        text(ax, 10.3, y + 0.35, f"id {v} = {name}", fs=15, col=INK)
    text(ax, 9.4, 1.9, "ignore 255 is NOT class 255", fs=15, col=ORANGE, bold=True)
    text(ax, 4.2, 1.7, "state: " + state, fs=15, col=MUTED)


for s in ["palette", "raw"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
