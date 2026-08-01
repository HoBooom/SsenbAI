import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "adult-pipeline-dag"

def box(ax, cx, cy, w, h, text, active=False, fs=14):
    face = PRIMARY_FILL if active else "#ffffff"
    edge = PRIMARY if active else INK
    ax.add_patch(Rectangle((cx-w/2, cy-h/2), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.2, joinstyle="miter", zorder=3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold", zorder=4)
    return (cx, cy, w, h)

def arrow(ax, a, b, color=INK):
    ax0, ay0, aw, ah = a; bx0, by0, bw, bh = b
    # exit from right or appropriate side; simple center-to-center trimmed
    dx = bx0 - ax0; dy = by0 - ay0
    if abs(dx) >= abs(dy):
        sx = ax0 + (aw/2)*(1 if dx>0 else -1); sy = ay0
        ex = bx0 - (bw/2)*(1 if dx>0 else -1); ey = by0
    else:
        sx = ax0; sy = ay0 + (ah/2)*(1 if dy>0 else -1)
        ex = bx0; ey = by0 - (bh/2)*(1 if dy>0 else -1)
    ax.add_patch(FancyArrowPatch((sx, sy), (ex, ey), arrowstyle="-|>",
                 mutation_scale=18, color=color, lw=2.0, zorder=2,
                 shrinkA=0, shrinkB=0))

fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
ax.set_xlim(0, 16); ax.set_ylim(0, 9)
ax.text(8, 8.55, L("Adult pipeline : 버전 관리되는 하나의 pipeline, train 분할에서만 fit",
                   "Adult pipeline : one versioned pipeline, fit on the training split only"),
        ha="center", va="center", fontsize=18, color=INK, fontweight="bold")

schema = box(ax, 2.0, 6.4, 2.4, 1.0, L("schema\n점검", "schema\ncheck"))
split  = box(ax, 5.0, 6.4, 2.0, 1.0, L("분할", "split"))
# numeric branch (upper)
imp = box(ax, 8.0, 7.2, 2.4, 0.9, L("결측 대치", "impute"), fs=14)
scl = box(ax, 10.9, 7.2, 2.6, 0.9, L("표준화\nscaling", "standard\nscale"), fs=14)
# categorical branch (lower)
mflag = box(ax, 8.0, 5.1, 2.4, 0.9, L("결측\n표시", "missing\nflag"), fs=14)
ohe = box(ax, 11.2, 5.1, 3.2, 0.9, "one-hot\nhandle_unknown=ignore", fs=11.5)
# merge
merge = box(ax, 13.6, 6.4, 1.7, 1.0, L("병합", "merge"))
lr = box(ax, 13.6, 3.7, 2.6, 1.0, "Logistic\nRegression", active=True, fs=14)
prob = box(ax, 13.6, 1.7, 2.8, 1.0, L("확률\n[:,1]", "probability\n[:,1]"), active=True, fs=14)

arrow(ax, schema, split)
arrow(ax, split, imp)
arrow(ax, split, mflag)
arrow(ax, imp, scl)
arrow(ax, mflag, ohe)
arrow(ax, scl, merge)
arrow(ax, ohe, merge)
arrow(ax, merge, lr)
arrow(ax, lr, prob)

# branch labels
ax.text(8.0, 7.95, L("수치형 갈래", "numeric branch"), ha="center", va="center", fontsize=13,
        color=MUTED, fontweight="bold")
ax.text(8.0, 4.25, L("범주형 갈래", "categorical branch"), ha="center", va="center", fontsize=13,
        color=MUTED, fontweight="bold")

ax.text(4.5, 2.4, L("전처리는 pipeline 안에서\ntrain 분할에서만 fit 됩니다",
                    "preprocessing is fit INSIDE the pipeline\non the training split only"),
        ha="left", va="center", fontsize=14, color=INK, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.5", facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=1.8))

p = OUT/"frames"/VID/"dag.webp"; p.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
from PIL import Image
assert Image.open(p).size == (1280, 720), Image.open(p).size
print(str(p), Image.open(p).size)
