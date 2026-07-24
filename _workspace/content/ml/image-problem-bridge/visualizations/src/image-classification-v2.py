"""V2 · softmax와 multi-label 출력. 상태: single-label(합=1)·multi-label(독립).
데이터: 동일 이미지·class 목록 고정. 실행: python image-classification-v2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v2"
CLASSES = ["cat", "dog", "collar"]
SINGLE = [0.20, 0.75, 0.05]   # softmax, sum=1
MULTI = [0.10, 0.92, 0.68]    # independent sigmoids


def draw(ax, state):
    title(ax, "softmax vs multi-label", "same image, different task contract")
    if state == "single-label":
        vals, sub, act = SINGLE, "softmax: scores sum to 1", "pick one class"
        sel = [max(range(3), key=lambda i: SINGLE[i])]
    else:
        vals, sub, act = MULTI, "sigmoid: independent per class", "threshold 0.5 each"
        sel = [i for i, v in enumerate(MULTI) if v >= 0.5]
    text(ax, 0.4, 7.4, sub, fs=18, col=PRIMARY, bold=True)
    for i, (c, v) in enumerate(zip(CLASSES, vals)):
        y = 5.8 - i * 1.4
        chosen = i in sel
        text(ax, 3.4, y + 0.3, ("[x] " if chosen else "[ ] ") + c, fs=18,
             col=(PRIMARY if chosen else INK), ha="right", bold=chosen)
        bar(ax, 3.7, y, v * 7.0, 0.6, face=(PRIMARY if chosen else FAINT), edge=INK)
        text(ax, 3.7 + v * 7.0 + 0.15, y + 0.3, f"{v:.2f}", fs=16, col=INK)
    text(ax, 0.4, 1.5, "action: " + act, fs=17, col=ORANGE, bold=True)
    text(ax, 12.0, 6.0, state, fs=20, col=PRIMARY, ha="center", bold=True)


for s in ["single-label", "multi-label"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
