"""detection-iou [frames, 3 states] — one ground-truth box (solid) vs 3 prediction candidates (dashed).
IoU is COMPUTED in python (not guessed) and labelled with the exact rounded value.
GT = [200,150,500,450]  (w300,h300, area 90000). Class matches; only the box differs.
English labels only, no Hangul in frame. Deterministic. 1280x720 webp per state.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "frames", "detection-iou")

OX, OY = 100, 78
GT = [200, 150, 500, 450]
CANDS = {
    "candidate-a": [220, 170, 520, 470],
    "candidate-b": [300, 250, 560, 520],
    "candidate-c": [380, 300, 640, 560],
}


def area(b): return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def inter_box(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    if x2 <= x1 or y2 <= y1:
        return None
    return [x1, y1, x2, y2]


def iou(a, b):
    ib = inter_box(a, b)
    i = area(ib) if ib else 0
    u = area(a) + area(b) - i
    return i, u, (i / u if u else 0.0)


def cx(px): return OX + px
def cy(py): return OY + py


def canvas():
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), W, H, facecolor=CANVAS, edgecolor="none", zorder=0))
    return f, ax


def save(f, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    f.savefig(p, format="webp", dpi=100); plt.close(f)
    print("saved", p, "->", name)


def rect(ax, b, edge, lw=3.2, dashed=False, fill=None, alpha=1.0, z=4):
    ax.add_patch(Rectangle((cx(b[0]), cy(b[1])), b[2] - b[0], b[3] - b[1],
                          facecolor=fill if fill else "none", edgecolor=edge, linewidth=lw,
                          linestyle=(0, (7, 5)) if dashed else "solid", zorder=z, alpha=alpha,
                          joinstyle="miter"))


def make(state):
    b = CANDS[state]
    i, u, val = iou(GT, b)
    val_r = round(val, 2)
    f, ax = canvas()
    # image field
    ax.add_patch(Rectangle((cx(0), cy(0)), 700, 620, facecolor="#f7f8fa", edgecolor=INK,
                          linewidth=2.6, zorder=1, joinstyle="miter"))
    ax.text(cx(8), cy(18), "image field (schematic, pixel coords)", fontsize=13, color=MUTED,
            ha="left", va="center", zorder=6, style="italic")
    # union tint (light), then intersection (strong)
    rect(ax, GT, ORANGE, lw=3.2, fill=ORANGE_FILL, alpha=0.35, z=2)
    rect(ax, b, PRIMARY, lw=3.2, dashed=True, fill=PRIMARY_FILL, alpha=0.30, z=2)
    ib = inter_box(GT, b)
    if ib:
        rect(ax, ib, "#1f7a33", lw=2.4, fill="#bfe6c6", alpha=0.85, z=3)
    # redraw outlines on top
    rect(ax, GT, ORANGE, lw=3.4, z=5)
    rect(ax, b, PRIMARY, lw=3.4, dashed=True, z=5)
    ax.text(cx(GT[0]) + 6, cy(GT[1]) + 18, "GT (apple)", fontsize=14, color=ORANGE,
            fontweight="bold", ha="left", va="center", zorder=6)
    ax.text(cx(b[2]) - 6, cy(b[3]) - 12, "pred (apple)", fontsize=14, color=PRIMARY,
            fontweight="bold", ha="right", va="center", zorder=6)

    # inset panel
    px0, py0, px1, py1 = 838, 78, 1244, 698
    ax.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0, facecolor="#ffffff", edgecolor=INK,
                          linewidth=2.4, zorder=5, joinstyle="miter"))
    ax.add_patch(Rectangle((px0, py0), px1 - px0, 58, facecolor=PRIMARY_FILL, edgecolor=INK,
                          linewidth=2.4, zorder=6, joinstyle="miter"))
    ax.text((px0 + px1) / 2, py0 + 29, "IoU = intersection / union", fontsize=17, color=INK,
            fontweight="bold", ha="center", va="center", zorder=7)

    # legend swatches
    ax.add_patch(Rectangle((px0 + 26, py0 + 84), 34, 26, facecolor="none", edgecolor=ORANGE,
                          linewidth=3.0, zorder=7, joinstyle="miter"))
    ax.text(px0 + 74, py0 + 97, "ground truth", fontsize=15, color=INK, ha="left", va="center", zorder=7)
    ax.add_patch(Rectangle((px0 + 26, py0 + 124), 34, 26, facecolor="none", edgecolor=PRIMARY,
                          linewidth=3.0, linestyle=(0, (5, 4)), zorder=7, joinstyle="miter"))
    ax.text(px0 + 74, py0 + 137, "prediction (dashed)", fontsize=15, color=INK, ha="left", va="center", zorder=7)
    ax.add_patch(Rectangle((px0 + 26, py0 + 164), 34, 26, facecolor="#bfe6c6", edgecolor="#1f7a33",
                          linewidth=2.4, zorder=7, joinstyle="miter"))
    ax.text(px0 + 74, py0 + 177, "intersection", fontsize=15, color=INK, ha="left", va="center", zorder=7)

    rows = [
        ("intersection area", "%d px" % i),
        ("union area", "%d px" % u),
        ("area(GT)", "%d px" % area(GT)),
        ("area(pred)", "%d px" % area(b)),
    ]
    yy = py0 + 232
    for k, v in rows:
        ax.text(px0 + 26, yy, k, fontsize=16, color=MUTED, ha="left", va="center", zorder=7)
        ax.text(px1 - 26, yy, v, fontsize=16, color=INK, fontweight="bold", ha="right", va="center", zorder=7)
        yy += 44

    # big IoU value + threshold verdict
    ax.add_patch(Rectangle((px0 + 26, py0 + 420), px1 - px0 - 52, 96, facecolor="#f2f5fa",
                          edgecolor=PRIMARY, linewidth=2.6, zorder=7, joinstyle="miter"))
    ax.text(px0 + 46, py0 + 468, "IoU =", fontsize=24, color=INK, fontweight="bold",
            ha="left", va="center", zorder=8)
    ax.text(px1 - 46, py0 + 468, "%.2f" % val_r, fontsize=40, color=PRIMARY, fontweight="bold",
            ha="right", va="center", zorder=8)
    thr = 0.5
    verdict = "MATCH  (>= 0.50)" if val >= thr else "MISS  (< 0.50)"
    vcol = "#1f7a33" if val >= thr else ORANGE
    ax.text((px0 + px1) / 2, py0 + 546, "threshold 0.50  ->  " + verdict, fontsize=15,
            color=vcol, fontweight="bold", ha="center", va="center", zorder=8)
    ax.text((px0 + px1) / 2, py0 + 578, "class matches; box mismatch lowers IoU", fontsize=12,
            color=MUTED, ha="center", va="center", zorder=8, style="italic")
    save(f, os.path.basename("%s.webp" % state))


if __name__ == "__main__":
    for s in ["candidate-a", "candidate-b", "candidate-c"]:
        make(s)
