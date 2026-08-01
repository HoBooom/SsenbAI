import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from matplotlib.patches import Rectangle, FancyArrowPatch
from PIL import Image

VID = "same-error-diff-confidence"

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 12); ax.set_ylim(-2.4, 6.6); ax.axis("off")

    cards = [(0.49, 0.713, False), (0.10, 2.303, False), (0.01, 4.605, True)]
    centers = [2.0, 6.0, 10.0]
    cw = 2.6
    max_loss = 4.605
    bar_top0, bar_top1 = 0.2, 5.0  # loss maps into this vertical band
    def loss_y(l):
        return bar_top0 + (l / max_loss) * (bar_top1 - bar_top0)

    # header
    ax.text(6, 6.25, L("실제 클래스 $y=1$  —  셋 다 \"음성\"으로 예측 ($p<0.5$)",
                       "True class $y=1$  -  all three predicted \"negative\" ($p<0.5$)"),
            ha="center", va="center", fontsize=19, color=INK, fontweight="bold")

    # baseline
    ax.plot([0.6, 11.4], [bar_top0, bar_top0], color=MUTED, lw=1.6, zorder=1)

    for (pv, lv, flag), cx in zip(cards, centers):
        col = ORANGE if flag else PRIMARY
        fill = ORANGE_FILL if flag else PRIMARY_FILL
        # bottom card
        card = Rectangle((cx - cw / 2, -2.2), cw, 1.7, facecolor=CANVAS,
                         edgecolor=col, linewidth=2.4, zorder=3, joinstyle="miter")
        ax.add_patch(card)
        ax.text(cx, -0.85, f"$p = {pv:.2f}$", ha="center", va="center",
                fontsize=23, color=INK, fontweight="bold", zorder=4)
        ax.text(cx, -1.65, L("예측: 음성", "predicted: negative"), ha="center", va="center",
                fontsize=15, color=MUTED, zorder=4)

        # connector card -> baseline
        ax.plot([cx, cx], [-0.5, bar_top0], color=FAINT, lw=1.6, ls=":", zorder=1)

        # loss bar
        bw = 1.5
        top = loss_y(lv)
        bar = Rectangle((cx - bw / 2, bar_top0), bw, top - bar_top0,
                        facecolor=fill, edgecolor=col, linewidth=2.4, zorder=3,
                        joinstyle="miter")
        ax.add_patch(bar)
        ax.text(cx, top + 0.28, f"{lv:.3f}", ha="center", va="bottom",
                fontsize=24, color=col, fontweight="bold", zorder=5)
        ax.text(cx, top + 0.72 if lv > 3 else top + 0.72, "", zorder=5)
        ax.text(cx - bw / 2 - 0.15, (bar_top0 + top) / 2, r"$-\ln p$",
                ha="right", va="center", fontsize=14, color=col, rotation=90, zorder=5)

    # left axis hint for loss band
    ax.text(0.5, 5.15, L("손실", "loss"), ha="left", va="center", fontsize=15, color=MUTED,
            fontstyle="italic")

    ax.text(6, -2.35,
            L("같은 오답이지만, 틀린 답에 대한 확신이 벌점을 몇 배로 키웁니다.",
              "Same wrong call, but confidence in the wrong answer multiplies the penalty."),
            ha="center", va="top", fontsize=15, color=MUTED)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720), Image.open(p_out).size
    print(f"{p_out}  {Image.open(p_out).size}")

render("cards")
