import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from matplotlib.patches import FancyArrowPatch
from PIL import Image

VID = "prob-error-gradient-arrows"

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(-0.08, 1.14); ax.set_ylim(-0.55, 1.05); ax.axis("off")

    y = 1 if state == "y-one" else 0
    target = float(y)

    # number line
    LY = 0.0
    ax.plot([0, 1], [LY, LY], color=INK, lw=2.4, zorder=2, solid_capstyle="round")
    for tx in [0.0, 0.5, 1.0]:
        ax.plot([tx, tx], [LY - 0.03, LY + 0.03], color=INK, lw=2.0, zorder=2)
        if abs(tx - target) < 1e-9:
            continue  # target label occupies this slot
        ax.text(tx, LY - 0.11, f"{tx:.1f}", ha="center", va="top", fontsize=14, color=MUTED)
    ax.text(0.5, LY - 0.28, L("확률  $p$", "probability  $p$"), ha="center", va="top",
            fontsize=17, color=INK)

    # target marker
    ax.scatter([target], [LY], s=260, marker="*", color=INK, zorder=6,
               edgecolor=INK, linewidth=1.0)
    ax.text(target, LY - 0.11, L(f"목표 $y={y}$", f"target $y={y}$"),
            ha="center", va="top", fontsize=14, color=INK, fontweight="bold")

    ps = [0.1, 0.5, 0.9]
    lengths = [abs(pv - target) for pv in ps]
    longest = max(lengths)
    # place the longest arrow on top, shortest at the bottom (by length rank)
    ranked = sorted(ps, key=lambda pv: abs(pv - target), reverse=True)
    tiers = [0.60, 0.42, 0.24]
    levels = {pv: tiers[i] for i, pv in enumerate(ranked)}

    for pv in ps:
        yl = levels[pv]
        grad = pv - y  # gradient of loss wrt logit
        length = abs(pv - target)
        flag = abs(length - longest) < 1e-9
        col = ORANGE if flag else PRIMARY

        # point on the line
        ax.scatter([pv], [LY], s=90, color=col, edgecolor=INK, linewidth=1.4, zorder=5)
        ax.plot([pv, pv], [LY, yl], color=FAINT, lw=1.4, ls=":", zorder=1)

        # correction arrow from p toward target, at raised level
        arr = FancyArrowPatch((pv, yl), (target, yl),
                              arrowstyle="-|>", mutation_scale=22,
                              color=col, lw=3.0, zorder=4,
                              shrinkA=0, shrinkB=0)
        ax.add_patch(arr)
        midx = (pv + target) / 2
        ax.text(midx, yl + 0.045, f"$p-y = {grad:+.1f}$", ha="center", va="bottom",
                fontsize=17 if flag else 15, color=col,
                fontweight="bold" if flag else "normal", zorder=5)
        ax.text(pv, yl - 0.045, f"$p={pv}$", ha="center", va="top",
                fontsize=13, color=MUTED, zorder=5)

    title = (L(r"$y=1$:  gradient $p-y$가 $p$를 1 쪽으로 당깁니다",
               r"$y=1$:  gradient $p-y$ pulls $p$ toward 1")
             if y == 1 else
             L(r"$y=0$:  gradient $p-y$가 $p$를 0 쪽으로 당깁니다",
               r"$y=0$:  gradient $p-y$ pulls $p$ toward 0"))
    ax.text(0.5, 1.0, title, ha="center", va="top", fontsize=19,
            color=INK, fontweight="bold", transform=ax.transAxes)
    ax.text(0.5, 0.905,
            L("화살표 길이 $= |p-y|$: 확신을 갖고 틀릴수록 교정량이 커집니다.",
              "Arrow length $= |p-y|$: the more confidently wrong, the larger the correction."),
            ha="center", va="top", fontsize=15, color=MUTED, transform=ax.transAxes)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720), Image.open(p_out).size
    print(f"{p_out}  {Image.open(p_out).size}")

for st in ["y-one", "y-zero"]:
    render(st)
