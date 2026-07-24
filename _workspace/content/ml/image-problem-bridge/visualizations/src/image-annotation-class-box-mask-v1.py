"""V1 · asset과 annotation 결합. 상태: linked(join 성공)·broken(provenance 없음).
데이터: ImageID 'oi-7f3a' 고정. 실행: python image-annotation-class-box-mask-v1.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v1"
IMAGEID = "ImageID oi-7f3a"
ROWS = ["image metadata", "class label", "bounding box", "instance mask"]


def draw(ax, state):
    title(ax, "asset & annotation join", "same ImageID, separate provenance")
    # left: image placeholder
    box(ax, 1.0, 2.3, 4.2, 4.2, edge=INK, face="#eef1f5", lw=2.6)
    text(ax, 3.1, 5.7, "IMAGE", fs=22, col=MUTED, ha="center", bold=True)
    text(ax, 3.1, 5.0, "placeholder", fs=15, col=MUTED, ha="center")
    text(ax, 3.1, 2.75, IMAGEID, fs=14, col=INK, ha="center", mono=True)
    # right: annotation table rows
    tx, tw = 9.6, 5.4
    ys = [5.9, 4.7, 3.5, 2.3]
    for r, y in zip(ROWS, ys):
        ok = not (state == "broken" and r == "instance mask")
        ecol = PRIMARY if ok else ORANGE
        fcol = PRIMARY_FILL if ok else ORANGE_FILL
        box(ax, tx, y, tw, 1.0, edge=ecol, face=fcol, lw=2.2)
        text(ax, tx + 0.25, y + 0.63, r, fs=15, col=INK, bold=True)
        key = IMAGEID if ok else "join key: MISSING"
        text(ax, tx + 0.25, y + 0.28, key, fs=12, col=(INK if ok else ORANGE), mono=True)
        # connector
        ls = "-" if ok else (0, (2, 2))
        ax.plot([5.2, tx], [4.4, y + 0.5], color=ecol, lw=2.2, ls=ls, zorder=1)
    lab = "join OK — provenance matched" if state == "linked" else "join BROKEN — do not overlay"
    text(ax, 8.0, 1.2, lab, fs=17, col=(PRIMARY if state == "linked" else ORANGE),
         ha="center", bold=True)


for s in ["linked", "broken"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
