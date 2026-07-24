"""annotation-cost-vs-action [frames, 3 states] — same object at 3 annotation levels.
Each state shows: the annotation, possible ACTIONS, RELATIVE workload (Low/Med/High) and main error type.
Workload is a RELATIVE rating only (not real statistics). English labels only, no Hangul in frame.
Deterministic. 1280x720 webp per state.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse

W, H = 1280, 720
RED = "#c0392b"; RED_FILL = "#e79b93"; LEAF = "#4b8b3b"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "frames", "annotation-cost-vs-action")

FRAME = (60, 92, 620, 700)
APPLE = (340, 400, 150)     # cx, cy, r
CARD = (664, 92, 1224, 700)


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


def apple(ax, mask=False, hatch=None):
    cx, cy, r = APPLE
    fc = PRIMARY_FILL if mask else RED_FILL
    ec = PRIMARY if mask else RED
    ax.add_patch(Circle((cx, cy), r, facecolor=fc, edgecolor=ec, linewidth=3.4, zorder=3,
                        hatch=hatch, alpha=0.92 if mask else 1.0))
    ax.add_patch(Rectangle((cx - 5, cy - r - 26), 10, 30, facecolor="#6b4a2b", edgecolor="none", zorder=4))
    ax.add_patch(Ellipse((cx + 28, cy - r - 8), 40, 20, angle=-28, facecolor=LEAF,
                        edgecolor="#356028", linewidth=1.6, zorder=4))


def frame_bg(ax, caption):
    x0, y0, x1, y1 = FRAME
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#f7f8fa", edgecolor=INK,
                          linewidth=2.6, zorder=1, joinstyle="miter"))
    ax.text((x0 + x1) / 2, y0 + 24, caption, fontsize=15, color=MUTED, ha="center",
            va="center", zorder=6, style="italic")


def workload_bar(ax, level):
    # level in {1,2,3}
    x0, y = 690, 470
    seg_w, gap = 168, 6
    labels = ["Low", "Med", "High"]
    cols = ["#dcecd7", "#fbe6cf", "#f6c9c0"]
    edges = ["#1f7a33", ORANGE, RED]
    for i in range(3):
        filled = (i < level)
        ax.add_patch(Rectangle((x0 + i * (seg_w + gap), y), seg_w, 60,
                              facecolor=cols[i] if filled else "#ffffff",
                              edgecolor=edges[i] if filled else FAINT,
                              linewidth=3.0 if filled else 1.8, zorder=6, joinstyle="miter"))
        ax.text(x0 + i * (seg_w + gap) + seg_w / 2, y + 30, labels[i],
                fontsize=18, color=edges[i] if filled else MUTED,
                fontweight="bold" if filled else "normal", ha="center", va="center", zorder=7)


def make(state):
    cfg = {
        "label": dict(title="Image label", cap="annotation: whole-image tag",
                      action=["product tagging", "\"is an apple present?\""],
                      workload=1, err="cannot locate or count objects", fname="label.webp"),
        "box": dict(title="Bounding box", cap="annotation: rectangle",
                    action=["count objects", "rough location / crop"],
                    workload=2, err="background pixels inside the box", fname="box.webp"),
        "mask": dict(title="Instance mask", cap="annotation: pixel outline",
                     action=["exact outline / area", "grasp point, precise crop"],
                     workload=3, err="labeling cost & boundary noise", fname="mask.webp"),
    }[state]

    f, ax = canvas()
    frame_bg(ax, cfg["cap"])
    cx, cy, r = APPLE

    if state == "label":
        apple(ax)
        ax.add_patch(Rectangle((FRAME[0] + 24, FRAME[3] - 74), 240, 50, facecolor=PRIMARY_FILL,
                              edgecolor=PRIMARY, linewidth=2.6, zorder=6, joinstyle="miter"))
        ax.text(FRAME[0] + 44, FRAME[3] - 49, "apple = 1", fontsize=22, color=PRIMARY,
                fontweight="bold", ha="left", va="center", zorder=7)
    elif state == "box":
        apple(ax)
        ax.add_patch(Rectangle((cx - r - 8, cy - r - 8), 2 * (r + 8), 2 * (r + 8),
                              facecolor="none", edgecolor=PRIMARY, linewidth=3.4, zorder=6, joinstyle="miter"))
        ax.text(cx - r - 8, cy - r - 18, "box", fontsize=15, color=PRIMARY, fontweight="bold",
                ha="left", va="bottom", zorder=7)
    elif state == "mask":
        apple(ax, mask=True, hatch="///")
        ax.text(cx, cy, "mask", fontsize=20, color=PRIMARY, fontweight="bold",
                ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="square,pad=0.2", fc="white", ec=PRIMARY, lw=1.8))

    # card
    x0, y0, x1, y1 = CARD
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#ffffff", edgecolor=INK,
                          linewidth=2.4, zorder=5, joinstyle="miter"))
    ax.add_patch(Rectangle((x0, y0), x1 - x0, 58, facecolor=PRIMARY_FILL, edgecolor=INK,
                          linewidth=2.4, zorder=6, joinstyle="miter"))
    ax.text((x0 + x1) / 2, y0 + 29, cfg["title"], fontsize=23, color=INK, fontweight="bold",
            ha="center", va="center", zorder=7)

    ax.text(x0 + 26, y0 + 104, "possible actions:", fontsize=17, color=INK, fontweight="bold",
            ha="left", va="center", zorder=7)
    yy = y0 + 150
    for a in cfg["action"]:
        ax.text(x0 + 40, yy, "- " + a, fontsize=17, color=PRIMARY, ha="left", va="center", zorder=7)
        yy += 42

    ax.text(x0 + 26, y0 + 300, "relative annotation workload:", fontsize=17, color=INK,
            fontweight="bold", ha="left", va="center", zorder=7)
    workload_bar(ax, cfg["workload"])
    ax.text(x0 + 26, y0 + 470, "(relative rating, not real stats)", fontsize=12, color=MUTED,
            ha="left", va="center", zorder=7)

    ax.add_patch(Rectangle((x0 + 22, y1 - 118), x1 - x0 - 44, 92, facecolor=ORANGE_FILL,
                          edgecolor=ORANGE, linewidth=2.2, zorder=7, joinstyle="miter"))
    ax.text(x0 + 42, y1 - 88, "main error type:", fontsize=16, color=ORANGE, fontweight="bold",
            ha="left", va="center", zorder=8)
    ax.text(x0 + 42, y1 - 54, cfg["err"], fontsize=18, color=INK, fontweight="bold",
            ha="left", va="center", zorder=8)
    save(f, cfg["fname"])


if __name__ == "__main__":
    for s in ["label", "box", "mask"]:
        make(s)
