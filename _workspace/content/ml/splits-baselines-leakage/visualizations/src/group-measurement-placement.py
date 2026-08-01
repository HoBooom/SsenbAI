#!/usr/bin/env python3
"""group-measurement-placement — row split vs group split target different generalization (2 states).

States: random / group.
Fixture: customers A,B,C,D, 3 measurements each = 12 rows, 4 groups. Each customer = one vertical
bracketed cluster of 3 squares (measurement rows). Square colored TRAIN (blue) or TEST (orange).
From lesson exercise (seed 7):
  random : measurements scattered per row -> A, C, D each appear on BOTH sides -> overlap = {A, C, D}
           (B happens to land entirely in TRAIN). Hardcoded per-square split below.
  group  : whole customer C -> TEST (all 3 orange); A, B, D -> TRAIN (all blue). overlap = { }.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 px.
Run: .venv/bin/python group-measurement-placement.py -> ../frames/group-measurement-placement/{state}.webp
"""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "group-measurement-placement"

# per-customer, per-measurement assignment: "TR" (train/blue) or "TE" (test/orange)
SPLIT = {
    "random": {"A": ["TR", "TE", "TR"], "B": ["TR", "TR", "TR"],
               "C": ["TE", "TR", "TE"], "D": ["TR", "TE", "TR"]},
    "group":  {"A": ["TR", "TR", "TR"], "B": ["TR", "TR", "TR"],
               "C": ["TE", "TE", "TE"], "D": ["TR", "TR", "TR"]},
}
OVERLAP = {"random": L("겹침 = {A, C, D}", "overlap = {A, C, D}"),
           "group": L("겹침 = { }", "overlap = { }")}
CUST = ["A", "B", "C", "D"]


def sq(ax, cx, cy, kind, s=0.9):
    if kind == "TE":
        face, edge, tcol = ORANGE_FILL, ORANGE, ORANGE
    else:
        face, edge, tcol = PRIMARY_FILL, PRIMARY, PRIMARY
    ax.add_patch(Rectangle((cx - s / 2, cy - s / 2), s, s, facecolor=face,
                           edgecolor=edge, linewidth=2.8, zorder=3, joinstyle="miter"))
    ax.text(cx, cy, kind, ha="center", va="center", fontsize=13.5,
            color=tcol, fontweight="bold", zorder=4)


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")

    title = (L("무작위 분할  (행 단위 분할)", "random split  (split by row)")
             if state == "random"
             else L("그룹 분할  (고객 단위 분할)", "group split  (split by customer)"))
    ax.text(8.0, 8.4, title, ha="center", va="center", fontsize=25,
            color=INK, fontweight="bold")

    xs = {"A": 3.1, "B": 6.4, "C": 9.7, "D": 13.0}
    ytop = 6.4; ystep = 1.35
    for name in CUST:
        cx = xs[name]
        kinds = SPLIT[state][name]
        # bracket
        by0 = ytop - 2 * ystep - 0.62; by1 = ytop + 0.62
        ax.add_line(Line2D([cx - 0.85, cx - 0.85], [by0, by1], color=INK, lw=2.4))
        ax.add_line(Line2D([cx - 0.85, cx - 0.65], [by1, by1], color=INK, lw=2.4))
        ax.add_line(Line2D([cx - 0.85, cx - 0.65], [by0, by0], color=INK, lw=2.4))
        ax.add_line(Line2D([cx + 0.85, cx + 0.85], [by0, by1], color=INK, lw=2.4))
        ax.add_line(Line2D([cx + 0.85, cx + 0.65], [by1, by1], color=INK, lw=2.4))
        ax.add_line(Line2D([cx + 0.85, cx + 0.65], [by0, by0], color=INK, lw=2.4))
        for k, kind in enumerate(kinds):
            sq(ax, cx, ytop - k * ystep, kind)
        ax.text(cx, by0 - 0.5, name, ha="center", va="top", fontsize=22,
                color=INK, fontweight="bold")

    # overlap readout
    ov_col = ORANGE if state == "random" else PRIMARY
    ax.text(8.0, 1.05, OVERLAP[state], ha="center", va="center", fontsize=23,
            color=ov_col, fontweight="bold")
    sub = (L("같은 고객이 양쪽에 모두 등장 -> 누수",
             "same customer on both sides -> leakage") if state == "random"
           else L("모든 고객이 한쪽에만 존재 -> 깨끗함",
                 "every customer fully on one side -> clean"))
    ax.text(8.0, 0.4, sub, ha="center", va="center", fontsize=14, color=MUTED)

    # legend
    ax.add_patch(Rectangle((0.7, 8.15), 0.42, 0.42, facecolor=PRIMARY_FILL,
                           edgecolor=PRIMARY, linewidth=2.4, joinstyle="miter"))
    ax.text(1.25, 8.36, L("TR = 학습(train)", "TR = TRAIN"), ha="left", va="center",
            fontsize=12, color=MUTED)
    ax.add_patch(Rectangle((0.7, 7.55), 0.42, 0.42, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.4, joinstyle="miter"))
    ax.text(1.25, 7.76, L("TE = 테스트(test)", "TE = TEST"), ha="left", va="center",
            fontsize=12, color=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["random", "group"]:
        render(s)
