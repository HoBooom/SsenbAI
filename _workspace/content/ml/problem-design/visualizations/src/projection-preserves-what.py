"""S5 viz #4 — projection-preserves-what (frames: pca, tsne, tsne-seeds).  SCHEMATIC.
Same 3 latent groups, different 2D projections preserve different things.
pca        : variance axes; groups elongated, global geometry kept (neighbors k=10).
tsne       : round islands, local neighbors preserved but global gaps not to scale.
tsne-seeds : seed 7/42/99 small multiples -> islands rotate/space differently.
NO Korean inside frame. Deterministic (fixed seeds). 1280x720 each.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import *
from PIL import Image

GREEN = "#1a7f5a"
CLR = [PRIMARY, ORANGE, GREEN]
OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/projection-preserves-what"
os.makedirs(OUT, exist_ok=True)

def save_exact(f, path):
    f.savefig(path, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    im = Image.open(path)
    if im.size != (1280, 720):
        base = Image.new("RGB", (1280, 720), (255, 255, 255))
        base.paste(im.convert("RGB"), (0, 0)); base.save(path, "WEBP")
    print("saved", os.path.basename(path), Image.open(path).size)

def blob(rng, cx, cy, sx, sy, n=22, rot=0.0):
    x = rng.normal(0, sx, n); y = rng.normal(0, sy, n)
    c, s = np.cos(rot), np.sin(rot)
    return np.column_stack([cx + c * x - s * y, cy + s * x + c * y])

def clean(ax, title, sub=None, lim=None, small=False):
    ax.set_facecolor(CANVAS)
    for s in ["top", "right", "left", "bottom"]:
        ax.spines[s].set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    if lim:
        ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3])
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=15 if small else 19, color=INK, fontweight="bold",
                 pad=8 if small else 14)
    # subtle projected axes cross at origin box
    if sub:
        ax.set_xlabel(sub, fontsize=12, color=MUTED)

# ---- pca : elongated, groups keep relative global layout ----
f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
f.subplots_adjust(left=0.05, right=0.97, top=0.86, bottom=0.08)
rng = np.random.default_rng(7)
g1 = blob(rng, -3.0, 0.6, 1.9, 0.7, rot=0.15)
g2 = blob(rng, 1.2, 1.4, 1.9, 0.7, rot=0.15)
g3 = blob(rng, 4.6, -1.6, 1.9, 0.7, rot=0.15)
for g, c in zip([g1, g2, g3], CLR):
    ax.scatter(g[:, 0], g[:, 1], s=95, c=c, edgecolors=INK, linewidths=1.0, zorder=3)
clean(ax, "PCA (standardized): variance axes, global layout kept", lim=(-6.5, 8.5, -5.2, 5.2))
ax.set_xlabel("PC1 (max variance)", fontsize=13, color=MUTED)
ax.annotate("PC2", (-6.0, 4.4), fontsize=13, color=MUTED)
ax.text(0.5, -0.045, "linear projection  |  neighbor overlap k=10 preserved  |  distances meaningful",
        transform=ax.transAxes, ha="center", va="top", fontsize=13, color=INK, fontweight="bold")
ax.text(0.995, 0.02, "schematic", transform=ax.transAxes, ha="right", va="bottom",
        fontsize=11, color=MUTED, style="italic")
save_exact(f, os.path.join(OUT, "pca.webp"))

# ---- tsne : round islands, big gaps not to scale ----
f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
f.subplots_adjust(left=0.05, right=0.97, top=0.86, bottom=0.08)
rng = np.random.default_rng(42)
i1 = blob(rng, -4.5, 1.5, 0.85, 0.85)
i2 = blob(rng, 3.8, 2.2, 0.85, 0.85)
i3 = blob(rng, 0.2, -3.2, 0.85, 0.85)
for g, c in zip([i1, i2, i3], CLR):
    ax.scatter(g[:, 0], g[:, 1], s=95, c=c, edgecolors=INK, linewidths=1.0, zorder=3)
clean(ax, "t-SNE perplexity=30: tight local islands", lim=(-8.0, 8.0, -5.6, 5.6))
ax.text(0.5, -0.045, "local neighbors preserved  |  gap sizes NOT to scale  |  don't read global distance",
        transform=ax.transAxes, ha="center", va="top", fontsize=13, color=INK, fontweight="bold")
ax.text(0.995, 0.02, "schematic", transform=ax.transAxes, ha="right", va="bottom",
        fontsize=11, color=MUTED, style="italic")
save_exact(f, os.path.join(OUT, "tsne.webp"))

# ---- tsne-seeds : seed 7/42/99 rotate/space islands differently ----
f, axes = plt.subplots(1, 3, figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
f.subplots_adjust(left=0.03, right=0.985, top=0.78, bottom=0.10, wspace=0.12)
f.suptitle("t-SNE seed sensitivity: same data, islands rotate & re-space",
           fontsize=19, color=INK, fontweight="bold", y=0.95)
seeds = [7, 42, 99]
# each seed: 3 islands placed on a ring at a different global rotation + spacing
configs = [(0.0, 3.6), (2.1, 4.2), (4.0, 3.2)]  # (ring rotation, radius) per seed
for ax, sd, (rot, rad) in zip(axes, seeds, configs):
    rng = np.random.default_rng(sd)
    for k in range(3):
        ang = rot + k * 2 * np.pi / 3
        cx, cy = rad * np.cos(ang), rad * np.sin(ang)
        g = blob(rng, cx, cy, 0.7, 0.7, n=18)
        ax.scatter(g[:, 0], g[:, 1], s=48, c=CLR[k], edgecolors=INK, linewidths=0.7, zorder=3)
    clean(ax, "seed %d" % sd, lim=(-6.0, 6.0, -6.0, 6.0), small=True)
f.text(0.5, 0.03, "island identity stable  |  their positions/rotation are not",
       ha="center", va="bottom", fontsize=13, color=INK, fontweight="bold")
f.text(0.985, 0.015, "schematic", ha="right", va="bottom", fontsize=11, color=MUTED, style="italic")
save_exact(f, os.path.join(OUT, "tsne-seeds.webp"))
