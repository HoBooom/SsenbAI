"""S5 viz #1 — labels-hidden-scatter (frames: labeled, hidden).
SCHEMATIC bill_length(x) vs bill_depth(y) scatter, ~45 pts in 3 loose groups.
labeled: 3 colors + 3 marker shapes (species proxy A/B/C).
hidden : same points, all grey, same shape -> names gone, structure remains.
NO Korean inside frame. Deterministic (fixed seed). 1280x720 each.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import *  # CANVAS INK PRIMARY ORANGE MUTED FAINT + np, plt, Rectangle
from PIL import Image

GREEN = "#1a7f5a"
OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/labels-hidden-scatter"
os.makedirs(OUT, exist_ok=True)

# --- shared schematic cloud (fixed seed) — resembles bill_length vs bill_depth ---
def make_cloud():
    rng = np.random.default_rng(7)
    ax_ = rng.normal(39.0, 1.8, 15); ay = rng.normal(18.4, 1.0, 15)   # A: short bill, deep
    bx = rng.normal(47.5, 2.2, 15);  by = rng.normal(15.0, 0.8, 15)    # B: long bill, shallow
    cx = rng.normal(49.0, 1.8, 15);  cy = rng.normal(18.4, 0.9, 15)    # C: long bill, deep
    return (ax_, ay), (bx, by), (cx, cy)

XLIM = (30, 57); YLIM = (12.5, 22)

def new_fig():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    f.subplots_adjust(left=0.085, right=0.975, top=0.885, bottom=0.10)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK); ax.spines[s].set_linewidth(1.8)
    ax.tick_params(colors=INK, labelsize=13, width=1.4)
    ax.grid(True, color=FAINT, linewidth=0.8); ax.set_axisbelow(True)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_xlabel("bill length (mm)", fontsize=15, color=INK, fontweight="bold")
    ax.set_ylabel("bill depth (mm)", fontsize=15, color=INK, fontweight="bold")
    ax.text(0.995, 0.02, "schematic (synthetic)", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=11, color=MUTED, style="italic")
    return f, ax

def save_exact(f, path):
    f.savefig(path, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    im = Image.open(path)
    if im.size != (1280, 720):
        base = Image.new("RGB", (1280, 720), (255, 255, 255))
        base.paste(im.convert("RGB"), (0, 0))
        base.save(path, "WEBP")
    print("saved", os.path.basename(path), Image.open(path).size)

A, B, C = make_cloud()

# ---- state: labeled ----
f, ax = new_fig()
ax.set_title("Labeled: species known (color + shape)", fontsize=19, color=INK,
             fontweight="bold", pad=14)
ax.scatter(*A, s=95, marker="o", c=PRIMARY, edgecolors=INK, linewidths=1.1, label="Species A", zorder=3)
ax.scatter(*B, s=95, marker="s", c=ORANGE,  edgecolors=INK, linewidths=1.1, label="Species B", zorder=3)
ax.scatter(*C, s=110, marker="^", c=GREEN,  edgecolors=INK, linewidths=1.1, label="Species C", zorder=3)
leg = ax.legend(loc="upper left", fontsize=13, frameon=True, framealpha=1.0,
                edgecolor=INK, facecolor="#ffffff")
leg.get_frame().set_linewidth(1.4)
save_exact(f, os.path.join(OUT, "labeled.webp"))

# ---- state: hidden ----
f, ax = new_fig()
ax.set_title("Unlabeled: names hidden (same points)", fontsize=19, color=INK,
             fontweight="bold", pad=14)
for (gx, gy) in (A, B, C):
    ax.scatter(gx, gy, s=95, marker="o", c=MUTED, edgecolors=INK, linewidths=1.0, zorder=3)
ax.text(0.995, 0.965, "no colors, no names\ndensity & distance remain", transform=ax.transAxes,
        ha="right", va="top", fontsize=13, color=INK, fontweight="bold")
save_exact(f, os.path.join(OUT, "hidden.webp"))
