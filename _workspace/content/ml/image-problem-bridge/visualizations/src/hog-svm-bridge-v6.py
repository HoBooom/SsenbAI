"""V6 · 변형 실패 gallery. 상태: original·rotate·scale·occlusion (HOG distance).
데이터: 같은 대상 placeholder·변형별 HOG distance 고정. 실행: python hog-svm-bridge-v6.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v6"
CFG = {
    "original":  (0.0, "reference", 0.0),
    "rotate":    (30.0, "rotated 30 deg", 0.62),
    "scale":     (0.0, "scaled 1.6x", 0.48),
    "occlusion": (0.0, "corner occluded", 0.71),
}
ORDER = ["original", "rotate", "scale", "occlusion"]


def draw(ax, state):
    angle, cap, dist = CFG[state]
    title(ax, "deformation failure gallery", "same object to a human, very different HOG")
    import math
    cx, cy = 4.6, 4.2
    # draw a rotated/scaled square with a cell grid to suggest HOG structure
    sc = 1.6 if state == "scale" else 1.0
    half = 1.6 * sc
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    th = math.radians(angle)
    pts = [(cx + x * math.cos(th) - y * math.sin(th), cy + x * math.sin(th) + y * math.cos(th))
           for x, y in corners]
    ax.add_patch(Polygon(pts, closed=True, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.8, zorder=3))
    if state == "occlusion":
        box(ax, cx + 0.2, cy + 0.2, 1.4, 1.4, edge=ORANGE, face="#ffffff", lw=2.4, z=5)
        text(ax, cx + 0.9, cy + 0.9, "occl", fs=12, col=ORANGE, ha="center", bold=True)
    text(ax, cx, cy - 2.7, cap, fs=16, col=INK, ha="center", bold=True)
    # distance ribbon
    for k, s in enumerate(ORDER):
        y = 6.2 - k * 0.85
        on = (s == state)
        d = CFG[s][2]
        col = ORANGE if d > 0.5 else (PRIMARY if d > 0 else MUTED)
        box(ax, 9.4, y, 5.4, 0.72, edge=(col if on else FAINT),
            face=(ORANGE_FILL if on and d > 0.5 else ("#ffffff")), lw=(2.6 if on else 1.4))
        text(ax, 9.6, y + 0.36, s, fs=14, col=INK, bold=on)
        text(ax, 13.2, y + 0.36, f"dist {d:.2f}", fs=14, col=col, bold=True)
    text(ax, 8.0, 1.4, "large HOG distance = fragile to viewpoint", fs=14, col=MUTED, ha="center")


for s in ORDER:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
