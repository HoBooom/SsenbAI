"""V2 · class 상태 카드. 상태: positive(+)·negative(-)·unverified(?).
데이터: 동일 ImageID·class 'Dog' 고정. 실행: python image-annotation-class-box-mask-v2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v2"
CFG = {
    "positive": ("+", "verified present", PRIMARY, PRIMARY_FILL),
    "negative": ("-", "verified absent", INK, "#eef1f5"),
    "unverified": ("?", "not checked (NOT absent)", ORANGE, ORANGE_FILL),
}


def draw(ax, state):
    sym, desc, col, fill = CFG[state]
    title(ax, "class status card", "class 'Dog' on one ImageID")
    box(ax, 2.3, 2.6, 4.4, 4.0, edge=INK, face="#eef1f5", lw=2.6)
    text(ax, 4.5, 5.6, "IMAGE", fs=22, col=MUTED, ha="center", bold=True)
    text(ax, 4.5, 3.0, "ImageID oi-7f3a", fs=13, col=MUTED, ha="center", mono=True)
    # class chip overlay (no box/mask)
    chip(ax, 3.0, 5.9, "Dog", face=fill, edge=col, w=3.0, h=0.9, fs=18)
    # status marker
    ax.add_patch(Circle((10.6, 5.0), 1.0, facecolor=fill, edgecolor=col, lw=3.0, zorder=3))
    text(ax, 10.6, 5.0, sym, fs=52, col=col, ha="center", bold=True)
    text(ax, 10.6, 3.4, state, fs=20, col=col, ha="center", bold=True)
    text(ax, 10.6, 2.8, desc, fs=15, col=INK, ha="center")
    note = "unverified is a review state, not an 'absent' fact" if state == "unverified" \
        else "eval uses only verified scope"
    text(ax, 8.0, 1.3, note, fs=15, col=MUTED, ha="center")


for s in ["positive", "negative", "unverified"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
