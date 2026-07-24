"""S5 viz #3 — scaling-changes-neighbor (frames: raw-units, scaled).  REAL 9-row snapshot.
Nearest neighbor to P1 computed on ALL 4 dims (bill_len, bill_depth, flipper, mass).
raw-units : raw Euclidean -> nearest is P2 (d=50.27), mass dominates.
scaled    : min-max each feature 0..1 -> nearest is P7 (d=0.296).
Plotted on bill_length(x) vs body_mass(y); point positions identical in both states,
only the highlighted neighbor link + distance change. NO Korean inside frame. 1280x720.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import *
from matplotlib.patches import FancyArrowPatch
from PIL import Image

OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/scaling-changes-neighbor"
os.makedirs(OUT, exist_ok=True)

# bill_length_mm, bill_depth_mm, flipper_length_mm, body_mass_g
P = np.array([
    [39.1, 18.7, 181, 3750],   # P1
    [39.5, 17.4, 186, 3800],   # P2
    [40.3, 18.0, 195, 3250],   # P3
    [36.7, 19.3, 193, 3450],   # P5
    [39.3, 20.6, 190, 3650],   # P6
    [38.9, 17.8, 181, 3625],   # P7
    [39.2, 19.6, 195, 4675],   # P8
    [34.1, 18.1, 193, 3475],   # P9
    [42.0, 20.2, 190, 4250],   # P10
], dtype=float)
NAME = ["P1", "P2", "P3", "P5", "P6", "P7", "P8", "P9", "P10"]

# distances from P1 (index 0) on all 4 dims
raw_d = np.linalg.norm(P - P[0], axis=1)
mn = P.min(0); mx = P.max(0)
Ps = (P - mn) / (mx - mn)
scl_d = np.linalg.norm(Ps - Ps[0], axis=1)
print("raw nearest  ->", NAME[np.argsort(raw_d)[1]], round(raw_d[np.argsort(raw_d)[1]], 3))
print("scl nearest  ->", NAME[np.argsort(scl_d)[1]], round(scl_d[np.argsort(scl_d)[1]], 3))

# visual coords: bill_length (x) vs body_mass (y)
VX = P[:, 0]; VY = P[:, 3]
XLIM = (33, 43.5); YLIM = (3050, 4850)

def save_exact(f, path):
    f.savefig(path, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    im = Image.open(path)
    if im.size != (1280, 720):
        base = Image.new("RGB", (1280, 720), (255, 255, 255))
        base.paste(im.convert("RGB"), (0, 0)); base.save(path, "WEBP")
    print("saved", os.path.basename(path), Image.open(path).size)

def draw(state):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    f.subplots_adjust(left=0.10, right=0.965, top=0.885, bottom=0.10)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK); ax.spines[s].set_linewidth(1.8)
    ax.tick_params(colors=INK, labelsize=13, width=1.4)
    ax.grid(True, color=FAINT, linewidth=0.8); ax.set_axisbelow(True)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_xlabel("bill length (mm)", fontsize=15, color=INK, fontweight="bold")
    ax.set_ylabel("body mass (g)", fontsize=15, color=INK, fontweight="bold")

    if state == "raw":
        near = int(np.argsort(raw_d)[1]); dist = raw_d[near]
        title = "Raw units: nearest to P1 on 4 features (mass dominates)"
        cap = "metric: raw Euclidean (4 dims)\nnearest: %s   d = 50.27" % NAME[near]
    else:
        near = int(np.argsort(scl_d)[1]); dist = scl_d[near]
        title = "Min-max 0..1 scaled: nearest neighbor changes"
        cap = "metric: min-max 0..1 Euclidean (4 dims)\nnearest: %s   d = 0.296" % NAME[near]
    ax.set_title(title, fontsize=18, color=INK, fontweight="bold", pad=14)

    # faint links P1 -> all others
    for i in range(1, len(P)):
        ax.plot([VX[0], VX[i]], [VY[0], VY[i]], color=FAINT, linewidth=1.3, zorder=1)
    # highlighted nearest link
    ax.add_patch(FancyArrowPatch((VX[0], VY[0]), (VX[near], VY[near]),
                 arrowstyle="-", color=ORANGE, linewidth=4.0, zorder=4))

    # points
    for i in range(len(P)):
        if i == 0:
            ax.scatter(VX[i], VY[i], s=260, c=PRIMARY, edgecolors=INK, linewidths=1.6, zorder=5)
        elif i == near:
            ax.scatter(VX[i], VY[i], s=200, c=ORANGE, edgecolors=INK, linewidths=1.5, zorder=5)
        else:
            ax.scatter(VX[i], VY[i], s=140, c="#ffffff", edgecolors=INK, linewidths=1.5, zorder=5)
    # per-point name labels with hand-tuned offsets (avoid central-cluster collisions)
    OFF = {"P1": (-17, 11), "P2": (15, 9), "P3": (2, -21), "P5": (0, -21),
           "P6": (13, -15), "P7": (-17, -13), "P8": (0, -22), "P9": (0, 16), "P10": (13, 12)}
    for i, nm in enumerate(NAME):
        col = PRIMARY if i == 0 else (ORANGE if i == near else INK)
        ax.annotate(nm, (VX[i], VY[i]), textcoords="offset points", xytext=OFF[nm],
                    ha="center", fontsize=13, color=col, fontweight="bold", zorder=6)

    # distance tag placed in an empty region with a short leader to the nearest point
    dlabel = "d=50.27" if state == "raw" else "d=0.296"
    tag_xy = (36.4, 4150)
    ax.annotate(dlabel, xy=(VX[near], VY[near]), xytext=tag_xy,
                fontsize=16, color=ORANGE, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="square,pad=0.3", fc="#ffffff", ec=ORANGE, lw=1.8),
                arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1.6), zorder=7)

    ax.text(0.015, 0.965, cap, transform=ax.transAxes, ha="left", va="top",
            fontsize=13.5, color=INK, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.4", fc="#ffffff", ec=INK, lw=1.4))
    ax.text(0.995, 0.02, "real 9-row snapshot", transform=ax.transAxes, ha="right",
            va="bottom", fontsize=11, color=MUTED, style="italic")
    save_exact(f, os.path.join(OUT, ("raw-units" if state == "raw" else "scaled") + ".webp"))

draw("raw")
draw("scaled")
