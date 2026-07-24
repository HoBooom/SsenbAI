"""V5 · top-k와 ontology. 상태: k1·k3·k5 (순위 + class 계층).
데이터: score 정렬·taxonomy 고정. 실행: python image-classification-v5.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v5"
RANKED = [("Golden Retriever", 0.61, "Dog"), ("Labrador", 0.20, "Dog"),
          ("Cat", 0.09, "Cat"), ("Fox", 0.06, "Animal"), ("Car", 0.04, "Vehicle")]
KMAP = {"k1": 1, "k3": 3, "k5": 5}


def draw(ax, state):
    k = KMAP[state]
    title(ax, "top-k and ontology", "top-k is candidate rank, not answer count")
    # ranked table
    for i, (name, sc, parent) in enumerate(RANKED):
        y = 6.4 - i * 0.95
        on = i < k
        col = PRIMARY if on else FAINT
        box(ax, 0.8, y, 6.6, 0.8, edge=(PRIMARY if on else FAINT),
            face=(PRIMARY_FILL if on else "#ffffff"), lw=2.0)
        text(ax, 1.0, y + 0.4, f"#{i+1}", fs=15, col=col, bold=True)
        text(ax, 2.0, y + 0.4, name, fs=15, col=INK, bold=on)
        text(ax, 7.2, y + 0.4, f"{sc:.2f}", fs=15, col=INK, ha="right")
    # taxonomy tree (right)
    text(ax, 9.0, 6.9, "taxonomy", fs=16, col=INK, bold=True)
    chip(ax, 9.0, 6.0, "Animal", w=2.6, h=0.6, face="#eef1f5", edge=MUTED, fs=14)
    chip(ax, 10.4, 5.1, "Dog", w=2.2, h=0.6, face=PRIMARY_FILL, edge=PRIMARY, fs=14)
    chip(ax, 12.8, 4.4, "Golden R.", w=2.4, h=0.55, face="#ffffff", edge=PRIMARY, fs=12)
    chip(ax, 12.8, 3.7, "Labrador", w=2.4, h=0.55, face="#ffffff", edge=PRIMARY, fs=12)
    ax.plot([10.3, 10.4], [6.3, 5.4], color=MUTED, lw=1.8)
    ax.plot([11.5, 12.8], [5.1, 4.65], color=PRIMARY, lw=1.8)
    ax.plot([11.5, 12.8], [5.1, 3.95], color=PRIMARY, lw=1.8)
    text(ax, 8.0, 1.5, f"k = {k}: top {k} candidates shown", fs=17, col=ORANGE, ha="center", bold=True)
    text(ax, 8.0, 0.95, "top-3 share parent 'Dog'", fs=14, col=MUTED, ha="center")


for s in ["k1", "k3", "k5"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
