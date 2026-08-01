import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle, Circle

VID = "class-weight-loss-mass"

N_NEG, N_POS = 8, 2

# state -> weights
STATES = {
    "unweighted": {"wneg": 1.0,   "wpos": 1.0,
                   "label": L("가중 없음  (전부 w = 1)", "unweighted  (w = 1 for all)")},
    "balanced":   {"wneg": 0.625, "wpos": 2.5,
                   "label": L("balanced  (class_weight='balanced')",
                              "balanced  (class_weight='balanced')")},
    "custom":     {"wneg": 1.0,   "wpos": 3.0,
                   "label": L("사용자 지정  (pos 가중치 = 3.0)", "custom  (pos weight = 3.0)")},
}

def render(state):
    d = STATES[state]
    wneg, wpos = d["wneg"], d["wpos"]
    neg_mass = wneg * N_NEG
    pos_mass = wpos * N_POS
    ratio = pos_mass / neg_mass   # pos/neg loss-mass ratio

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)

    ax.text(6.4, 6.8, L("class_weight는 목적 손실 질량을 바꿉니다",
                        "Class weight changes objective loss mass"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(6.4, 6.32, d["label"], ha="center", va="center",
            fontsize=17, color=MUTED)

    # two class columns
    NEG_CX, POS_CX = 3.6, 9.2
    MARK_Y = 2.55          # marker row baseline (bottom region)
    BAR_BOT = 3.35         # loss-mass bar bottom (above markers)
    MAX_MASS = 8.0
    BAR_MAXH = 1.8
    def bar_h(mass): return BAR_MAXH * mass / MAX_MASS

    for cx, n, w, mass, face, edge, name in [
        (NEG_CX, N_NEG, wneg, neg_mass, FAINT, INK, L("음성", "negative")),
        (POS_CX, N_POS, wpos, pos_mass, ORANGE_FILL, ORANGE, L("양성", "positive")),
    ]:
        # loss-mass bar (above the markers)
        h = bar_h(mass)
        bw = 2.4
        ax.add_patch(Rectangle((cx - bw/2, BAR_BOT), bw, h, facecolor=face,
                               edgecolor=edge, linewidth=2.2, zorder=3, joinstyle="miter"))
        ax.text(cx, BAR_BOT + h + 0.3, "%s" % (("%.3f" % mass).rstrip("0").rstrip(".")),
                ha="center", va="center", fontsize=30, color=edge, fontweight="bold")
        ax.text(cx, BAR_BOT + h + 0.72, L("손실 질량", "loss mass"), ha="center", va="center",
                fontsize=15, color=MUTED)

        # sample markers in a row
        span = 4.2
        xs = [cx - span/2 + span*(i+0.5)/n for i in range(n)]
        for x in xs:
            ax.add_patch(Circle((x, MARK_Y), 0.24, facecolor=face,
                                edgecolor=edge, linewidth=2.0, zorder=3))
        ax.text(cx, MARK_Y - 0.62, L("%s 표본: %d", "%s samples: %d") % (name, n),
                ha="center", va="center", fontsize=17, color=INK, fontweight="bold")
        ax.text(cx, MARK_Y - 1.1, L("가중치 = %s", "weight = %s") % (("%.3f" % w).rstrip("0").rstrip(".")),
                ha="center", va="center", fontsize=17, color=edge, fontweight="bold")

    # ratio callout (middle column, between the two bars)
    ax.text(6.4, 5.1, L("pos / neg\n질량 비", "pos / neg\nmass ratio"), ha="center", va="center",
            fontsize=15, color=MUTED)
    ax.text(6.4, 4.2, "%.2f" % ratio, ha="center", va="center",
            fontsize=30, color=PRIMARY, fontweight="bold")

    ax.text(6.4, 0.5,
            L("가중치는 각 클래스의 목적 질량을 조절할 뿐, 양성 표본 수는 그대로입니다.",
              "Weight scales each class's objective mass -- the count of positive samples is unchanged."),
            ha="center", va="center", fontsize=16, color=INK)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for s in ["unweighted", "balanced", "custom"]:
    render(s)
