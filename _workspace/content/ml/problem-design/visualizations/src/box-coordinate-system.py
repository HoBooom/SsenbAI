"""box-coordinate-system [frames, 2 states] — 800x600 image grid, origin TOP-LEFT, x right, y DOWN.
EXACT FIXTURE (must match notebook ml-01-04-box-to-pixels):
  normalized [0.20, 0.25, 0.65, 0.80]  ->  pixel [160, 150, 520, 480]
  image 800x600 ; box width = 520-160 = 360 ; height = 480-150 = 330
The image is drawn at display scale S but ALL LABELS show the true fixture values.
English labels only, no Hangul in frame. Deterministic. 1280x720 webp per state.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "frames", "box-coordinate-system")

IMG_W, IMG_H = 800, 600
S = 0.9
OX, OY = 78, 150                      # canvas pos of image origin (top-left)
NORM = [0.20, 0.25, 0.65, 0.80]
PIX = [160, 150, 520, 480]
BW, BH = PIX[2] - PIX[0], PIX[3] - PIX[1]   # 360, 330
assert (BW, BH) == (360, 330)
assert PIX == [int(NORM[0] * IMG_W), int(NORM[1] * IMG_H), int(NORM[2] * IMG_W), int(NORM[3] * IMG_H)]


def cx(px): return OX + px * S
def cy(py): return OY + py * S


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


def grid_and_axes(ax):
    ax.add_patch(Rectangle((cx(0), cy(0)), IMG_W * S, IMG_H * S, facecolor="#f7f8fa",
                          edgecolor=INK, linewidth=2.6, zorder=1, joinstyle="miter"))
    for gx in range(0, IMG_W + 1, 100):
        ax.plot([cx(gx), cx(gx)], [cy(0), cy(IMG_H)], color=FAINT, linewidth=1.0, zorder=1)
        if gx > 0:
            ax.text(cx(gx), cy(0) - 12, str(gx), fontsize=12, color=MUTED, ha="center", va="bottom", zorder=6)
    for gy in range(0, IMG_H + 1, 100):
        ax.plot([cx(0), cx(IMG_W)], [cy(gy), cy(gy)], color=FAINT, linewidth=1.0, zorder=1)
        if gy > 0:
            ax.text(cx(0) - 12, cy(gy), str(gy), fontsize=12, color=MUTED, ha="right", va="center", zorder=6)
    # origin + axis arrows
    ax.add_patch(Circle((cx(0), cy(0)), 6, facecolor=INK, edgecolor="none", zorder=7))
    ax.text(cx(0) - 10, cy(0) - 14, "(0,0)", fontsize=14, color=INK, fontweight="bold",
            ha="right", va="bottom", zorder=7)
    ax.add_patch(FancyArrowPatch((cx(0), cy(0)), (cx(300), cy(0)), arrowstyle="-|>",
                               mutation_scale=20, color=INK, linewidth=2.4, zorder=7))
    ax.text(cx(310), cy(0) - 12, "x (pixels, right)", fontsize=13, color=INK,
            fontweight="bold", ha="left", va="center", zorder=7)
    ax.add_patch(FancyArrowPatch((cx(0), cy(0)), (cx(0), cy(280)), arrowstyle="-|>",
                               mutation_scale=20, color=INK, linewidth=2.4, zorder=7))
    ax.text(cx(0) - 46, cy(150), "y (pixels, DOWN)", fontsize=13, color=INK,
            fontweight="bold", ha="center", va="center", rotation=90, zorder=7)
    ax.text(cx(IMG_W) - 8, cy(IMG_H) - 10, "image 800 x 600", fontsize=12, color=MUTED,
            ha="right", va="bottom", zorder=6, style="italic")


def draw_box(ax):
    ax.add_patch(Rectangle((cx(PIX[0]), cy(PIX[1])), BW * S, BH * S, facecolor=PRIMARY_FILL,
                          edgecolor=PRIMARY, linewidth=3.4, zorder=4, alpha=0.5, joinstyle="miter"))
    for px, py in [(PIX[0], PIX[1]), (PIX[2], PIX[1]), (PIX[0], PIX[3]), (PIX[2], PIX[3])]:
        ax.add_patch(Circle((cx(px), cy(py)), 5.5, facecolor=PRIMARY, edgecolor="white",
                          linewidth=1.2, zorder=6))


def make(state):
    f, ax = canvas()
    ax.text(30, 58, "Box coordinate system", fontsize=22, color=INK, fontweight="bold",
            ha="left", va="center", zorder=8)
    grid_and_axes(ax)
    draw_box(ax)
    xL, yT, xR, yB = cx(PIX[0]), cy(PIX[1]), cx(PIX[2]), cy(PIX[3])
    mx, my = (xL + xR) / 2, (yT + yB) / 2

    def lab(x, y, s, ha="center", va="center", col=ORANGE):
        ax.text(x, y, s, fontsize=16, color=col, fontweight="bold", ha=ha, va=va, zorder=8,
                bbox=dict(boxstyle="square,pad=0.22", fc="white", ec=col, lw=1.8))

    if state == "normalized":
        title = "Normalized coords (0..1)"
        lab(mx, yT - 20, "y_min = 0.25", va="bottom")
        lab(mx, yB + 20, "y_max = 0.80", va="top")
        lab(xL - 16, my, "x_min\n0.20", ha="right")
        lab(xR + 16, my, "x_max\n0.65", ha="left")
        panel = [("normalized box", INK, 18, True),
                 ("", INK, 8, False),
                 ("x_min = 0.20", PRIMARY, 19, True),
                 ("y_min = 0.25", PRIMARY, 19, True),
                 ("x_max = 0.65", PRIMARY, 19, True),
                 ("y_max = 0.80", PRIMARY, 19, True),
                 ("", INK, 8, False),
                 ("= fraction of the", MUTED, 15, False),
                 ("  image width / height", MUTED, 15, False)]
        name = "normalized.webp"
    else:
        title = "Pixel coords (x image size)"
        lab(mx, yT - 20, "y_min = 150", va="bottom")
        lab(mx, yB + 20, "y_max = 480", va="top")
        lab(xL - 16, my, "x_min\n160", ha="right")
        lab(xR + 16, my, "x_max\n520", ha="left")
        # width / height arrows INSIDE the box (no collision with edge labels)
        ax.annotate("", xy=(xR - 6, yB - 26), xytext=(xL + 6, yB - 26),
                    arrowprops=dict(arrowstyle="<|-|>", color=PRIMARY, lw=2.2), zorder=8)
        ax.text(mx, yB - 40, "width = 360", fontsize=14, color=PRIMARY, fontweight="bold",
                ha="center", va="bottom", zorder=9)
        ax.annotate("", xy=(xL + 30, yB - 6), xytext=(xL + 30, yT + 6),
                    arrowprops=dict(arrowstyle="<|-|>", color=PRIMARY, lw=2.2), zorder=8)
        ax.text(xL + 44, my, "height = 330", fontsize=14, color=PRIMARY, fontweight="bold",
                ha="left", va="center", rotation=90, zorder=9)
        panel = [("pixel box", INK, 18, True),
                 ("", INK, 8, False),
                 ("x_min = 160", PRIMARY, 19, True),
                 ("y_min = 150", PRIMARY, 19, True),
                 ("x_max = 520", PRIMARY, 19, True),
                 ("y_max = 480", PRIMARY, 19, True),
                 ("", INK, 8, False),
                 ("width  = 520 - 160 = 360", INK, 15, True),
                 ("height = 480 - 150 = 330", INK, 15, True)]
        name = "pixel.webp"

    # right info panel
    px0, py0, px1, py1 = 830, 150, 1252, 690
    ax.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0, facecolor="#ffffff", edgecolor=INK,
                          linewidth=2.4, zorder=5, joinstyle="miter"))
    ax.add_patch(Rectangle((px0, py0), px1 - px0, 54, facecolor=PRIMARY_FILL, edgecolor=INK,
                          linewidth=2.4, zorder=6, joinstyle="miter"))
    ax.text((px0 + px1) / 2, py0 + 27, title, fontsize=18, color=INK, fontweight="bold",
            ha="center", va="center", zorder=7)
    yy = py0 + 108
    for txt, col, fs, bold in panel:
        ax.text(px0 + 30, yy, txt, fontsize=fs, color=col, fontweight="bold" if bold else "normal",
                ha="left", va="center", zorder=7)
        yy += 44
    save(f, name)


if __name__ == "__main__":
    for s in ["normalized", "pixel"]:
        make(s)
