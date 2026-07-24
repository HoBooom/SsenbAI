"""V3 · logit -> probability 변환. 상태: raw·shift·exp·normalize.
데이터: logits [1.2,2.5,-0.4] 고정 -> prob [0.205,0.753,0.041]. 실행: python image-classification-v3.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v3"
CLASSES = ["cat", "dog", "vehicle"]
STAGES = {
    "raw":       ([1.2, 2.5, -0.4], "logits (raw scores)", "not probabilities"),
    "shift":     ([-1.3, 0.0, -2.9], "subtract max (2.5)", "overflow-safe"),
    "exp":       ([0.272, 1.0, 0.055], "exp( shifted )", "sum = 1.327"),
    "normalize": ([0.205, 0.753, 0.041], "divide by sum", "sum = 1.000"),
}
ORDER = ["raw", "shift", "exp", "normalize"]


def draw(ax, state):
    title(ax, "logit -> probability", "softmax is shift-invariant")
    vals, cap, note = STAGES[state]
    lo = min(vals + [0]); hi = max(vals + [1e-6]); span = (hi - lo) or 1.0
    base = 2.4
    for i, (c, v) in enumerate(zip(CLASSES, vals)):
        x = 3.2 + i * 3.4
        h = (v - lo) / span * 3.6
        top = max(range(3), key=lambda k: vals[k])
        bar(ax, x, base, 1.8, max(h, 0.02), face=(PRIMARY if i == top else FAINT), edge=INK)
        text(ax, x + 0.9, base + max(h, 0.02) + 0.3, f"{v:.3f}", fs=17, col=INK, ha="center", bold=True)
        text(ax, x + 0.9, base - 0.4, c, fs=16, col=INK, ha="center")
    text(ax, 0.4, 7.3, cap, fs=20, col=PRIMARY, bold=True)
    text(ax, 0.4, 6.7, note, fs=15, col=MUTED)
    # step ribbon
    for i, s in enumerate(ORDER):
        chip(ax, 11.6, 6.6 - i * 0.95, f"{i+1}. {s}", w=3.4, h=0.75,
             face=(PRIMARY_FILL if s == state else "#ffffff"),
             edge=(PRIMARY if s == state else FAINT), fs=15)


for s in ORDER:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
