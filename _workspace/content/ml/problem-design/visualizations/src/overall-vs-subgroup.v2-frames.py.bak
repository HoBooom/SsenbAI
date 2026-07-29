#!/usr/bin/env python3
"""overall-vs-subgroup — 전체 평균과 하위 집단의 다른 결론 2상태.

난점: 하나의 전체 재현율(recall) 막대는 좋아 보여도, 하위 집단으로 쪼개면 어떤 집단은
      성능이 낮고, 어떤 집단은 표본이 너무 작아 결론을 내릴 수 없다. 두 문제 모두
      조치가 필요하다. 전체 평균 한 숫자는 이를 숨긴다.

합성 confusion 카운트(고정, positives 기준 recall = TP/(TP+FN)):
  overall  : n=200 TP=164 -> recall 0.820
  New      : n=40  TP=24  -> 0.600   (low, wide CI)
  Existing : n=160 TP=140 -> 0.875
  Region A : n=120 TP=104 -> 0.867
  Region B : n=72  TP=54  -> 0.750
  Region C : n=8   TP=6   -> 0.750   (tiny sample -> "insufficient sample")
partitions reconcile to overall: 24+140=164, 40+160=200; 104+54+6=164, 120+72+8=200.
Wilson 95% CI on recall computed in this .py. 프레임 안 한글 금지(ASCII only).
실행: tools/viz/.venv/bin/python overall-vs-subgroup.py
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

CANVAS = "#ffffff"; INK = "#1a1a1a"; PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"; MUTED = "#6b7280"; FAINT = "#d3d8e0"
GREEN = "#2e7d5b"; SANS = "DejaVu Sans"; MONO = "DejaVu Sans Mono"
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent.parent / "frames" / "overall-vs-subgroup"
Z = 1.96
MIN_N = 30  # sample-size floor to draw a conclusion


def wilson(x, n, z=Z):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = x / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


# (label, group, TP, n)
SUB = [
    ("New", "seg", 24, 40),
    ("Existing", "seg", 140, 160),
    ("Region A", "reg", 104, 120),
    ("Region B", "reg", 54, 72),
    ("Region C", "reg", 6, 8),
]
OVERALL = ("Overall", 164, 200)


def canvas():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


# vertical bar in a mini panel; y maps recall 0..1 to [y0, y0+H]
def yof(v, y0, H):
    return y0 + v * H


def draw_overall():
    fig, ax = canvas()
    ax.text(50, 95.5, "Overall recall looks good", ha="center", va="center",
            fontsize=21, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(50, 90.0, "one aggregate number, one confident-looking bar",
            ha="center", va="center", fontsize=14, color=MUTED, fontfamily=SANS)

    p, lo, hi = wilson(OVERALL[1], OVERALL[2])
    y0, H = 18.0, 58.0
    bx, bw = 40.0, 20.0
    # gridlines
    for g in (0.0, 0.25, 0.5, 0.75, 1.0):
        ax.plot([bx - 4, 78], [yof(g, y0, H)] * 2, color=FAINT, linewidth=1.0, zorder=1)
        ax.text(bx - 5.5, yof(g, y0, H), "%.2f" % g, ha="right", va="center",
                fontsize=11, color=MUTED, fontfamily=MONO)
    # bar
    ax.add_patch(Rectangle((bx, y0), bw, p * H, facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                           linewidth=2.6, joinstyle="miter", zorder=3))
    # wilson CI whisker
    cx = bx + bw / 2
    ax.plot([cx, cx], [yof(lo, y0, H), yof(hi, y0, H)], color=INK, linewidth=2.6, zorder=5)
    for yy in (lo, hi):
        ax.plot([cx - 2.2, cx + 2.2], [yof(yy, y0, H)] * 2, color=INK, linewidth=2.6,
                zorder=5)
    ax.text(cx, yof(p, y0, H) + 3.0, "recall %.3f" % p, ha="center", va="bottom",
            fontsize=17, color=PRIMARY, fontfamily=MONO, fontweight="bold")
    ax.text(cx, y0 - 3.4, "n = %d" % OVERALL[2], ha="center", va="center", fontsize=13,
            color=INK, fontfamily=MONO, fontweight="bold")
    ax.text(cx, y0 - 7.6, "95%% CI [%.3f, %.3f]" % (lo, hi), ha="center", va="center",
            fontsize=12, color=MUTED, fontfamily=MONO)
    ax.text(50, 8.0, "Shipping on this alone hides who it fails ->", ha="center",
            va="center", fontsize=13.5, color=ORANGE, fontfamily=SANS, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    p_ = OUT / "overall.webp"
    fig.savefig(p_, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    print("saved overall.webp", "recall %.3f CI[%.3f,%.3f]" % (p, lo, hi))


def draw_subgroups():
    fig, ax = canvas()
    ax.text(50, 95.5, "Same result, split by subgroup", ha="center", va="center",
            fontsize=21, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(50, 90.0, "low recall AND too-small-to-conclude both need action",
            ha="center", va="center", fontsize=14, color=MUTED, fontfamily=SANS)

    # overall reference line
    p_all, _, _ = wilson(OVERALL[1], OVERALL[2])
    y0, H = 22.0, 50.0
    n_panels = len(SUB)
    x_left, x_right = 8.0, 92.0
    slot = (x_right - x_left) / n_panels
    bw = slot * 0.34

    # overall dashed reference across panels
    ax.plot([x_left, x_right], [yof(p_all, y0, H)] * 2, color=PRIMARY, linewidth=1.6,
            linestyle=(0, (5, 3)), zorder=2)
    ax.text(x_right, yof(p_all, y0, H) + 1.6, "overall %.2f" % p_all, ha="right",
            va="bottom", fontsize=11, color=PRIMARY, fontfamily=MONO, fontweight="bold")
    # y grid ticks on far left
    for g in (0.0, 0.5, 1.0):
        ax.plot([x_left - 1, x_right], [yof(g, y0, H)] * 2, color=FAINT, linewidth=0.9,
                zorder=1)
        ax.text(x_left - 1.6, yof(g, y0, H), "%.1f" % g, ha="right", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO)

    for i, (lab, grp, tp, n) in enumerate(SUB):
        p, lo, hi = wilson(tp, n)
        cx = x_left + slot * (i + 0.5)
        small = n < MIN_N
        col = ORANGE if small else PRIMARY
        fill = ORANGE_FILL if small else PRIMARY_FILL
        # panel divider tint for group
        # bar
        ax.add_patch(Rectangle((cx - bw / 2, y0), bw, p * H, facecolor=fill,
                               edgecolor=col, linewidth=2.4, joinstyle="miter", zorder=3))
        # wilson whisker
        ax.plot([cx, cx], [yof(lo, y0, H), yof(hi, y0, H)], color=INK, linewidth=2.4,
                zorder=5)
        for yy in (lo, hi):
            ax.plot([cx - 1.8, cx + 1.8], [yof(yy, y0, H)] * 2, color=INK, linewidth=2.4,
                    zorder=5)
        # labels
        ax.text(cx, yof(hi, y0, H) + 2.6, "%.2f" % p, ha="center", va="bottom",
                fontsize=14, color=col, fontfamily=MONO, fontweight="bold")
        ax.text(cx, y0 - 3.2, lab, ha="center", va="center", fontsize=12.5, color=INK,
                fontfamily=SANS, fontweight="bold")
        ax.text(cx, y0 - 7.0, "n=%d" % n, ha="center", va="center", fontsize=11.5,
                color=INK, fontfamily=MONO)
        ax.text(cx, y0 - 10.6, "[%.2f, %.2f]" % (lo, hi), ha="center", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO)
        if small:
            ax.text(cx, y0 - 14.6, "insufficient\nsample", ha="center", va="center",
                    fontsize=10.5, color=ORANGE, fontfamily=SANS, fontweight="bold",
                    bbox=dict(boxstyle="square,pad=0.25", fc="white", ec=ORANGE, lw=1.6))

    # segment vs region grouping label
    ax.text(x_left + slot, 80.5, "customer segment", ha="center", va="center",
            fontsize=11.5, color=MUTED, fontfamily=SANS, fontweight="bold")
    ax.text(x_left + slot * 3.5, 80.5, "region", ha="center", va="center",
            fontsize=11.5, color=MUTED, fontfamily=SANS, fontweight="bold")
    ax.plot([x_left + slot * 2, x_left + slot * 2], [y0 - 12, 78], color=FAINT,
            linewidth=1.4, linestyle=(0, (3, 3)), zorder=1)

    OUT.mkdir(parents=True, exist_ok=True)
    p_ = OUT / "subgroups.webp"
    fig.savefig(p_, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    print("saved subgroups.webp")


# reconciliation asserts
assert SUB[0][2] + SUB[1][2] == OVERALL[1] and SUB[0][3] + SUB[1][3] == OVERALL[2]
assert SUB[2][2] + SUB[3][2] + SUB[4][2] == OVERALL[1]
assert SUB[2][3] + SUB[3][3] + SUB[4][3] == OVERALL[2]
draw_overall()
draw_subgroups()
