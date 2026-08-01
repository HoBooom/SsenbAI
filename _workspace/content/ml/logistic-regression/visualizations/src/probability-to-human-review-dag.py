import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "probability-to-human-review-dag"

def box(ax, cx, cy, w, h, text, active=False, fs=14, edge=INK, face="#ffffff"):
    ax.add_patch(Rectangle((cx-w/2, cy-h/2), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.2, joinstyle="miter", zorder=3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold", zorder=4)
    return (cx, cy, w, h)

def arrow(ax, a, b, color=INK, lw=2.0):
    ax0, ay0, aw, ah = a; bx0, by0, bw, bh = b
    sx = ax0 + aw/2; sy = ay0; ex = bx0 - bw/2; ey = by0
    ax.add_patch(FancyArrowPatch((sx, sy), (ex, ey), arrowstyle="-|>",
                 mutation_scale=18, color=color, lw=lw, zorder=2, shrinkA=0, shrinkB=0))

fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
ax.set_xlim(0, 16); ax.set_ylim(0, 9)
ax.text(8, 8.4, L("확률에서 행동으로 : 모델 확률은 정책·사람·롤백과 별개입니다",
                  "Probability to action : model probability is separate from policy, human, rollback"),
        ha="center", va="center", fontsize=17, color=INK, fontweight="bold")

y = 5.7
n1 = box(ax, 2.0, y, 2.4, 1.0, L("schema\n관문", "schema\ngateway"))
n2 = box(ax, 5.0, y, 2.0, 1.0, L("모델", "model"), active=True, face=PRIMARY_FILL, edge=PRIMARY)
n3 = box(ax, 8.0, y, 2.2, 1.0, "calibrator", active=True, face=PRIMARY_FILL, edge=PRIMARY)
n4 = box(ax, 11.3, y, 2.9, 1.15, L("정책\n(threshold /\ncapacity / 보류)",
                                   "policy\n(threshold /\ncapacity / abstain)"), fs=11)
n5 = box(ax, 14.4, y, 2.3, 1.0, L("사람\n검토", "human\nreview"))
n6 = box(ax, 14.4, 2.9, 2.3, 1.0, L("행동", "action"))

for a, b in [(n1,n2),(n2,n3),(n3,n4),(n4,n5)]:
    arrow(ax, a, b)
# human review -> action (down)
ax.add_patch(FancyArrowPatch((14.4, y-0.5), (14.4, 2.9+0.5), arrowstyle="-|>",
             mutation_scale=18, color=INK, lw=2.0, zorder=2, shrinkA=0, shrinkB=0))

# feedback arrow: action back to schema gateway (monitoring) routed along the bottom
fb = MUTED; fbls = (0,(5,3))
ax.plot([14.4, 14.4], [2.4, 1.1], color=fb, lw=2.0, linestyle=fbls, zorder=1)
ax.plot([14.4, 2.0], [1.1, 1.1], color=fb, lw=2.0, linestyle=fbls, zorder=1)
ax.add_patch(FancyArrowPatch((2.0, 1.1), (2.0, y-0.5), arrowstyle="-|>",
             mutation_scale=18, color=fb, lw=2.0, linestyle=fbls, zorder=1,
             shrinkA=0, shrinkB=0))
ax.text(8.0, 1.1, L("피드백 / 모니터링", "feedback / monitoring"),
        ha="center", va="center", fontsize=13,
        color=MUTED, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.3", facecolor="#ffffff", edgecolor="none"))

# three outcomes near policy / human review
OUT_CARDS = [
    (11.4, 4.0, L("자동 통과", "auto pass"), PRIMARY, PRIMARY_FILL),
    (11.4, 3.1, L("검토", "review"), INK, "#ffffff"),
    (11.4, 2.2, L("보류", "hold"), ORANGE, ORANGE_FILL),
]
ax.text(11.4, 4.7, L("가능한 결과", "possible outcomes"), ha="center", va="center", fontsize=12,
        color=MUTED, fontweight="bold")
for cx, cy, txt, col, fill in OUT_CARDS:
    w, h = 2.6, 0.7
    ax.add_patch(Rectangle((cx-w/2, cy-h/2), w, h, facecolor=fill, edgecolor=col,
                           linewidth=2.0, joinstyle="miter", zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=13, color=col,
            fontweight="bold", zorder=4)

ax.text(4.6, 3.3, L("정상인 모델도 정책이나 포화된 대기열 때문에\n보류될 수 있습니다",
                    "a valid model can still be HELD\nby policy or a saturated queue"),
        ha="center", va="center", fontsize=13.5, color=INK, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.5", facecolor=ORANGE_FILL, edgecolor=ORANGE, linewidth=1.8))

p = OUT/"frames"/VID/"dag.webp"; p.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
from PIL import Image
assert Image.open(p).size == (1280, 720), Image.open(p).size
print(str(p), Image.open(p).size)
