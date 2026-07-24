"""V7 · asset release gate. 상태: annotation-only(FAIL)·full-gate(PASS).
데이터: ImageID 후보 목록 + 4 gate(url/author/license/privacy). 실행: python image-annotation-class-box-mask-v7.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-annotation-class-box-mask-v7"
GATES = ["landing URL", "author", "image license", "privacy"]


def draw(ax, state):
    title(ax, "asset release gate", "annotation CC BY 4.0 alone is not enough")
    text(ax, 1.0, 7.2, "ImageID oi-7f3a", fs=17, col=INK, bold=True, mono=True)
    passed = (state == "full-gate")
    for i, g in enumerate(GATES):
        y = 6.0 - i * 1.1
        ok = passed
        col = PRIMARY if ok else ORANGE
        fill = PRIMARY_FILL if ok else ORANGE_FILL
        box(ax, 1.0, y, 6.0, 0.9, edge=col, face=fill, lw=2.2)
        text(ax, 1.25, y + 0.45, g, fs=16, col=INK, bold=True)
        text(ax, 6.7, y + 0.45, "PASS" if ok else "FAIL", fs=16, col=col, ha="right", bold=True)
    # image-bundle gate result
    bcol = PRIMARY if passed else ORANGE
    box(ax, 8.6, 3.2, 6.4, 2.6, edge=bcol, face=("#eaf5ea" if passed else ORANGE_FILL), lw=3.0)
    text(ax, 11.8, 5.2, "image bundle gate", fs=18, col=INK, ha="center", bold=True)
    text(ax, 11.8, 4.2, "ALLOW overlay" if passed else "REJECT — placeholder only",
         fs=18, col=bcol, ha="center", bold=True)
    lab = "all four gates PASS" if passed else "annotation license only -> bundle FAIL"
    text(ax, 8.0, 1.5, lab, fs=16, col=bcol, ha="center", bold=True)


for s in ["annotation-only", "full-gate"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
