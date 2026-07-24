"""V6 · IoU와 Dice 같은 mask. 상태: iou·dice (같은 겹침, 다른 분모).
데이터: 동일 binary mask 쌍, class0 IoU=0.750 Dice=0.857(실습 정합). 실행: python metrics-error-gallery-v6.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v6"
INTER = 6; T_ONLY = 1; P_ONLY = 1   # |A|=7, |B|=7, union=8
# IoU = 6/8 = 0.750 ; Dice = 2*6/(7+7) = 0.857


def draw(ax, state):
    title(ax, "IoU and Dice, same overlap", "different denominators, monotonic relation")
    # venn-like: truth region and pred region overlapping
    ax.add_patch(Circle((5.2, 4.6), 2.0, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.6, zorder=2, alpha=0.7))
    ax.add_patch(Circle((7.0, 4.6), 2.0, facecolor=ORANGE_FILL, edgecolor=ORANGE, lw=2.6, zorder=2, alpha=0.6))
    text(ax, 4.4, 4.6, "truth", fs=15, col=PRIMARY, ha="center", bold=True)
    text(ax, 7.8, 4.6, "pred", fs=15, col=ORANGE, ha="center", bold=True)
    text(ax, 6.1, 4.6, "6", fs=20, col=INK, ha="center", bold=True)
    if state == "iou":
        text(ax, 10.4, 5.6, "IoU", fs=24, col=PRIMARY, bold=True)
        text(ax, 10.4, 4.6, "inter / union", fs=16, col=INK)
        text(ax, 10.4, 3.9, "6 / 8 = 0.750", fs=18, col=PRIMARY, bold=True)
    else:
        text(ax, 10.4, 5.6, "Dice", fs=24, col=ORANGE, bold=True)
        text(ax, 10.4, 4.6, "2*inter / (|A|+|B|)", fs=16, col=INK)
        text(ax, 10.4, 3.9, "12 / 14 = 0.857", fs=18, col=ORANGE, bold=True)
    text(ax, 8.0, 1.5, "Dice >= IoU for the same masks", fs=15, col=MUTED, ha="center")


for s in ["iou", "dice"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
