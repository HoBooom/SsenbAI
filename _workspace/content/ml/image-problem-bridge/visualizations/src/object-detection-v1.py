"""V1 · detection 출력 표. 상태: all(전체 행)·select(한 행 강조).
데이터: 한 ImageID의 네 prediction row 고정. 실행: python object-detection-v1.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v1"
ROWS = [("d1", "dog", 0.95), ("d2", "dog", 0.80), ("d3", "cat", 0.90), ("d4", "cat", 0.70)]
# box positions in the left image panel
BOXES = [(3.0, 4.4, 1.8, 1.6), (3.2, 4.6, 1.6, 1.4), (5.2, 3.0, 1.8, 1.6), (5.4, 3.2, 1.6, 1.4)]


def draw(ax, state):
    sel = 1 if state == "select" else None
    title(ax, "detection output = variable-length table", "each row is one candidate box")
    box(ax, 1.8, 2.2, 6.4, 4.6, edge=INK, face="#eef1f5", lw=2.4)
    for i, ((rid, cls, sc), b) in enumerate(zip(ROWS, BOXES)):
        on = (sel is None or i == sel)
        col = PRIMARY if on else FAINT
        box(ax, *b, edge=col, face="none", lw=(3.2 if i == sel else 2.4))
        text(ax, b[0] + 0.1, b[1] + b[3] + 0.15, rid, fs=13, col=col, bold=True)
    # table
    tx = 9.2
    text(ax, tx, 6.9, "id", fs=15, col=MUTED, bold=True)
    text(ax, tx + 1.2, 6.9, "class", fs=15, col=MUTED, bold=True)
    text(ax, tx + 3.6, 6.9, "conf", fs=15, col=MUTED, bold=True)
    for i, (rid, cls, sc) in enumerate(ROWS):
        y = 6.1 - i * 0.95
        on = (sel == i)
        box(ax, tx - 0.25, y - 0.1, 5.6, 0.8, edge=(PRIMARY if on else FAINT),
            face=(PRIMARY_FILL if on else "#ffffff"), lw=2.0)
        text(ax, tx, y + 0.3, rid, fs=15, col=INK, bold=on)
        text(ax, tx + 1.2, y + 0.3, cls, fs=15, col=INK)
        text(ax, tx + 3.6, y + 0.3, f"{sc:.2f}", fs=15, col=INK)
    text(ax, 8.0, 1.4, "empty list is valid; no fixed length", fs=15, col=MUTED, ha="center")


for s in ["all", "select"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
