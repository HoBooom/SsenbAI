"""V4 · mask 보간 비교. 상태: nearest·linear.
데이터: 2x2 [[0,1],[1,0]] -> 4x4. nearest는 실습 ml-16-04-mask-resize 결과와 정합.
실행: python segmentation-masks-v4.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v4"
NEAREST = [[0, 0, 1, 1], [0, 0, 1, 1], [1, 1, 0, 0], [1, 1, 0, 0]]
# bilinear then rounded introduces fake mid values (illustrative)
LINEAR = [[0.0, 0.3, 0.7, 1.0], [0.3, 0.5, 0.5, 0.7],
          [0.7, 0.5, 0.5, 0.3], [1.0, 0.7, 0.3, 0.0]]


def draw(ax, state):
    title(ax, "categorical mask resize", "use nearest, not bilinear, for class ids")
    # source 2x2
    text(ax, 1.6, 6.8, "source 2x2", fs=15, col=MUTED, bold=True)
    src = [[0, 1], [1, 0]]
    for i in range(2):
        for j in range(2):
            cell(ax, 1.6 + j * 1.0, 4.6 - i * 1.0, str(src[i][j]), s=1.0,
                 face=(PRIMARY_FILL if src[i][j] else "#eef1f5"), edge=INK, lw=1.8, fs=18)
    arrow(ax, 4.2, 4.6, 5.4, 4.6, col=INK, lw=2.4)
    # target 4x4
    ox, oy, s = 6.0, 2.4, 1.0
    G = NEAREST if state == "nearest" else LINEAR
    for i in range(4):
        for j in range(4):
            v = G[i][j]
            if state == "nearest":
                lab = str(v); face = PRIMARY_FILL if v else "#eef1f5"; edge = INK
            else:
                lab = f"{v:.1f}"; fake = v not in (0.0, 1.0)
                face = ORANGE_FILL if fake else ("#eef1f5" if v == 0 else PRIMARY_FILL)
                edge = ORANGE if fake else INK
            cell(ax, ox + j * s, oy + (3 - i) * s, lab, s=s, face=face, edge=edge, lw=1.6, fs=14)
    text(ax, 6.0, 7.0, "target 4x4 (" + state + ")", fs=16, col=INK, bold=True)
    if state == "nearest":
        text(ax, 11.4, 2.0, "unique ids: [0, 1]", fs=16, col=PRIMARY, bold=True)
    else:
        text(ax, 11.0, 2.0, "fake mid ids appear!", fs=15, col=ORANGE, bold=True)


for s in ["nearest", "linear"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
