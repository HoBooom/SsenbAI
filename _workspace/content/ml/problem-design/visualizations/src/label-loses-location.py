"""label-loses-location [frames, 2 states] — SCHEMATIC scene (NOT a real photo).
label-only     : scene + output card "class present = 1".
location-unknown: a "?" at each object center + note "location not in label".
English labels only, no Hangul in frame. Deterministic. 1280x720 webp per state.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse

W, H = 1280, 720
RED = "#c0392b"; RED_FILL = "#e79b93"; PLATE = "#cdd2d8"; PLATE_EDGE = "#98a0aa"
LEAF = "#4b8b3b"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "frames", "label-loses-location")

FRAME = (70, 80, 770, 640)
PLATE_C = (420, 545, 540, 150)
APPLES = [(250, 330, 62), (432, 300, 70), (352, 470, 64)]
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


def apple(ax, cx, cy, r):
    ax.add_patch(Circle((cx, cy), r, facecolor=RED_FILL, edgecolor=RED, linewidth=3.0, zorder=3))
    ax.add_patch(Rectangle((cx - 3, cy - r - 14), 6, 16, facecolor="#6b4a2b", edgecolor="none", zorder=4))
    ax.add_patch(Ellipse((cx + 14, cy - r - 6), 22, 11, angle=-28, facecolor=LEAF,
                        edgecolor="#356028", linewidth=1.5, zorder=4))


def scene_base(ax):
    x0, y0, x1, y1 = FRAME
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#f7f8fa",
                          edgecolor=INK, linewidth=2.6, zorder=1, joinstyle="miter"))
    ax.text(x0 + 12, y0 + 26, "input image (schematic)", fontsize=14, color=MUTED,
            ha="left", va="center", zorder=6, style="italic")
    cx, cy, w, h = PLATE_C
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor=PLATE, edgecolor=PLATE_EDGE, linewidth=2.6, zorder=2))
    ax.add_patch(Ellipse((cx, cy - 8), w * 0.78, h * 0.62, facecolor="#e2e6ea",
                        edgecolor=PLATE_EDGE, linewidth=1.4, zorder=2))
    for cx, cy, r in APPLES:
        apple(ax, cx, cy, r)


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
    ax.text(90, 683, "Observe:", fontsize=16, color=ORANGE, fontweight="bold", ha="left", va="center", zorder=6)
    ax.text(196, 683, msg, fontsize=16, color=INK, ha="left", va="center", zorder=6)


def make(state):
    f, ax = canvas()
    scene_base(ax)
    if state == "label-only":
        x0, y0, x1, y1 = card(ax, "Classification output")
        ax.text(x0 + 26, y0 + 118, "class present:", fontsize=18, color=INK, ha="left", va="center", zorder=6)
        ax.add_patch(Rectangle((x0 + 26, y0 + 160), x1 - x0 - 52, 74, facecolor=PRIMARY_FILL,
                              edgecolor=PRIMARY, linewidth=2.4, zorder=6, joinstyle="miter"))
        ax.text(x0 + 46, y0 + 197, "apple  =  1", fontsize=28, color=PRIMARY, fontweight="bold",
                ha="left", va="center", zorder=7)
        ax.text(x0 + 26, y0 + 288, "the label says only WHAT is\npresent, not WHERE or HOW MANY",
                fontsize=16, color=MUTED, ha="left", va="center", zorder=6)
        observe(ax, "the class label alone tells you presence, not position")
        save(f, "label-only.webp")
    elif state == "location-unknown":
        for cx, cy, r in APPLES:
            ax.add_patch(Circle((cx, cy), 30, facecolor="#ffffff", edgecolor=ORANGE,
                              linewidth=3.4, zorder=6))
            ax.text(cx, cy, "?", fontsize=34, color=ORANGE, fontweight="bold",
                    ha="center", va="center", zorder=7)
        x0, y0, x1, y1 = card(ax, "Where is it?")
        ax.text(x0 + 26, y0 + 112, "label = { apple : 1 }", fontsize=19, color=PRIMARY,
                fontweight="bold", ha="left", va="center", zorder=6)
        ax.text(x0 + 26, y0 + 168, "coordinates of each object:", fontsize=17, color=INK,
                ha="left", va="center", zorder=6)
        ax.text(x0 + 26, y0 + 214, "?  ?  ?", fontsize=30, color=ORANGE, fontweight="bold",
                ha="left", va="center", zorder=6)
        ax.text(x0 + 26, y0 + 290, "location is NOT in the label", fontsize=15, color=INK,
                fontweight="bold", ha="left", va="center", zorder=6)
        observe(ax, "each object's location is unknown from a class-only label")
        save(f, "location-unknown.webp")


if __name__ == "__main__":
    for s in ["label-only", "location-unknown"]:
        make(s)
