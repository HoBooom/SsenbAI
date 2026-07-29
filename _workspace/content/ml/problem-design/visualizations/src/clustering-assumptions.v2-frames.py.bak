"""S5 viz #2 — clustering-assumptions (frames: distance-kmeans, density-dbscan, k-compare).
Same schematic cloud (identical to viz #1), 3 grouping assumptions -> different boundaries.
distance-kmeans : KMeans k=3 (standardized), centroids marked.
density-dbscan  : DBSCAN eps=0.9, low-density points marked as outlier candidates.
k-compare       : same cloud at k in {2,3,4} small multiples.
NO Korean inside frame. Deterministic. 1280x720 each.
"""
import sys, os
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import *
from PIL import Image
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN

GREEN = "#1a7f5a"; PURPLE = "#7c3aed"
CLR = [PRIMARY, ORANGE, GREEN, PURPLE]
OUT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/frames/clustering-assumptions"
os.makedirs(OUT, exist_ok=True)

def make_cloud():
    rng = np.random.default_rng(7)
    ax_ = rng.normal(39.0, 1.8, 15); ay = rng.normal(18.4, 1.0, 15)
    bx = rng.normal(47.5, 2.2, 15);  by = rng.normal(15.0, 0.8, 15)
    cx = rng.normal(49.0, 1.8, 15);  cy = rng.normal(18.4, 0.9, 15)
    X = np.column_stack([np.concatenate([ax_, bx, cx]),
                         np.concatenate([ay, by, cy])])
    return X

X = make_cloud()
Xs = StandardScaler().fit_transform(X)
XLIM = (30, 57); YLIM = (12.5, 22)

def save_exact(f, path):
    f.savefig(path, format="webp", dpi=100, facecolor=CANVAS)
    plt.close(f)
    im = Image.open(path)
    if im.size != (1280, 720):
        base = Image.new("RGB", (1280, 720), (255, 255, 255))
        base.paste(im.convert("RGB"), (0, 0)); base.save(path, "WEBP")
    print("saved", os.path.basename(path), Image.open(path).size)

def style(ax, small=False):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK); ax.spines[s].set_linewidth(1.6)
    ax.tick_params(colors=INK, labelsize=10 if small else 13, width=1.2)
    ax.grid(True, color=FAINT, linewidth=0.8); ax.set_axisbelow(True)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)

# ---- distance-kmeans ----
f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
f.subplots_adjust(left=0.085, right=0.975, top=0.885, bottom=0.10)
style(ax)
km = KMeans(n_clusters=3, random_state=0, n_init=10).fit(Xs)
for k in range(3):
    m = km.labels_ == k
    ax.scatter(X[m, 0], X[m, 1], s=95, c=CLR[k], edgecolors=INK, linewidths=1.0, zorder=3)
cent = StandardScaler().fit(X).inverse_transform(km.cluster_centers_)
ax.scatter(cent[:, 0], cent[:, 1], s=360, marker="X", c=INK, edgecolors="#ffffff",
           linewidths=1.6, zorder=5, label="centroid")
ax.set_title("KMeans k=3 (standardized): round groups by centroid distance",
             fontsize=17, color=INK, fontweight="bold", pad=14)
ax.set_xlabel("bill length (mm)", fontsize=14, color=INK, fontweight="bold")
ax.set_ylabel("bill depth (mm)", fontsize=14, color=INK, fontweight="bold")
leg = ax.legend(loc="upper left", fontsize=12, frameon=True, edgecolor=INK, facecolor="#fff")
leg.get_frame().set_linewidth(1.3)
ax.text(0.995, 0.02, "schematic (synthetic)", transform=ax.transAxes, ha="right",
        va="bottom", fontsize=11, color=MUTED, style="italic")
save_exact(f, os.path.join(OUT, "distance-kmeans.webp"))

# ---- density-dbscan ----
f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
f.subplots_adjust(left=0.085, right=0.975, top=0.885, bottom=0.10)
style(ax)
db = DBSCAN(eps=0.6, min_samples=6).fit(Xs)
lab = db.labels_
uniq = [c for c in sorted(set(lab)) if c != -1]
for i, c in enumerate(uniq):
    m = lab == c
    ax.scatter(X[m, 0], X[m, 1], s=95, c=CLR[i % len(CLR)], edgecolors=INK,
               linewidths=1.0, zorder=3, label="cluster %d" % (i + 1))
mn = lab == -1
ax.scatter(X[mn, 0], X[mn, 1], s=150, marker="x", c=INK, linewidths=2.4, zorder=4,
           label="outlier candidate")
ax.set_title("DBSCAN eps=0.6: density groups + low-density outliers",
             fontsize=17, color=INK, fontweight="bold", pad=14)
ax.set_xlabel("bill length (mm)", fontsize=14, color=INK, fontweight="bold")
ax.set_ylabel("bill depth (mm)", fontsize=14, color=INK, fontweight="bold")
leg = ax.legend(loc="upper left", fontsize=12, frameon=True, edgecolor=INK, facecolor="#fff")
leg.get_frame().set_linewidth(1.3)
ax.text(0.995, 0.02, "schematic (synthetic)", transform=ax.transAxes, ha="right",
        va="bottom", fontsize=11, color=MUTED, style="italic")
print("dbscan n_outliers =", int(mn.sum()), "n_clusters =", len(uniq))
save_exact(f, os.path.join(OUT, "density-dbscan.webp"))

# ---- k-compare (small multiples k=2,3,4) ----
f, axes = plt.subplots(1, 3, figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
f.subplots_adjust(left=0.055, right=0.985, top=0.80, bottom=0.10, wspace=0.22)
f.suptitle("Same cloud, different k in {2, 3, 4}  ->  different boundaries",
           fontsize=19, color=INK, fontweight="bold", y=0.955)
for ax, kk in zip(axes, [2, 3, 4]):
    ax.set_facecolor(CANVAS); style(ax, small=True)
    km = KMeans(n_clusters=kk, random_state=0, n_init=10).fit(Xs)
    for k in range(kk):
        m = km.labels_ == k
        ax.scatter(X[m, 0], X[m, 1], s=48, c=CLR[k], edgecolors=INK, linewidths=0.7, zorder=3)
    ax.set_title("k = %d" % kk, fontsize=16, color=INK, fontweight="bold", pad=8)
    ax.set_xlabel("bill length", fontsize=11, color=INK)
axes[0].set_ylabel("bill depth", fontsize=11, color=INK)
f.text(0.985, 0.02, "schematic (synthetic)", ha="right", va="bottom",
       fontsize=11, color=MUTED, style="italic")
save_exact(f, os.path.join(OUT, "k-compare.webp"))
