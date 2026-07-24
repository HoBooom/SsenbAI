"""V6 · boundary band 오류. 상태: full·inset(3x 확대).
데이터: truth·prediction mask 경계 고정. 실행: python segmentation-masks-v6.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v6"
TRUTH = [(3.0, 2.2), (8.4, 2.2), (8.4, 6.4), (3.0, 6.4)]
PRED = [(3.3, 2.5), (8.1, 2.4), (8.6, 6.1), (2.8, 6.6)]


def draw(ax, state):
    title(ax, "boundary band error", "area IoU can hide edge errors on big objects")
    if state == "full":
        ax.add_patch(Polygon(TRUTH, closed=True, facecolor="none", edgecolor=INK, lw=2.8, zorder=3))
        ax.add_patch(Polygon(PRED, closed=True, facecolor="none", edgecolor=PRIMARY, lw=2.6,
                     ls=(0, (4, 2)), zorder=3))
        text(ax, 3.2, 6.8, "truth (solid)  prediction (dashed)", fs=15, col=INK, bold=True)
        text(ax, 10.0, 4.0, "area IoU = 0.94", fs=17, col=PRIMARY, bold=True)
        text(ax, 10.0, 3.3, "looks fine at full view", fs=14, col=MUTED)
        # inset marker
        box(ax, 7.6, 5.4, 1.4, 1.4, edge=ORANGE, face="none", lw=2.2)
        text(ax, 8.3, 5.15, "zoom", fs=12, col=ORANGE, ha="center", bold=True)
    else:
        # 3x zoomed corner: two edges diverge with a hatch band
        box(ax, 2.4, 2.0, 9.0, 5.0, edge=FAINT, face="#fbfcfe", lw=1.6)
        ax.plot([3.0, 10.6], [3.4, 3.4], color=INK, lw=3.2, zorder=3)
        ax.plot([3.0, 10.6], [4.2, 5.2], color=PRIMARY, lw=3.0, ls=(0, (4, 2)), zorder=3)
        ax.add_patch(Polygon([(3.0, 3.4), (10.6, 3.4), (10.6, 5.2), (3.0, 4.2)], closed=True,
                     facecolor=ORANGE_FILL, edgecolor=ORANGE, hatch="///", lw=1.2, zorder=2))
        text(ax, 3.2, 6.5, "3x boundary inset", fs=16, col=INK, bold=True)
        text(ax, 6.8, 4.9, "diff band", fs=15, col=ORANGE, bold=True)
        text(ax, 3.2, 2.4, "boundary pixels off: 42", fs=15, col=ORANGE, bold=True)


for s in ["full", "inset"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
