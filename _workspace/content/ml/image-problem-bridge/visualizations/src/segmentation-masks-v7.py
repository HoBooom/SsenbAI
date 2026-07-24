"""V7 · visible·amodal mask. 상태: visible·amodal.
데이터: 앞 객체(front)·뒤 객체(back) 순서 고정. 실행: python segmentation-masks-v7.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "segmentation-masks-v7"
BACK = [(4.0, 2.6), (9.0, 2.6), (9.0, 5.8), (4.0, 5.8)]     # back object rectangle
FRONT = [(6.6, 2.0), (10.6, 2.0), (10.6, 6.6), (6.6, 6.6)]  # front object occludes right part


def draw(ax, state):
    title(ax, "visible vs amodal mask", "answer scope depends on the task")
    # front object always drawn (context)
    ax.add_patch(Polygon(FRONT, closed=True, facecolor="#eef1f5", edgecolor=MUTED, lw=2.4, zorder=4))
    text(ax, 8.6, 6.9, "front object (occluder)", fs=13, col=MUTED, ha="center")
    if state == "visible":
        # only the non-occluded part of back object (left of x=6.6)
        vis = [(4.0, 2.6), (6.6, 2.6), (6.6, 5.8), (4.0, 5.8)]
        ax.add_patch(Polygon(vis, closed=True, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.8, zorder=3))
        text(ax, 5.3, 4.2, "visible", fs=15, col=PRIMARY, ha="center", bold=True)
        text(ax, 11.6, 4.4, "visible pixels only", fs=15, col=PRIMARY, bold=True)
        text(ax, 11.6, 3.7, "hidden part excluded", fs=13, col=MUTED)
    else:
        vis = [(4.0, 2.6), (6.6, 2.6), (6.6, 5.8), (4.0, 5.8)]
        ax.add_patch(Polygon(vis, closed=True, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.8, zorder=3))
        # amodal estimated behind front (hatch)
        hid = [(6.6, 2.6), (9.0, 2.6), (9.0, 5.8), (6.6, 5.8)]
        ax.add_patch(Polygon(hid, closed=True, facecolor="none", edgecolor=PRIMARY, lw=2.4,
                     ls=(0, (3, 2)), hatch="///", zorder=5))
        text(ax, 5.3, 4.2, "visible", fs=15, col=PRIMARY, ha="center", bold=True)
        text(ax, 7.8, 4.2, "amodal", fs=14, col=PRIMARY, ha="center", bold=True)
        text(ax, 11.6, 4.4, "visible + hidden est.", fs=15, col=PRIMARY, bold=True)
        text(ax, 11.6, 3.7, "occluded pixels: ~9", fs=13, col=MUTED)
    text(ax, 11.6, 5.4, state, fs=20, col=INK, bold=True)


for s in ["visible", "amodal"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
