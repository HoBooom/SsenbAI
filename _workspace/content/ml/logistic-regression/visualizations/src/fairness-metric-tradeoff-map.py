import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Circle
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "fairness-metric-tradeoff-map"

fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
# xlim 0..16, ylim 0..9 -> square pixel units (80px each) so circles stay round
ax.set_xlim(0, 16); ax.set_ylim(0, 9)
ax.text(8, 8.5, L("공정성 지표 충돌 지도", "Fairness metric trade-off map"),
        ha="center", va="center", fontsize=19, color=INK, fontweight="bold")

# three overlapping circles
R = 1.9
c_top = (8.0, 5.6)
c_left = (6.6, 3.9)
c_right = (9.4, 3.9)
for (cx, cy) in (c_top, c_left, c_right):
    ax.add_patch(Circle((cx, cy), R, facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                        linewidth=2.4, alpha=0.55, zorder=2))
ax.text(c_top[0], c_top[1]+0.9, L("선정 비율\n동등", "selection\nparity"), ha="center", va="center",
        fontsize=15, color=INK, fontweight="bold", zorder=4)
ax.text(c_left[0]-0.7, c_left[1]-0.7, L("오류율\n균형", "error-rate\nbalance"), ha="center", va="center",
        fontsize=15, color=INK, fontweight="bold", zorder=4)
ax.text(c_right[0]+0.7, c_right[1]-0.7, L("보정", "calibration"), ha="center", va="center",
        fontsize=15, color=INK, fontweight="bold", zorder=4)

# rights / harms cards around
CARDS = [
    (2.4, 6.6, L("권리:\n동등한 대우", "right:\nequal treatment")),
    (2.4, 2.6, L("피해:\n부당한 거절", "harm:\nfalse denial")),
    (13.6, 6.6, L("권리:\n설명", "right:\nexplanation")),
    (13.6, 2.6, L("피해:\n피드백 고리", "harm:\nfeedback loop")),
]
for cx, cy, txt in CARDS:
    w, h = 3.2, 1.2
    ax.add_patch(Rectangle((cx-w/2, cy-h/2), w, h, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.0, joinstyle="miter", zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=13.5, color=INK,
            fontweight="bold", zorder=4)
    ax.plot([cx + (w/2 if cx < 8 else -w/2), 8], [cy, 4.6], color=FAINT, lw=1.2,
            zorder=1)

ax.text(8, 0.7, L("이들은 서로 충돌할 수 있어 한꺼번에 다 맞출 수 없습니다  —  지표 선택은 용도를 두고 하는 숙고입니다",
                  "these can conflict and may not all be equal at once  -  metric choice is a use-purpose deliberation"),
        ha="center", va="center", fontsize=13.5, color=INK, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.5", facecolor="#ffffff", edgecolor=INK, linewidth=1.8))

p = OUT/"frames"/VID/"map.webp"; p.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
from PIL import Image
assert Image.open(p).size == (1280, 720), Image.open(p).size
print(str(p), Image.open(p).size)
