"""V3 · IoU 0.5·0.75 match. 상태: t05·t075 (같은 box, 판정이 다름).
데이터: 동일 box 쌍, IoU=0.62 고정. 실행: python metrics-error-gallery-v3.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v3"
IOU = 0.62
TH = {"t05": 0.50, "t075": 0.75}


def draw(ax, state):
    thr = TH[state]
    verdict = "TP" if IOU >= thr else "FP"
    col = PRIMARY if verdict == "TP" else ORANGE
    title(ax, "IoU threshold changes the label", "same prediction, different TP/FP")
    # boxes
    box(ax, 2.6, 2.6, 4.0, 3.4, edge=INK, face="none", lw=3.0)
    text(ax, 2.7, 6.15, "truth", fs=14, col=INK, bold=True)
    box(ax, 3.6, 3.4, 4.0, 3.4, edge=PRIMARY, face="none", lw=3.0, ls=(0, (4, 2)))
    text(ax, 6.4, 6.9, "prediction", fs=14, col=PRIMARY, bold=True)
    # intersection hatch
    ax.add_patch(Rectangle((3.6, 3.4), 3.0, 2.6, facecolor=ORANGE_FILL, edgecolor=ORANGE,
                 hatch="///", lw=1.2, zorder=1))
    text(ax, 9.6, 6.0, f"IoU = {IOU:.2f}", fs=22, col=INK, bold=True)
    text(ax, 9.6, 5.0, f"threshold = {thr:.2f}", fs=18, col=MUTED, bold=True)
    box(ax, 9.6, 3.4, 4.0, 1.1, edge=col, face=(PRIMARY_FILL if verdict == "TP" else ORANGE_FILL), lw=2.6)
    text(ax, 11.6, 3.95, f"verdict: {verdict}", fs=20, col=col, ha="center", bold=True)
    text(ax, 8.0, 1.5, "TP at 0.50 becomes FP at 0.75", fs=15, col=MUTED, ha="center")


for s in ["t05", "t075"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
