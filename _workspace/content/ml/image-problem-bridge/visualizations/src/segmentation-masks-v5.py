"""V5 · 4-connectivity·8-connectivity. 상태: conn4·conn8.
데이터: 대각 접촉 binary grid 고정. 실행: python segmentation-masks-v5.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v5"
BIN = [
    [1, 1, 0, 0],
    [1, 1, 0, 0],
    [0, 0, 1, 1],
    [0, 0, 1, 1],
]
# component labels: conn4 -> 2 components; conn8 -> 1 component (diagonal touch)
LAB4 = [[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 2, 2], [0, 0, 2, 2]]
LAB8 = [[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1]]
COLC = {1: (PRIMARY_FILL, PRIMARY), 2: (ORANGE_FILL, ORANGE)}


def draw(ax, state):
    title(ax, "4- vs 8-connectivity", "diagonal-touch changes the instance count")
    G = LAB4 if state == "conn4" else LAB8
    ncomp = 2 if state == "conn4" else 1
    ox, oy, s = 4.4, 2.4, 1.1
    for i in range(4):
        for j in range(4):
            if BIN[i][j]:
                lab = G[i][j]
                face, edge = COLC[lab]
                cell(ax, ox + j * s, oy + (3 - i) * s, str(lab), s=s, face=face, edge=edge, lw=2.0, fs=18)
            else:
                cell(ax, ox + j * s, oy + (3 - i) * s, "", s=s, face="#ffffff", edge=FAINT, lw=1.4)
    # diagonal touch marker
    ax.add_patch(Circle((ox + 2 * s, oy + 2 * s), 0.16, facecolor=ORANGE, edgecolor=INK, lw=1.5, zorder=5))
    text(ax, 10.4, 5.6, state, fs=22, col=INK, bold=True)
    text(ax, 10.4, 4.7, f"components = {ncomp}", fs=18, col=(ORANGE if ncomp == 1 else PRIMARY), bold=True)
    text(ax, 10.4, 3.6, "orange dot = diagonal", fs=13, col=MUTED)
    text(ax, 10.4, 3.1, "contact point", fs=13, col=MUTED)


for s in ["conn4", "conn8"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
