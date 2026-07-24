"""V3 · intersection·union 면적. 상태: iou-0532·iou-0059·iou-0.
데이터: truth A=[10,10,70,70], prediction B 세 위치(실습 ml-16-03-iou와 정합).
실행: python object-detection-v3.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "object-detection-v3"
TRUTH = [10, 10, 70, 70]
PREDS = {"iou-0532": [20, 20, 80, 80], "iou-0059": [50, 50, 110, 110], "iou-0": [100, 100, 140, 140]}
IOU = {"iou-0532": 0.532, "iou-0059": 0.059, "iou-0": 0.000}
# map pixel (0..150) -> panel x in [2.0..9.5], y flipped in [1.6..7.1]
def mx(px): return 2.0 + px / 150 * 7.5
def my(py): return 7.1 - py / 150 * 5.5


def rect(ax, b, **kw):
    x, y = mx(b[0]), my(b[3]); w = mx(b[2]) - mx(b[0]); h = my(b[1]) - my(b[3])
    box(ax, x, y, w, h, **kw)


def draw(ax, state):
    b = PREDS[state]; iou = IOU[state]
    title(ax, "IoU = intersection / union", "same pixel error hurts small boxes more")
    rect(ax, TRUTH, edge=INK, face="none", lw=3.0)
    rect(ax, b, edge=PRIMARY, face="none", lw=3.0, ls=(0, (4, 2)))
    text(ax, mx(TRUTH[0]) + 0.1, my(TRUTH[1]) - 0.25, "truth", fs=13, col=INK, bold=True)
    text(ax, mx(b[0]) + 0.1, my(b[3]) + 0.25, "pred", fs=13, col=PRIMARY, bold=True)
    # intersection hatch
    ix1, iy1 = max(TRUTH[0], b[0]), max(TRUTH[1], b[1])
    ix2, iy2 = min(TRUTH[2], b[2]), min(TRUTH[3], b[3])
    if ix2 > ix1 and iy2 > iy1:
        x, y = mx(ix1), my(iy2); w = mx(ix2) - mx(ix1); h = my(iy1) - my(iy2)
        ax.add_patch(Rectangle((x, y), w, h, facecolor=ORANGE_FILL, edgecolor=ORANGE,
                     hatch="///", lw=1.5, zorder=1))
    text(ax, 11.4, 5.6, f"pred xyxy {b}", fs=15, col=MUTED, bold=True)
    text(ax, 11.4, 4.7, f"IoU = {iou:.3f}", fs=24, col=ORANGE, bold=True)
    text(ax, 11.4, 3.6, "0 = no overlap", fs=14, col=MUTED)
    text(ax, 11.4, 3.1, "1 = identical", fs=14, col=MUTED)


for s in ["iou-0532", "iou-0059", "iou-0"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
