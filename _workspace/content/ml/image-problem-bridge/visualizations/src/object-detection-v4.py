"""V4 · greedy matching 순서. 상태: start·rank1·rank2·rank3.
데이터: truth 2개, score 순 prediction 3개 고정. 실행: python object-detection-v4.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v4"
# match table filled progressively: (rank, pred, score, result)
STEPS = {
    "start": [],
    "rank1": [("#1", "0.95", "T1", "TP")],
    "rank2": [("#1", "0.95", "T1", "TP"), ("#2", "0.88", "T1", "dup FP")],
    "rank3": [("#1", "0.95", "T1", "TP"), ("#2", "0.88", "T1", "dup FP"), ("#3", "0.80", "T2", "TP")],
}
ORDER = ["start", "rank1", "rank2", "rank3"]
TRUTH = [(2.6, 4.2, "T1"), (5.6, 3.4, "T2")]
PREDS = [(2.8, 4.4, "#1"), (3.0, 4.0, "#2"), (5.8, 3.6, "#3")]


def draw(ax, state):
    rows = STEPS[state]
    title(ax, "greedy matching by score order", "second box on same truth -> duplicate FP")
    box(ax, 1.6, 2.2, 6.6, 4.4, edge=INK, face="#eef1f5", lw=2.4)
    for x, y, lab in TRUTH:
        box(ax, x, y, 1.8, 1.6, edge=INK, face="none", lw=2.8)
        text(ax, x + 0.9, y + 1.85, lab, fs=13, col=INK, ha="center", bold=True)
    for x, y, lab in PREDS:
        box(ax, x, y, 1.6, 1.4, edge=PRIMARY, face="none", lw=2.4, ls=(0, (3, 2)))
        text(ax, x + 0.1, y - 0.3, lab, fs=12, col=PRIMARY, bold=True)
    # match table
    tx = 9.4
    text(ax, tx, 6.7, "rank", fs=14, col=MUTED, bold=True)
    text(ax, tx + 1.3, 6.7, "score", fs=14, col=MUTED, bold=True)
    text(ax, tx + 2.9, 6.7, "truth", fs=14, col=MUTED, bold=True)
    text(ax, tx + 4.2, 6.7, "result", fs=14, col=MUTED, bold=True)
    for i, (rk, sc, tr, res) in enumerate(rows):
        y = 5.9 - i * 0.9
        dup = "FP" in res
        col = ORANGE if dup else PRIMARY
        box(ax, tx - 0.25, y - 0.1, 5.7, 0.75, edge=col, face=(ORANGE_FILL if dup else PRIMARY_FILL), lw=2.0)
        text(ax, tx, y + 0.28, rk, fs=14, col=INK, bold=True)
        text(ax, tx + 1.3, y + 0.28, sc, fs=14, col=INK)
        text(ax, tx + 2.9, y + 0.28, tr, fs=14, col=INK)
        text(ax, tx + 4.2, y + 0.28, res, fs=14, col=col, bold=True)
    text(ax, 8.0, 1.3, f"step: {state}", fs=15, col=MUTED, ha="center")


for s in ORDER:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
