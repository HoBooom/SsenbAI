"""S5 viz #5 — anomaly-to-review (frames: case-error, case-rare-normal, case-group-diff).
Fixed review flow: high score -> check source -> group context -> conclusion -> action.
Same skeleton, 3 case cards differ only in conclusion + action. No auto-delete path (crossed out).
NO Korean inside frame. Deterministic. 1280x720 each.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import *
from matplotlib.patches import Rectangle, FancyArrowPatch
from PIL import Image

RED = "#c0392b"
OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/anomaly-to-review"
os.makedirs(OUT, exist_ok=True)

def save_exact(f, path):
    f.savefig(path, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    im = Image.open(path)
    if im.size != (1280, 720):
        base = Image.new("RGB", (1280, 720), (255, 255, 255))
        base.paste(im.convert("RGB"), (0, 0)); base.save(path, "WEBP")
    print("saved", os.path.basename(path), Image.open(path).size)

def box(ax, cx, cy, w, h, text, edge=INK, face="#ffffff", tcol=INK, lw=2.4, fs=15):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=tcol,
            fontweight="bold", zorder=4)

def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.6):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=20,
                 color=color, linewidth=lw, zorder=2, shrinkA=2, shrinkB=2))

CASES = {
    "case-error": {
        "tag": "Case A", "concl": "Measurement\nerror",
        "action": "Correct /\nre-collect"},
    "case-rare-normal": {
        "tag": "Case B", "concl": "Valid rare individual\n(other species / sex)",
        "action": "Keep in\ndataset"},
    "case-group-diff": {
        "tag": "Case C", "concl": "Group\ndifference",
        "action": "Policy\nreview"},
}

def draw(state):
    c = CASES[state]
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)

    ax.text(0.45, 6.75, "%s" % c["tag"], ha="left", va="center", fontsize=17,
            color="#ffffff", fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.35", fc=INK, ec=INK))
    ax.text(6.4, 6.75, "Same high anomaly score  ->  investigate, don't auto-delete",
            ha="center", va="center", fontsize=18, color=INK, fontweight="bold")

    # Row 1: fixed pipeline
    y1 = 5.0; w = 2.55; h = 1.15
    xs = [2.1, 6.4, 10.7]
    box(ax, xs[0], y1, w, h, "High anomaly\nscore", edge=ORANGE, face=ORANGE_FILL)
    box(ax, xs[1], y1, w, h, "Check data\nsource")
    box(ax, xs[2], y1, w, h, "Group\ncontext")
    arrow(ax, xs[0] + w / 2, y1, xs[1] - w / 2, y1)
    arrow(ax, xs[1] + w / 2, y1, xs[2] - w / 2, y1)
    # down to conclusion
    arrow(ax, xs[2], y1 - h / 2, xs[2], 3.15)

    # Row 2: case-specific conclusion -> action (highlighted PRIMARY)
    y2 = 2.55
    box(ax, 8.9, y2, 3.4, 1.35, "Conclusion:\n" + c["concl"], edge=PRIMARY,
        face=PRIMARY_FILL, tcol=INK, lw=2.8, fs=15)
    box(ax, 3.6, y2, 3.4, 1.35, "Action:\n" + c["action"], edge=PRIMARY,
        face="#ffffff", tcol=PRIMARY, lw=2.8, fs=15)
    # conclusion (right) -> action (left)
    arrow(ax, 8.9 - 3.4 / 2, y2, 3.6 + 3.4 / 2, y2, color=PRIMARY, lw=3.0)
    ax.text(6.25, y2 + 0.42, "leads to", ha="center", va="center", fontsize=12,
            color=MUTED, style="italic")

    # No auto-delete path (crossed out)
    bx, by, bw, bh = 6.4, 0.72, 3.2, 0.95
    ax.add_patch(Rectangle((bx - bw / 2, by - bh / 2), bw, bh, facecolor="#ffffff",
                 edgecolor=RED, linewidth=2.2, joinstyle="miter", zorder=3))
    ax.text(bx, by, "auto-delete", ha="center", va="center", fontsize=15, color=RED,
            fontweight="bold", zorder=4)
    ax.plot([bx - bw / 2, bx + bw / 2], [by + bh / 2, by - bh / 2], color=RED, lw=2.4, zorder=5)
    ax.plot([bx - bw / 2, bx + bw / 2], [by - bh / 2, by + bh / 2], color=RED, lw=2.4, zorder=5)
    ax.text(bx + bw / 2 + 0.3, by, "no auto-delete path", ha="left", va="center",
            fontsize=13, color=RED, fontweight="bold")

    save_exact(f, os.path.join(OUT, state + ".webp"))

for s in CASES:
    draw(s)
