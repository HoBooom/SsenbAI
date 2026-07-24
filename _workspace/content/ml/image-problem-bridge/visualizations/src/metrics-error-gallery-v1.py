"""V1 · score 순위와 PR 계단. 상태: rank1..rank4.
데이터: TP=[1,0,1,1], truth=3 (실습 ml-16-05-average-precision와 정합).
precision [1.0,0.5,0.667,0.75], recall [0.333,0.333,0.667,1.0]. 실행: python metrics-error-gallery-v1.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "metrics-error-gallery-v1"
TP = [1, 0, 1, 1]
PREC = [1.0, 0.5, 0.667, 0.75]
REC = [0.333, 0.333, 0.667, 1.0]
STATES = {"rank1": 1, "rank2": 2, "rank3": 3, "rank4": 4}


def px(r): return 8.2 + r * 5.6
def py(p): return 2.2 + p * 4.4


def draw(ax, state):
    n = STATES[state]
    title(ax, "score rank -> PR staircase", "middle FP lowers precision, later TP raises recall")
    # axes
    ax.plot([8.2, 14.2], [2.2, 2.2], color=INK, lw=2.0)
    ax.plot([8.2, 8.2], [2.2, 6.8], color=INK, lw=2.0)
    text(ax, 11.2, 1.5, "recall ->", fs=14, col=MUTED, ha="center")
    text(ax, 7.3, 4.5, "precision", fs=14, col=MUTED, ha="center", va="center")
    # staircase points up to n
    pts = [(px(REC[i]), py(PREC[i])) for i in range(n)]
    prev = (px(0), py(1.0))
    for i in range(n):
        x, y = px(REC[i]), py(PREC[i])
        ax.plot([prev[0], x], [prev[1], prev[1]], color=PRIMARY, lw=2.4, zorder=2)
        ax.plot([x, x], [prev[1], y], color=PRIMARY, lw=2.4, zorder=2)
        ax.add_patch(Circle((x, y), 0.14, facecolor=PRIMARY, edgecolor=INK, lw=1.4, zorder=4))
        prev = (x, y)
    # rank rows on left
    text(ax, 0.6, 6.9, "rank  TP/FP  P     R", fs=14, col=MUTED, bold=True, mono=True)
    for i in range(4):
        y = 6.2 - i * 0.85
        on = i < n
        lab = f"#{i+1}    {'TP' if TP[i] else 'FP'}    {PREC[i]:.3f} {REC[i]:.3f}"
        text(ax, 0.6, y, lab, fs=14, col=(INK if on else FAINT),
             bold=on, mono=True)
    if n == 4:
        text(ax, 0.6, 1.6, "interpolated AP = 0.833", fs=16, col=ORANGE, bold=True)


for s in ["rank1", "rank2", "rank3", "rank4"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
