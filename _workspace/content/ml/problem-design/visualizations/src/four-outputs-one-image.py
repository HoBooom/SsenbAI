"""four-outputs-one-image [frames, 4 states] — SCHEMATIC scene (NOT a real photo).
Same abstract scene (3 apples + 1 plate, fixed positions) shown 4 ways:
classification / box / detection / segmentation. English labels only, no Hangul in frame.
Deterministic (all positions hardcoded). Output: 1280x720 webp per state.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, Polygon
import numpy as np

W, H = 1280, 720
RED = "#c0392b"; RED_FILL = "#e79b93"; PLATE = "#cdd2d8"; PLATE_EDGE = "#98a0aa"
LEAF = "#4b8b3b"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "frames", "four-outputs-one-image")

# scene (canvas coords, y-down)
FRAME = (70, 80, 770, 640)          # x0,y0,x1,y1
PLATE_C = (420, 545, 540, 150)      # cx,cy,w,h
APPLES = [(250, 330, 62), (432, 300, 70), (352, 470, 64)]  # cx,cy,r
CARD = (812, 80, 1214, 640)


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


def apple(ax, cx, cy, r, fill=RED_FILL, edge=RED, lw=3.0, mask=False, hatch=None, z=3):
    ax.add_patch(Circle((cx, cy), r, facecolor=fill, edgecolor=edge, linewidth=lw,
                        zorder=z, hatch=hatch, alpha=0.9 if mask else 1.0))
    # stem
    ax.add_patch(Rectangle((cx - 3, cy - r - 14), 6, 16, facecolor="#6b4a2b",
                          edgecolor="none", zorder=z + 1))
    # leaf
    ax.add_patch(Ellipse((cx + 14, cy - r - 6), 22, 11, angle=-28, facecolor=LEAF,
                        edgecolor="#356028", linewidth=1.5, zorder=z + 1))


def scene_base(ax):
    x0, y0, x1, y1 = FRAME
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#f7f8fa",
                          edgecolor=INK, linewidth=2.6, zorder=1, joinstyle="miter"))
    ax.text(x0 + 12, y0 + 26, "input image (schematic)", fontsize=14, color=MUTED,
            ha="left", va="center", zorder=6, style="italic")
    cx, cy, w, h = PLATE_C
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor=PLATE, edgecolor=PLATE_EDGE,
                        linewidth=2.6, zorder=2))
    ax.add_patch(Ellipse((cx, cy - 8), w * 0.78, h * 0.62, facecolor="#e2e6ea",
                        edgecolor=PLATE_EDGE, linewidth=1.4, zorder=2))


def card(ax, title):
    x0, y0, x1, y1 = CARD
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#ffffff",
                          edgecolor=INK, linewidth=2.4, zorder=4, joinstyle="miter"))
    ax.add_patch(Rectangle((x0, y0), x1 - x0, 58, facecolor=PRIMARY_FILL,
                          edgecolor=INK, linewidth=2.4, zorder=5, joinstyle="miter"))
    ax.text((x0 + x1) / 2, y0 + 29, title, fontsize=23, color=INK, fontweight="bold",
            ha="center", va="center", zorder=6)
    return x0, y0, x1, y1


def observe(ax, msg):
    ax.add_patch(Rectangle((70, 662), 1144, 42, facecolor=ORANGE_FILL, edgecolor=ORANGE,
                          linewidth=2.0, zorder=4, joinstyle="miter"))
    ax.text(90, 683, "Observe:", fontsize=16, color=ORANGE, fontweight="bold",
            ha="left", va="center", zorder=6)
    ax.text(196, 683, msg, fontsize=16, color=INK, ha="left", va="center", zorder=6)


def bbox(ax, cx, cy, r, color=PRIMARY, dashed=False, pad=6):
    ax.add_patch(Rectangle((cx - r - pad, cy - r - pad), 2 * (r + pad), 2 * (r + pad),
                          facecolor="none", edgecolor=color, linewidth=3.0, zorder=5,
                          linestyle=(0, (6, 4)) if dashed else "solid", joinstyle="miter"))


def img_coords(cx, cy, r):
    # convert canvas -> image-local pixel coords (origin at frame top-left)
    x0, y0, _, _ = FRAME
    return [int(cx - r - x0), int(cy - r - y0), int(cx + r - x0), int(cy + r - y0)]


def make(state):
    f, ax = canvas()
    scene_base(ax)

    if state == "classification":
        for cx, cy, r in APPLES:
            apple(ax, cx, cy, r)
        x0, y0, x1, y1 = card(ax, "Classification")
        lines = ["output = image-level label", "",
                 "apple :  present  (1)", "",
                 "count     :  unknown",
                 "location  :  unknown"]
        yy = y0 + 110
        for ln in lines:
            bold = "apple" in ln
            ax.text(x0 + 26, yy, ln, fontsize=19 if bold else 17,
                    color=PRIMARY if bold else INK, fontweight="bold" if bold else "normal",
                    ha="left", va="center", zorder=6)
            yy += 52
        observe(ax, "image-level label keeps the class but loses count and location")
        save(f, "classification.webp")

    elif state == "box":
        for cx, cy, r in APPLES:
            apple(ax, cx, cy, r)
        cx, cy, r = APPLES[1]
        bbox(ax, cx, cy, r, PRIMARY)
        b = img_coords(cx, cy, r)
        x0, y0, x1, y1 = card(ax, "Box  (one object)")
        ax.text(x0 + 26, y0 + 110, "one selected object", fontsize=17, color=INK,
                ha="left", va="center", zorder=6)
        ax.text(x0 + 26, y0 + 170, "[x_min, y_min, x_max, y_max]", fontsize=17,
                color=MUTED, ha="left", va="center", zorder=6)
        ax.text(x0 + 26, y0 + 220, "= [%d, %d, %d, %d]" % tuple(b), fontsize=21,
                color=PRIMARY, fontweight="bold", ha="left", va="center", zorder=6)
        ax.add_patch(Rectangle((x0 + 26, y0 + 300), 60, 60, facecolor="none",
                              edgecolor=PRIMARY, linewidth=3.0, zorder=6, joinstyle="miter"))
        ax.text(x0 + 100, y0 + 330, "= axis-aligned\n   rectangle", fontsize=16, color=INK,
                ha="left", va="center", zorder=6)
        observe(ax, "the rectangle also encloses some background pixels inside it")
        save(f, "box.webp")

    elif state == "detection":
        for cx, cy, r in APPLES:
            apple(ax, cx, cy, r)
            bbox(ax, cx, cy, r, PRIMARY)
        # plate box
        pcx, pcy, pw, ph = PLATE_C
        ax.add_patch(Rectangle((pcx - pw / 2 - 4, pcy - ph / 2 - 4), pw + 8, ph + 8,
                              facecolor="none", edgecolor=ORANGE, linewidth=3.0, zorder=5,
                              joinstyle="miter"))
        for i, (cx, cy, r) in enumerate(APPLES, 1):
            ax.text(cx - r - 6, cy - r - 14, "apple", fontsize=13, color=PRIMARY,
                    fontweight="bold", ha="left", va="bottom", zorder=6,
                    bbox=dict(boxstyle="square,pad=0.15", fc="white", ec=PRIMARY, lw=1.2))
        ax.text(pcx - pw / 2, pcy + ph / 2 + 8, "plate", fontsize=13, color=ORANGE,
                fontweight="bold", ha="left", va="top", zorder=6,
                bbox=dict(boxstyle="square,pad=0.15", fc="white", ec=ORANGE, lw=1.2))
        x0, y0, x1, y1 = card(ax, "Detection")
        ax.text(x0 + 26, y0 + 104, "set of { class , box }:", fontsize=17, color=INK,
                ha="left", va="center", zorder=6)
        rows = [("apple", PRIMARY), ("apple", PRIMARY), ("apple", PRIMARY), ("plate", ORANGE)]
        yy = y0 + 158
        for cls, col in rows:
            ax.add_patch(Rectangle((x0 + 30, yy - 15), 30, 30, facecolor="none",
                                  edgecolor=col, linewidth=2.4, zorder=6, joinstyle="miter"))
            ax.text(x0 + 78, yy, cls, fontsize=18, color=col, fontweight="bold",
                    ha="left", va="center", zorder=6)
            yy += 52
        ax.text(x0 + 26, yy + 8, "-> 3 apples + 1 plate", fontsize=17, color=INK,
                ha="left", va="center", zorder=6)
        observe(ax, "every object receives its own class and box (count + location kept)")
        save(f, "detection.webp")

    elif state == "segmentation":
        pcx, pcy, pw, ph = PLATE_C
        # semantic union overlay tint on plate
        ax.add_patch(Ellipse((pcx, pcy), pw, ph, facecolor=ORANGE_FILL, edgecolor=ORANGE,
                            linewidth=2.4, zorder=3, alpha=0.7))
        for cx, cy, r in APPLES:
            apple(ax, cx, cy, r, fill=PRIMARY_FILL, edge=PRIMARY, lw=3.2, mask=True)
        x0, y0, x1, y1 = card(ax, "Segmentation")
        ax.text(x0 + 26, y0 + 100, "per-object pixel mask", fontsize=17, color=INK,
                ha="left", va="center", zorder=6)
        # legend swatches
        ax.add_patch(Circle((x0 + 50, y0 + 160), 20, facecolor=PRIMARY_FILL,
                          edgecolor=PRIMARY, linewidth=2.6, zorder=6))
        ax.text(x0 + 84, y0 + 160, "apple mask (follows outline)", fontsize=16, color=INK,
                ha="left", va="center", zorder=6)
        ax.add_patch(Ellipse((x0 + 50, y0 + 218), 44, 24, facecolor=ORANGE_FILL,
                            edgecolor=ORANGE, linewidth=2.6, zorder=6))
        ax.text(x0 + 84, y0 + 218, "plate mask", fontsize=16, color=INK,
                ha="left", va="center", zorder=6)
        ax.text(x0 + 26, y0 + 288, "+ semantic union overlay", fontsize=17, color=MUTED,
                ha="left", va="center", zorder=6)
        observe(ax, "the mask hugs each object outline (pixel-precise), unlike a box")
        save(f, "segmentation.webp")


if __name__ == "__main__":
    for s in ["classification", "box", "detection", "segmentation"]:
        make(s)
