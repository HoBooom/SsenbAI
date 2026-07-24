"""semantic-vs-instance-mask [frames, 4 states] — SCHEMATIC scene, 3 same-class objects touching.
original : the 3 objects visible.
semantic : all 3 merged into ONE class region (single fill).
instance : 3 different IDs with different fills + distinct hatch patterns (color-independent).
outline  : only boundary lines, emphasizing where they touch.
English labels only, no Hangul in frame. Deterministic. 1280x720 webp per state.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "frames", "semantic-vs-instance-mask")

# three touching/overlapping same-class objects (cx, cy, r)
OBJS = [(430, 330, 122), (650, 330, 122), (540, 500, 122)]
FRAME = (56, 78, 812, 700)
CARD = (852, 78, 1224, 700)


def canvas():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), W, H, facecolor=CANVAS, edgecolor="none", zorder=0))
    return f, ax


def save(f, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    f.savefig(p, format="webp", dpi=100); plt.close(f)
    print("saved", p)


def frame_bg(ax):
    x0, y0, x1, y1 = FRAME
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#f7f8fa", edgecolor=INK,
                          linewidth=2.6, zorder=1, joinstyle="miter"))


def card(ax, title, lines, foot=None):
    x0, y0, x1, y1 = CARD
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#ffffff", edgecolor=INK,
                          linewidth=2.4, zorder=6, joinstyle="miter"))
    ax.add_patch(Rectangle((x0, y0), x1 - x0, 56, facecolor=PRIMARY_FILL, edgecolor=INK,
                          linewidth=2.4, zorder=7, joinstyle="miter"))
    ax.text((x0 + x1) / 2, y0 + 28, title, fontsize=21, color=INK, fontweight="bold",
            ha="center", va="center", zorder=8)
    yy = y0 + 100
    for ln in lines:
        ax.text(x0 + 24, yy, ln, fontsize=16, color=INK, ha="left", va="center", zorder=8)
        yy += 42
    if foot:
        ax.add_patch(Rectangle((x0 + 16, y1 - 96), x1 - x0 - 32, 78, facecolor=ORANGE_FILL,
                              edgecolor=ORANGE, linewidth=2.0, zorder=8, joinstyle="miter"))
        ax.text((x0 + x1) / 2, y1 - 57, foot, fontsize=15, color=INK, ha="center",
                va="center", zorder=9, wrap=True)


def make(state):
    f, ax = canvas()
    frame_bg(ax)

    if state == "original":
        cols = ["#e79b93", "#e79b93", "#e79b93"]
        for (cx, cy, r), c in zip(OBJS, cols):
            ax.add_patch(Circle((cx, cy), r, facecolor=c, edgecolor="#c0392b", linewidth=3.0, zorder=3))
        for i, (cx, cy, r) in enumerate(OBJS, 1):
            ax.text(cx, cy, "obj %d" % i, fontsize=17, color="#7a231a", fontweight="bold",
                    ha="center", va="center", zorder=4)
        card(ax, "Original", ["scene: 3 objects of the", "SAME class, touching.", "",
                              "Each is a separate", "physical object."],
             foot="3 same-class objects,\nvisibly overlapping")
        save(f, "original.webp")

    elif state == "semantic":
        # single merged region: same fill, no internal edges -> reads as one blob
        for cx, cy, r in OBJS:
            ax.add_patch(Circle((cx, cy), r, facecolor=PRIMARY_FILL, edgecolor="none", zorder=3))
        # single outer-ish emphasis: draw each with faint same-color edge
        for cx, cy, r in OBJS:
            ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=PRIMARY, linewidth=2.0, zorder=4, alpha=0.35))
        ax.text(540, 400, "class = apple", fontsize=22, color=PRIMARY, fontweight="bold",
                ha="center", va="center", zorder=6)
        card(ax, "Semantic mask", ["all same-class pixels ->", "ONE class region.", "",
                                    "regions = 1", "instances = not distinguished"],
             foot="same class merges into a\nsingle labelled region")
        save(f, "semantic.webp")

    elif state == "instance":
        fills = [PRIMARY_FILL, ORANGE_FILL, "#dcecd7"]
        edges = [PRIMARY, ORANGE, "#1f7a33"]
        hatches = ["///", "...", "xxx"]
        ids = ["ID 1", "ID 2", "ID 3"]
        # draw non-overlapping-looking by z-order; each keeps its own boundary
        for (cx, cy, r), fc, ec, ht in zip(OBJS, fills, edges, hatches):
            ax.add_patch(Circle((cx, cy), r, facecolor=fc, edgecolor=ec, linewidth=3.2,
                              hatch=ht, zorder=3))
        for (cx, cy, r), lab, ec in zip(OBJS, ids, edges):
            ax.text(cx, cy, lab, fontsize=19, color=INK, fontweight="bold",
                    ha="center", va="center", zorder=5,
                    bbox=dict(boxstyle="square,pad=0.2", fc="white", ec=ec, lw=1.8))
        card(ax, "Instance mask", ["each object -> its own ID", "with a distinct hatch", "(color-independent).", "",
                                    "instances = 3", "boundaries = kept"],
             foot="different IDs + hatches keep\neach object separate")
        save(f, "instance.webp")

    elif state == "outline":
        for cx, cy, r in OBJS:
            ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=INK, linewidth=3.4, zorder=3))
        # emphasize touch/overlap points between pairs
        pairs = [(0, 1), (0, 2), (1, 2)]
        for a, b in pairs:
            x1, y1, r1 = OBJS[a]; x2, y2, r2 = OBJS[b]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.add_patch(Circle((mx, my), 16, facecolor=ORANGE, edgecolor="white", linewidth=2.0, zorder=6))
        ax.text(540, 400, "boundaries", fontsize=20, color=INK, fontweight="bold",
                ha="center", va="center", zorder=6)
        # legend for touch marker
        ax.add_patch(Circle((120, 660), 12, facecolor=ORANGE, edgecolor="white", linewidth=1.6, zorder=6))
        ax.text(144, 660, "contact point", fontsize=15, color=INK, ha="left", va="center", zorder=6)
        card(ax, "Outline", ["only boundary lines.", "", "orange marks = where two",
                             "objects TOUCH.", "", "the contact edges are what",
                             "separate instances."],
             foot="touching edges must be split\nto count instances")
        save(f, "outline.webp")


if __name__ == "__main__":
    for s in ["original", "semantic", "instance", "outline"]:
        make(s)
