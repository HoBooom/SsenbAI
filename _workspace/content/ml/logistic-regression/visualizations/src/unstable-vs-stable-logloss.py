import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from matplotlib.patches import Rectangle, FancyArrowPatch
from PIL import Image

VID = "unstable-vs-stable-logloss"

def node(ax, cx, cy, w, h, text, edge, fill, fs=18, tcol=INK):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=fill,
                           edgecolor=edge, linewidth=2.4, joinstyle="miter", zorder=3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=tcol,
            fontweight="bold", zorder=4)

def down_arrow(ax, cx, y0, y1, col=MUTED, label=None):
    ax.add_patch(FancyArrowPatch((cx, y0), (cx, y1), arrowstyle="-|>",
                                 mutation_scale=20, color=col, lw=2.2, zorder=2))
    if label:
        ax.text(cx + 0.28, (y0 + y1) / 2, label, ha="left", va="center",
                fontsize=13, color=col)

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2); ax.axis("off")

    LX, RX = 3.0, 9.6
    w, h = 4.2, 0.78

    ax.text(6.4, 6.95, L("같은 수식, 다른 수치 안정성",
                         "Same math, different numerical safety"),
            ha="center", va="center", fontsize=20, color=INK, fontweight="bold")

    # ---- LEFT: naive sigmoid then log ----
    ax.text(LX, 6.35, L("소박한 방식:  sigmoid 먼저, 그다음 log",
                        "naive:  sigmoid, then log"), ha="center", va="center",
            fontsize=16, color=INK, fontweight="bold")
    node(ax, LX, 5.75, w, h, r"$z = 1000$", INK, CANVAS)
    down_arrow(ax, LX, 5.36, 4.94, MUTED, r"$\sigma$")
    node(ax, LX, 4.55, w, h, r"$p = \sigma(z) \to 1.0$", MUTED, CANVAS, tcol=MUTED)
    down_arrow(ax, LX, 4.16, 3.74, MUTED, r"$-\ln(1-p)$")
    node(ax, LX, 3.35, w, h, r"$-\ln(1 - 1.0) = -\ln 0$", ORANGE, ORANGE_FILL, tcol=INK)
    down_arrow(ax, LX, 2.96, 2.54, ORANGE)
    node(ax, LX, 2.15, w, h, L("오버플로  →  inf", "OVERFLOW  ->  inf"),
         ORANGE, ORANGE_FILL, tcol=ORANGE)

    # ---- RIGHT: stable logaddexp ----
    ax.text(RX, 6.35, L("안정 방식:  logaddexp$(0,z) - y\\,z$",
                        "stable:  logaddexp$(0,z) - y\\,z$"), ha="center", va="center",
            fontsize=16, color=INK, fontweight="bold")
    node(ax, RX, 5.75, w, h, r"$z = 1000$", INK, CANVAS)
    down_arrow(ax, RX, 5.36, 4.94, PRIMARY)
    node(ax, RX, 4.55, w, h, r"$\mathrm{logaddexp}(0,z) - y\,z$", PRIMARY, PRIMARY_FILL)
    down_arrow(ax, RX, 4.16, 3.74, PRIMARY)
    node(ax, RX, 3.35, w, h, L("$\\ln 0$을 만들지 않음", "never forms  $\\ln 0$"),
         PRIMARY, PRIMARY_FILL)
    down_arrow(ax, RX, 2.96, 2.54, PRIMARY)
    node(ax, RX, 2.15, w, h, L("유한한 손실", "FINITE loss"), PRIMARY, PRIMARY_FILL, tcol=PRIMARY)

    # ---- table ----
    rows = [
        (r"$-1000$", "1", "-ln 0 = inf", "1000.000"),
        (r"$0$",     "1", "0.693",       "0.693"),
        (r"$1000$",  "0", "-ln 0 = inf", "1000.000"),
    ]
    cols_x = [1.55, 3.6, 6.6, 10.2]
    headers = ["z", "y", L("소박한 방식", "naive"), L("안정 방식", "stable")]
    top = 1.55
    rh = 0.34
    # header row
    for hx, hd in zip(cols_x, headers):
        ax.text(hx, top, hd, ha="center", va="center", fontsize=15,
                color=MUTED, fontweight="bold")
    ax.plot([1.0, 11.6], [top - 0.22, top - 0.22], color=INK, lw=1.6)
    for r, (zc, yc, nc, sc) in enumerate(rows):
        yy = top - 0.22 - rh * (r + 0.6)
        ax.text(cols_x[0], yy, zc, ha="center", va="center", fontsize=15, color=INK)
        ax.text(cols_x[1], yy, yc, ha="center", va="center", fontsize=15, color=INK)
        ncol = ORANGE if "inf" in nc else INK
        ax.text(cols_x[2], yy, nc, ha="center", va="center", fontsize=15,
                color=ncol, fontweight="bold" if "inf" in nc else "normal")
        ax.text(cols_x[3], yy, sc, ha="center", va="center", fontsize=15,
                color=PRIMARY, fontweight="bold")

    ax.text(6.4, 0.16, L("안정 경로는 극단적인 logit에서도 유한한 손실을 돌려줍니다.",
                         "The stable path returns finite loss even for extreme logits."),
            ha="center", va="center", fontsize=14, color=MUTED, fontstyle="italic")

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720), Image.open(p_out).size
    print(f"{p_out}  {Image.open(p_out).size}")

render("paths")
