import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "evidence-board-candidates"

fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
ax.set_xlim(0, 16); ax.set_ylim(0, 9)
ax.text(8, 8.4, L("증거 보드 : 모델·calibrator·threshold·비용표를 함께 승인합니다",
                  "Evidence board : model, calibrator, threshold, cost table approved together"),
        ha="center", va="center", fontsize=18, color=INK, fontweight="bold")

# candidate cards (left)
def card(cx, cy, w, h, title, active):
    face = PRIMARY_FILL if active else "#ffffff"
    edge = PRIMARY if active else INK
    ax.add_patch(Rectangle((cx-w/2, cy-h/2), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.4, joinstyle="miter", zorder=3))
    ax.text(cx, cy, title, ha="center", va="center", fontsize=15, color=INK,
            fontweight="bold", zorder=4)
    return (cx, cy, w, h)

c1 = card(2.6, 6.0, 3.0, 1.2, L("기준선\n/ dummy", "baseline\n/ dummy"), False)
c2 = card(2.6, 3.2, 3.0, 1.2, "logistic\nregression", True)
ax.text(2.6, 7.2, L("후보 모델", "candidate models"), ha="center", va="center", fontsize=13,
        color=MUTED, fontweight="bold")

# evidence panels (right)
PANELS = [
    (10.5, 7.2, L("보정(calibration)\n(로그 손실, Brier, 신뢰도)",
                  "calibration\n(log-loss, Brier, reliability)")),
    (10.5, 5.4, L("threshold\n(confusion, 정밀도/재현율, 비용)",
                  "threshold\n(confusion, precision/recall, cost)")),
    (10.5, 3.6, L("slice\n(시간, 결측, 집단)", "slice\n(time, missing, group)")),
    (10.5, 1.8, L("비용 & capacity", "cost & capacity")),
]
panel_boxes = []
for px, py, txt in PANELS:
    w, h = 5.6, 1.35
    ax.add_patch(Rectangle((px-w/2, py-h/2), w, h, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.0, joinstyle="miter", zorder=3))
    ax.text(px, py, txt, ha="center", va="center", fontsize=13.5, color=INK,
            fontweight="bold", zorder=4)
    panel_boxes.append((px-w/2, py))

# link lines from candidates to each panel
for cx, cy, w, h in (c1, c2):
    for (plx, py) in panel_boxes:
        ax.plot([cx+w/2, plx], [cy, py], color=MUTED, lw=1.3, zorder=1, alpha=0.7)

# note
ax.text(8, 0.55, L("로그 손실이 가장 낮은 모델이 모든 제약을 만족하지는 않습니다",
                   "lowest log-loss model may not satisfy every constraint"),
        ha="center", va="center", fontsize=14, color=INK, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.5", facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=1.8))

p = OUT/"frames"/VID/"board.webp"; p.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
from PIL import Image
assert Image.open(p).size == (1280, 720), Image.open(p).size
print(str(p), Image.open(p).size)
