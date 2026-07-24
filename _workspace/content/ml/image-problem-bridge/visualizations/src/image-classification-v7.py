"""V7 · confidence 운영 곡선. 상태: t03·t05·t07 (threshold별 coverage/accuracy/queue).
데이터: 고정 validation 곡선. 실행: python image-classification-v7.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "image-classification-v7"
TH = [0.3, 0.5, 0.7]
COVERAGE = [0.95, 0.78, 0.55]
ACCURACY = [0.86, 0.92, 0.97]
QUEUE = [0.05, 0.22, 0.45]
SEL = {"t03": 0, "t05": 1, "t07": 2}


def plot_line(ax, ys, col, name, marker_i):
    xs = [3.5, 8.0, 12.5]
    for k in range(2):
        ax.plot([xs[k], xs[k + 1]], [1.8 + ys[k] * 4.6, 1.8 + ys[k + 1] * 4.6],
                color=col, lw=2.6, zorder=2)
    for k in range(3):
        yv = 1.8 + ys[k] * 4.6
        big = (k == marker_i)
        ax.add_patch(Circle((xs[k], yv), 0.18 if big else 0.11, facecolor=col,
                     edgecolor=INK, lw=1.6, zorder=4))
    text(ax, 13.0, 1.8 + ys[2] * 4.6, name, fs=14, col=col, va="center", bold=True)


def draw(ax, state):
    i = SEL[state]
    title(ax, "confidence operating curve", "higher threshold: less coverage, more queue")
    for k, t in enumerate(TH):
        x = [3.5, 8.0, 12.5][k]
        text(ax, x, 1.2, f"thr {t}", fs=15, col=(ORANGE if k == i else MUTED),
             ha="center", bold=(k == i))
        if k == i:
            ax.plot([x, x], [1.5, 6.6], color=ORANGE, lw=1.6, ls=(0, (3, 3)), zorder=1)
    plot_line(ax, COVERAGE, PRIMARY, "coverage", i)
    plot_line(ax, ACCURACY, MUTED, "sel-acc", i)
    plot_line(ax, QUEUE, ORANGE, "queue", i)
    # numbers at selected threshold
    text(ax, 0.4, 7.0, f"threshold {TH[i]}", fs=18, col=ORANGE, bold=True)
    text(ax, 0.4, 6.45, f"coverage {COVERAGE[i]:.2f}", fs=14, col=PRIMARY, bold=True)


for s in ["t03", "t05", "t07"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
