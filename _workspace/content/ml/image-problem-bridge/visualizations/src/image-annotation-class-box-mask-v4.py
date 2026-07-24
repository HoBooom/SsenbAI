"""V4 · box와 mask 정보량. 상태: box-only·mask-only·both.
데이터: 동일 불규칙 물체 윤곽 고정. 실행: python image-annotation-class-box-mask-v4.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v4"
# irregular object polygon (in panel coords)
POLY = [(5.0, 3.0), (7.5, 2.6), (9.2, 3.8), (8.6, 5.6), (6.4, 6.2), (4.6, 5.0)]
# outer box of the polygon
BX = min(p[0] for p in POLY); BY = min(p[1] for p in POLY)
BX2 = max(p[0] for p in POLY); BY2 = max(p[1] for p in POLY)


def draw(ax, state):
    title(ax, "box vs mask information", "box area includes background")
    box(ax, 2.0, 1.6, 12.0, 5.6, edge=FAINT, face="#fbfcfe", lw=1.6)
    if state in ("mask", "both"):
        ax.add_patch(Polygon(POLY, closed=True, facecolor=PRIMARY_FILL,
                     edgecolor=PRIMARY, lw=2.4, hatch="....", zorder=2))
    if state in ("box", "both"):
        box(ax, BX, BY, BX2 - BX, BY2 - BY, edge=ORANGE, face="none", lw=3.0)
    # legend / counts
    text(ax, 2.3, 6.9, {"box": "box only (solid rect)",
                        "mask": "mask only (dot fill)",
                        "both": "box + mask together"}[state],
         fs=17, col=INK, bold=True)
    text(ax, 10.3, 2.55, "box area  = 25 px-units", fs=14, col=ORANGE, bold=True)
    text(ax, 10.3, 2.05, "mask area = 18 px-units", fs=14, col=PRIMARY, bold=True)
    text(ax, 10.3, 1.55, "box interior != object", fs=13, col=MUTED)


for s in ["box", "mask", "both"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
