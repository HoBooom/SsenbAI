"""V6 · confusion에서 오류 gallery로. 상태: cell-1to2·cell-2to1 (방향이 다름).
데이터: 3x3 confusion matrix 고정(실습 결과와 정합). 실행: python image-classification-v6.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v6"
# rows=truth, cols=prediction (from ml-16-02-confusion)
M = [[2, 0, 0], [0, 2, 1], [1, 1, 1]]
LAB = ["0", "1", "2"]
SEL = {"cell-1to2": (1, 2, "truth 1 -> pred 2"), "cell-2to1": (2, 0, "truth 2 -> pred 0")}


def draw(ax, state):
    tr, pr, cap = SEL[state]
    title(ax, "confusion matrix -> error gallery", "row = truth, col = prediction")
    ox, oy, s = 2.2, 2.2, 1.3
    text(ax, ox + 1.5 * s, oy + 3 * s + 0.5, "prediction ->", fs=15, col=MUTED, ha="center")
    text(ax, ox - 0.9, oy + 1.5 * s, "truth", fs=15, col=MUTED, ha="center", va="center")
    for j in range(3):
        text(ax, ox + j * s + s / 2, oy + 3 * s + 0.15, LAB[j], fs=15, col=INK, ha="center", bold=True)
        text(ax, ox - 0.3, oy + (2 - j) * s + s / 2, LAB[j], fs=15, col=INK, ha="center", bold=True)
    for i in range(3):
        for j in range(3):
            hit = (i == tr and j == pr)
            face = ORANGE_FILL if hit else ("#eef1f5" if i == j else "#ffffff")
            edge = ORANGE if hit else INK
            cell(ax, ox + j * s, oy + (2 - i) * s, M[i][j], s=s,
                 face=face, edge=edge, lw=(3.2 if hit else 1.8), fs=22)
    # gallery link
    box(ax, 9.6, 3.0, 5.4, 2.8, edge=ORANGE, face=ORANGE_FILL, lw=2.6)
    text(ax, 12.3, 5.2, "error samples", fs=17, col=INK, ha="center", bold=True)
    text(ax, 12.3, 4.4, cap, fs=16, col=ORANGE, ha="center", bold=True)
    text(ax, 12.3, 3.6, f"count = {M[tr][pr]}", fs=15, col=INK, ha="center")
    ax.plot([ox + pr * s + s, 9.6], [oy + (2 - tr) * s + s / 2, 4.4], color=ORANGE, lw=2.2, ls=(0, (3, 2)))
    text(ax, 8.0, 1.2, "1->2 error differs from 2->1 error", fs=15, col=MUTED, ha="center")


for s in ["cell-1to2", "cell-2to1"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
