"""V5 · transform provenance. 상태: original·resize·crop·pad (box를 이미지와 함께 변환).
데이터: 원본 box 고정, 각 단계 shape/offset 하드코딩. 실행: python image-annotation-class-box-mask-v5.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v5"
# per state: (image rect x,y,w,h), (box rect x,y,w,h), caption
STAGES = {
    "original": ((3.0, 2.0, 5.0, 4.0), (4.2, 3.0, 2.2, 1.8), "shape 640x480  scale 1.0"),
    "resize":   ((3.0, 2.4, 6.4, 3.2), (4.5, 3.0, 2.8, 1.4), "resize -> 512x256  scale 0.8"),
    "crop":     ((3.4, 2.4, 5.2, 3.2), (4.5, 3.0, 2.8, 1.4), "crop offset (-64, 0)"),
    "pad":      ((3.0, 2.0, 6.4, 4.0), (4.9, 2.8, 2.8, 1.4), "pad offset (+16, +32)"),
}
ORDER = ["original", "resize", "crop", "pad"]


def draw(ax, state):
    title(ax, "transform provenance", "image and box move together")
    img, bx, cap = STAGES[state]
    box(ax, *img, edge=INK, face="#eef1f5", lw=2.4)
    box(ax, *bx, edge=PRIMARY, face=PRIMARY_FILL, lw=3.0, alpha=0.85)
    text(ax, img[0] + 0.15, img[1] + img[3] - 0.3, "IMAGE", fs=15, col=MUTED, bold=True)
    text(ax, bx[0] + 0.1, bx[1] + 0.25, "box", fs=13, col=PRIMARY, bold=True)
    # step ribbon
    for i, s in enumerate(ORDER):
        on = (s == state)
        chip(ax, 10.2, 6.3 - i * 1.0, f"{i+1}. {s}", w=3.6, h=0.8,
             face=(PRIMARY_FILL if on else "#ffffff"),
             edge=(PRIMARY if on else FAINT), fs=15)
    text(ax, 3.0, 1.3, cap, fs=16, col=ORANGE, bold=True)


for s in ORDER:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
