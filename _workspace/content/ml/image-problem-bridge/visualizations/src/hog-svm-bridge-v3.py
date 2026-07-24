"""V3 · block normalization. 상태: raw·normalized.
데이터: cell histogram 고정, block-normalized 값 비교. 실행: python hog-svm-bridge-v3.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v3"
RAW_HI = [0.2, 0.9, 1.6, 1.1, 0.4, 0.3, 0.2, 0.15, 0.25]   # high-contrast cell
RAW_LO = [0.05, 0.22, 0.40, 0.28, 0.10, 0.08, 0.05, 0.04, 0.06]  # low-contrast, same shape


def norm(v):
    import math
    n = math.sqrt(sum(x * x for x in v)) + 1e-6
    return [x / n for x in v]


def hist(ax, vals, ox, oy, col, scale):
    for k, h in enumerate(vals):
        bar(ax, ox + k * 0.6, oy, 0.48, h * scale, face=(col if h == max(vals) else FAINT), edge=INK)


def draw(ax, state):
    title(ax, "block normalization", "reduces contrast/brightness effect, not full invariance")
    if state == "raw":
        text(ax, 1.4, 6.9, "raw histogram — high contrast", fs=15, col=INK, bold=True)
        hist(ax, RAW_HI, 1.4, 4.0, PRIMARY, 1.8)
        text(ax, 8.4, 6.9, "raw histogram — low contrast", fs=15, col=INK, bold=True)
        hist(ax, RAW_LO, 8.4, 4.0, ORANGE, 1.8)
        text(ax, 8.0, 2.4, "same shape, very different magnitude", fs=16, col=MUTED, ha="center")
    else:
        text(ax, 1.4, 6.9, "normalized — high contrast", fs=15, col=INK, bold=True)
        hist(ax, norm(RAW_HI), 1.4, 4.0, PRIMARY, 4.6)
        text(ax, 8.4, 6.9, "normalized — low contrast", fs=15, col=INK, bold=True)
        hist(ax, norm(RAW_LO), 8.4, 4.0, ORANGE, 4.6)
        text(ax, 8.0, 2.4, "after L2 norm the two shapes align", fs=16, col=PRIMARY, ha="center", bold=True)


for s in ["raw", "normalized"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
