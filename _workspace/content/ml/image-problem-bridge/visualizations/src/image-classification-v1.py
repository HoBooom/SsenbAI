"""V1 · 한 이미지·한 score vector. 상태: model-a·model-b (전체 label만, 위치 없음).
데이터: 세 class 고정 score. 실행: python image-classification-v1.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v1"
CLASSES = ["cat", "dog", "vehicle"]
SCORES = {"model-a": [0.20, 0.75, 0.05], "model-b": [0.34, 0.55, 0.11]}


def draw(ax, state):
    title(ax, "one image -> one score vector", "no location, no object count")
    box(ax, 1.6, 2.4, 4.4, 4.2, edge=INK, face="#eef1f5", lw=2.6)
    text(ax, 3.8, 5.6, "IMAGE", fs=22, col=MUTED, ha="center", bold=True)
    sc = SCORES[state]
    top = max(range(3), key=lambda i: sc[i])
    chip(ax, 2.2, 6.7, "top-1: " + CLASSES[top], face=PRIMARY_FILL, edge=PRIMARY, w=3.2, h=0.7, fs=15)
    # score bars
    for i, (c, v) in enumerate(zip(CLASSES, sc)):
        y = 5.6 - i * 1.1
        text(ax, 7.6, y + 0.25, c, fs=17, col=INK, ha="right", bold=True)
        bar(ax, 7.9, y, v * 6.0, 0.55, face=(PRIMARY if i == top else FAINT), edge=INK)
        text(ax, 7.9 + v * 6.0 + 0.15, y + 0.28, f"{v:.2f}", fs=15, col=INK)
    text(ax, 3.8, 2.0, "location: EMPTY", fs=15, col=ORANGE, ha="center", bold=True)
    text(ax, 8.0, 1.3, "(" + state + ")", fs=14, col=MUTED, ha="center")


for s in ["model-a", "model-b"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
