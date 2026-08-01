import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "slice-dashboard-suppression"

fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
ax.set_xlim(0, 16); ax.set_ylim(0, 9)
ax.text(8, 8.35, L("Slice 대시보드 : 분자·분모를 함께 보이고, 표본이 적은 칸은 가립니다",
                   "Slice dashboard : show numerators/denominators, suppress tiny cells"),
        ha="center", va="center", fontsize=18, color=INK, fontweight="bold")

# main table
cols = [L("집단", "group"), "n", "TPR", "FPR"]
rows = [
    ("Group-A", "6", "0.667  (4/6)", "0.333  (2/6)"),
    ("Group-B", "6", "0.333  (2/6)", "0.333  (2/6)"),
]
x0 = 1.6; tw = 9.0
colw = [2.6, 1.4, 2.6, 2.4]
xstarts = [x0]
for w in colw[:-1]:
    xstarts.append(xstarts[-1] + w)
top = 6.6; rh = 1.1
# header
ax.add_patch(Rectangle((x0, top), tw, rh, facecolor=INK, edgecolor=INK,
                       linewidth=2.0, joinstyle="miter", zorder=2))
for c, xs, w in zip(cols, xstarts, colw):
    ax.text(xs+w/2, top+rh/2, c, ha="center", va="center", fontsize=15,
            color="#ffffff", fontweight="bold", zorder=3)
# rows
for r, (g, n, tpr, fpr) in enumerate(rows):
    ry = top - (r+1)*rh
    fill = "#ffffff" if r % 2 == 0 else "#f4f5f7"
    ax.add_patch(Rectangle((x0, ry), tw, rh, facecolor=fill, edgecolor=INK,
                           linewidth=1.6, joinstyle="miter", zorder=2))
    for val, xs, w in zip((g, n, tpr, fpr), xstarts, colw):
        ax.text(xs+w/2, ry+rh/2, val, ha="center", va="center", fontsize=15,
                color=INK, fontweight="bold", zorder=3)

# intersection / cross-slice cell (suppressed)
ix, iy, iw, ih = 11.4, 4.4, 3.6, 2.0
ax.add_patch(Rectangle((ix, iy), iw, ih, facecolor=ORANGE_FILL, edgecolor=ORANGE,
                       linewidth=2.4, joinstyle="miter", zorder=2))
ax.text(ix+iw/2, iy+ih-0.35, L("교차 slice", "cross-slice"), ha="center", va="center", fontsize=14,
        color=INK, fontweight="bold", zorder=3)
ax.text(ix+iw/2, iy+ih-0.90, L("A $\\cap$ 청년층", "A $\\cap$ young"),
        ha="center", va="center", fontsize=14,
        color=INK, fontweight="bold", zorder=3)
ax.text(ix+iw/2, iy+0.72, L("n = 3  <  최소 10", "n = 3  <  min 10"),
        ha="center", va="center", fontsize=14,
        color=ORANGE, fontweight="bold", zorder=3)
ax.text(ix+iw/2, iy+0.30, L("증거 부족", "insufficient evidence"),
        ha="center", va="center", fontsize=13,
        color=ORANGE, fontweight="bold", zorder=3)

# caption
ax.text(8, 1.1, L("지표 차이는 렌즈일 뿐, 공정성 인증서가 아닙니다",
                  "metric differences are a lens, not a fairness certificate"),
        ha="center", va="center", fontsize=15, color=INK, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.5", facecolor="#ffffff", edgecolor=INK, linewidth=1.8))

p = OUT/"frames"/VID/"dashboard.webp"; p.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
from PIL import Image
assert Image.open(p).size == (1280, 720), Image.open(p).size
print(str(p), Image.open(p).size)
