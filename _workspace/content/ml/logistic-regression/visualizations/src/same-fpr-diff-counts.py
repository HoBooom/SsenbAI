import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle

VID = "same-fpr-diff-counts"

TP = 20
FPR = 0.10

# state -> negatives population
STATES = {
    "pop-small": {"neg": 50,   "fp": 5},
    "pop-large": {"neg": 5000, "fp": 500},
}

def render(state):
    d = STATES[state]
    neg = d["neg"]; fp = d["fp"]
    precision = TP / (TP + fp)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)

    ax.text(6.4, 6.85, L("같은 FPR = 0.10, 완전히 다른 검토 부담",
                         "Same FPR = 0.10, very different review burden"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(6.4, 6.32, L("모집단의 음성 수: %s",
                         "negatives in population: %s") % f"{neg:,}",
            ha="center", va="center", fontsize=18, color=MUTED, fontweight="bold")

    # ---- false-positive region ----
    ax.text(3.0, 5.55, L("거짓 양성  (0.10 x %s)",
                         "false positives  (0.10 x %s)") % f"{neg:,}",
            ha="center", va="center", fontsize=17, color=INK, fontweight="bold")

    if state == "pop-small":
        # draw 5 individual cards
        cw, ch, gap = 0.75, 1.0, 0.35
        total_w = fp * cw + (fp - 1) * gap
        x0 = 3.0 - total_w / 2
        for i in range(fp):
            x = x0 + i * (cw + gap)
            ax.add_patch(Rectangle((x, 3.3), cw, ch, facecolor=ORANGE_FILL,
                                   edgecolor=ORANGE, linewidth=2.2, zorder=3, joinstyle="miter"))
        ax.text(3.0, 2.85, L("검토할 건 %d개", "%d cards to review") % fp,
                ha="center", va="center",
                fontsize=22, color=ORANGE, fontweight="bold")
    else:
        # dense block representing 500; grid of small cells + count label
        cols, rows = 25, 20     # 25 x 20 = 500 cells
        cell = 0.135
        gx = 3.0 - cols * cell / 2
        gy_top = 4.6
        for r in range(rows):
            for c in range(cols):
                x = gx + c * cell
                y = gy_top - (r + 1) * cell
                ax.add_patch(Rectangle((x, y), cell*0.82, cell*0.82,
                                       facecolor=ORANGE_FILL, edgecolor=ORANGE,
                                       linewidth=0.5, zorder=3))
        ax.text(3.0, 1.55, L("검토할 건 %d개", "%d cards to review") % fp,
                ha="center", va="center",
                fontsize=30, color=ORANGE, fontweight="bold")

    # ---- precision panel (right) ----
    px = 9.6
    ax.text(px, 5.05, L("참 양성 (고정)", "true positives (fixed)"),
            ha="center", va="center",
            fontsize=16, color=MUTED)
    ax.text(px, 4.5, "TP = %d" % TP, ha="center", va="center",
            fontsize=24, color=PRIMARY, fontweight="bold")

    ax.text(px, 3.55, L("정밀도 = TP / (TP + FP)", "precision = TP / (TP + FP)"),
            ha="center", va="center",
            fontsize=16, color=INK)
    ax.text(px, 2.95, "= %d / (%d + %d)" % (TP, TP, fp), ha="center", va="center",
            fontsize=18, color=INK)
    ax.text(px, 2.15, "%.3f" % precision if precision < 0.1 else "%.2f" % precision,
            ha="center", va="center", fontsize=40, color=PRIMARY, fontweight="bold")
    ax.text(px, 1.5, L("정밀도", "precision"), ha="center", va="center",
            fontsize=15, color=MUTED)

    ax.text(6.4, 0.35,
            L("비율은 같아도 거짓 양성 절대 건수 — 그리고 정밀도 — 는 크게 흔들립니다.",
              "Identical rate, but absolute false positives -- and precision -- swing hugely."),
            ha="center", va="center", fontsize=16, color=INK)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for s in ["pop-small", "pop-large"]:
    render(s)
