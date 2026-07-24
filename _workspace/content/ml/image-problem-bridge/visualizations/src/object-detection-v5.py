"""V5 · NMS 전후 overlay. 상태: t03·t05·t08 (NMS threshold).
데이터: 네 box·score 고정(실습 ml-16-03-nms 좌표와 정합). 실행: python object-detection-v5.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v5"
BOXES = [[10, 10, 70, 70], [12, 12, 68, 68], [80, 10, 130, 60], [82, 12, 128, 58]]
SCORES = [0.95, 0.80, 0.90, 0.70]
# keep sets per NMS threshold (precomputed for the two overlapping pairs)
KEEP = {"t03": [0, 2], "t05": [0, 2], "t08": [0, 1, 2, 3]}
THVAL = {"t03": 0.3, "t05": 0.5, "t08": 0.8}
def mx(px): return 1.8 + px / 140 * 7.6
def my(py): return 7.0 - py / 90 * 5.2


def rect(ax, b, **kw):
    box(ax, mx(b[0]), my(b[3]), mx(b[2]) - mx(b[0]), my(b[1]) - my(b[3]), **kw)


def draw(ax, state):
    keep = KEEP[state]
    title(ax, "NMS before / after", "too low threshold can merge two real objects")
    box(ax, 1.4, 1.5, 8.2, 5.8, edge=FAINT, face="#fbfcfe", lw=1.6)
    for i, b in enumerate(BOXES):
        if i in keep:
            rect(ax, b, edge=PRIMARY, face="none", lw=3.4)
            text(ax, mx(b[0]) + 0.1, my(b[3]) + 0.25, f"keep {i}", fs=13, col=PRIMARY, bold=True)
        else:
            rect(ax, b, edge=MUTED, face="none", lw=1.8, ls=(0, (2, 2)))
            cx, cy = mx((b[0] + b[2]) / 2), my((b[1] + b[3]) / 2)
            text(ax, cx, cy, "x", fs=22, col=ORANGE, ha="center", va="center", bold=True)
    text(ax, 10.8, 6.2, f"NMS thr = {THVAL[state]}", fs=20, col=ORANGE, bold=True)
    text(ax, 10.8, 5.2, "keep ids:", fs=15, col=MUTED)
    text(ax, 10.8, 4.6, str(keep), fs=18, col=PRIMARY, bold=True)
    text(ax, 10.8, 3.4, "x = suppressed", fs=14, col=MUTED)


for s in ["t03", "t05", "t08"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
