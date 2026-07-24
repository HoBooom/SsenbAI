"""V4 · mask intersection·union. 상태: class0·class1·class2.
데이터: 3x3 truth/pred class map(실습 ml-16-05-mask-metrics와 정합). 실행: python metrics-error-gallery-v4.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v4"
TRUTH = [[0, 1, 1], [0, 2, 2], [0, 2, 1]]
PRED = [[0, 1, 0], [0, 2, 1], [0, 2, 1]]
IOU = {0: 0.750, 1: 0.500, 2: 0.667}
SEL = {"class0": 0, "class1": 1, "class2": 2}


def grid(ax, ox, oy, mat, cid, mode):
    s = 0.9
    for i in range(3):
        for j in range(3):
            v = mat[i][j]
            on = (v == cid)
            face = "#ffffff"; edge = FAINT
            if mode == "map":
                face = {0: "#eef1f5", 1: PRIMARY_FILL, 2: ORANGE_FILL}[v]; edge = INK
            elif mode == "bin":
                face = PRIMARY_FILL if on else "#ffffff"; edge = PRIMARY if on else FAINT
            cell(ax, ox + j * s, oy + (2 - i) * s, (str(v) if mode == "map" else ("1" if on else "0")),
                 s=s, face=face, edge=edge, lw=1.6, fs=15)


def draw(ax, state):
    cid = SEL[state]
    title(ax, "class IoU = pixel intersection / union", f"selected class {cid}")
    text(ax, 1.4, 6.6, "truth map", fs=14, col=MUTED, bold=True)
    grid(ax, 1.4, 3.6, TRUTH, cid, "map")
    text(ax, 4.6, 6.6, "pred map", fs=14, col=MUTED, bold=True)
    grid(ax, 4.6, 3.6, PRED, cid, "map")
    text(ax, 8.2, 6.6, f"truth==class{cid}", fs=13, col=PRIMARY, bold=True)
    grid(ax, 8.2, 3.6, TRUTH, cid, "bin")
    text(ax, 11.4, 6.6, f"pred==class{cid}", fs=13, col=PRIMARY, bold=True)
    grid(ax, 11.4, 3.6, PRED, cid, "bin")
    text(ax, 1.4, 2.4, f"class {cid} IoU = {IOU[cid]:.3f}", fs=18, col=ORANGE, bold=True)
    text(ax, 1.4, 1.7, "mIoU (0,1,2) = 0.639", fs=15, col=INK)


for s in ["class0", "class1", "class2"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
