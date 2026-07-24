"""V4 · HOG 공간 margin. 상태: margin·support (feature extractor vs classifier).
데이터: 2D 축소 HOG 공간 점·linear SVM 경계 고정. 실행: python hog-svm-bridge-v4.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v4"
CLASS_A = [(3.4, 3.0), (4.0, 3.8), (3.0, 4.4), (4.6, 4.6), (3.8, 5.2)]
CLASS_B = [(7.4, 4.0), (8.0, 5.0), (7.0, 5.6), (8.6, 4.6), (7.8, 6.2)]
# support vectors near margin
SV = [(4.6, 4.6), (7.0, 5.6)]


def draw(ax, state):
    title(ax, "HOG space margin", "HOG makes coordinates, SVM draws the boundary")
    # boundary line + margins (illustrative diagonal)
    ax.plot([5.4, 6.6], [2.4, 6.8], color=INK, lw=3.0, zorder=3)
    ax.plot([4.8, 6.0], [2.4, 6.8], color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
    ax.plot([6.0, 7.2], [2.4, 6.8], color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
    for (x, y) in CLASS_A:
        ax.add_patch(Circle((x, y), 0.18, facecolor=PRIMARY_FILL, edgecolor=PRIMARY, lw=2.0, zorder=4))
    for (x, y) in CLASS_B:
        ax.add_patch(Rectangle((x - 0.16, y - 0.16), 0.32, 0.32, facecolor=ORANGE_FILL,
                     edgecolor=ORANGE, lw=2.0, zorder=4))
    if state == "support":
        for k, (x, y) in enumerate(SV, 1):
            ax.add_patch(Circle((x, y), 0.34, facecolor="none", edgecolor=INK, lw=2.6, zorder=6))
            text(ax, x + 0.4, y, f"sv{k}", fs=14, col=INK, bold=True)
        text(ax, 10.6, 5.2, "support vectors", fs=17, col=INK, bold=True)
        text(ax, 10.6, 4.5, "define the margin", fs=14, col=MUTED)
    else:
        text(ax, 10.6, 5.2, "margin (dashed)", fs=17, col=MUTED, bold=True)
        text(ax, 10.6, 4.5, "C tunes violation cost", fs=14, col=INK)
    text(ax, 3.0, 6.6, "class A", fs=14, col=PRIMARY, bold=True)
    text(ax, 7.6, 6.8, "class B", fs=14, col=ORANGE, bold=True)
    text(ax, 8.0, 1.5, "pick C inside validation, not on test", fs=14, col=MUTED, ha="center")


for s in ["margin", "support"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
