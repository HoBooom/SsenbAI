"""V6 · 두 threshold 제어판. 상태: cellA·cellB (같은 keep 수, 다른 탈락 이유).
데이터: confidence x NMS 2D grid 고정. 실행: python object-detection-v6.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v6"
CONF = [0.3, 0.5, 0.7]
NMS = [0.3, 0.5, 0.7]
# each cell: (keep, FP, FN)
GRID = [
    [(4, 2, 0), (4, 1, 0), (3, 0, 1)],
    [(3, 1, 0), (3, 0, 0), (2, 0, 1)],
    [(2, 0, 1), (2, 0, 1), (2, 0, 2)],
]
SEL = {"cellA": (1, 1), "cellB": (2, 0)}


def draw(ax, state):
    si, sj = SEL[state]
    title(ax, "two thresholds, two roles", "confidence gate vs overlap gate")
    ox, oy, s = 3.2, 2.0, 1.7
    text(ax, ox + 1.5 * s, oy + 3 * s + 0.45, "NMS threshold ->", fs=15, col=MUTED, ha="center")
    text(ax, ox - 1.0, oy + 1.5 * s, "conf ->", fs=15, col=MUTED, ha="center", va="center", )
    for j, nv in enumerate(NMS):
        text(ax, ox + j * s + s / 2, oy + 3 * s + 0.15, f"{nv}", fs=14, col=INK, ha="center", bold=True)
    for i, cv in enumerate(CONF):
        text(ax, ox - 0.35, oy + (2 - i) * s + s / 2, f"{cv}", fs=14, col=INK, ha="center", bold=True)
    for i in range(3):
        for j in range(3):
            k, fp, fn = GRID[i][j]
            hit = (i == si and j == sj)
            box(ax, ox + j * s, oy + (2 - i) * s, s, s, edge=(ORANGE if hit else FAINT),
                face=(ORANGE_FILL if hit else "#ffffff"), lw=(3.2 if hit else 1.6))
            text(ax, ox + j * s + s / 2, oy + (2 - i) * s + s / 2 + 0.28, f"keep {k}",
                 fs=13, col=INK, ha="center", bold=True)
            text(ax, ox + j * s + s / 2, oy + (2 - i) * s + s / 2 - 0.28,
                 f"FP{fp} FN{fn}", fs=12, col=MUTED, ha="center")
    k, fp, fn = GRID[si][sj]
    text(ax, 11.4, 5.6, state, fs=18, col=ORANGE, bold=True)
    text(ax, 11.4, 4.8, f"keep {k}, FP {fp}, FN {fn}", fs=15, col=INK)
    text(ax, 11.4, 4.0, "same keep count,", fs=14, col=MUTED)
    text(ax, 11.4, 3.5, "different reason", fs=14, col=MUTED)


for s in ["cellA", "cellB"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
