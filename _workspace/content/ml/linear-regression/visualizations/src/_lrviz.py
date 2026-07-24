"""Shared render utilities for ml/linear-regression frames.
Guarantees exactly 1280x720 webp (figsize 12.8x7.2, dpi 100, NO bbox_inches tight).
Frame-internal text is ASCII / mathtext only (no Korean) per frames rules.
Palette from tools/viz/vizstyle (Paper & Ink)."""
import sys
from pathlib import Path
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon, FancyBboxPatch
import numpy as np
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT

GREEN = "#1f9d55"   # pass marker (used sparingly; always paired with text)
RED = ORANGE        # fail / negative emphasis reuse

def new_fig():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    return fig, ax

def blank(ax, xlim=(0, 128), ylim=(0, 72)):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.axis("off")

def save1280(fig, out_dir, state_id):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    p = out / f"{state_id}.webp"
    fig.savefig(str(p), format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    from PIL import Image
    w, h = Image.open(p).size
    assert (w, h) == (1280, 720), f"{p} is {w}x{h}, expected 1280x720"
    print("saved", p.name, f"{w}x{h}")
    return p

def out_dir_for(viz_id):
    return Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/linear-regression/visualizations/frames") / viz_id

def box(ax, x, y, w, h, face="#ffffff", edge=INK, lw=2.2, z=2, radius=0.0):
    if radius > 0:
        r = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                           facecolor=face, edgecolor=edge, linewidth=lw, zorder=z, joinstyle="miter")
    else:
        r = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw, zorder=z, joinstyle="miter")
    ax.add_patch(r)

def txt(ax, x, y, s, fs=18, color=INK, ha="center", va="center", weight="normal", z=4, family=None):
    ax.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va,
            fontweight=weight, zorder=z, family=family)

def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.4, z=3, style="-|>", mut=18):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style,
                 mutation_scale=mut, color=color, lw=lw, zorder=z, shrinkA=0, shrinkB=0))

def title(ax, s, fs=25):
    ax.text(64, 68.5, s, fontsize=fs, color=INK, ha="center", va="center", fontweight="bold", zorder=5)
