import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
import numpy as np
from PIL import Image

VID = "correct-prob-loss-curve"
YCAP = 5.0

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    p = np.linspace(0.0015, 0.9985, 3000)
    if state == "y-one":
        loss = -np.log(p)
        title = L(r"$y=1$:   손실 $=-\ln(p)$   (p = 정답 클래스에 준 확률)",
                  r"$y=1$:   loss $=-\ln(p)$   (p = prob given to the correct class)")
        marks = [(0.01, 4.605, True), (0.1, 2.303, False), (0.5, 0.693, False),
                 (0.9, 0.105, False), (0.99, 0.010, False)]
        note_xy = (0.62, 0.66)
    else:  # y-zero
        loss = -np.log(1.0 - p)
        title = L(r"$y=0$:   손실 $=-\ln(1-p)$   (1-p = 정답 클래스에 준 확률)",
                  r"$y=0$:   loss $=-\ln(1-p)$   (1-p = prob given to the correct class)")
        marks = [(0.01, 0.010, False), (0.1, 0.105, False), (0.5, 0.693, False),
                 (0.9, 2.303, False), (0.99, 4.605, True)]
        note_xy = (0.06, 0.66)

    ax.plot(p, loss, color=PRIMARY, lw=3.0, zorder=3, solid_capstyle="round")

    for p0, l0, flag in marks:
        col = ORANGE if flag else PRIMARY
        ycl = min(l0, YCAP)
        ax.plot([p0, p0], [0, ycl], ls=":", color=FAINT, lw=1.6, zorder=1)
        ax.scatter([p0], [ycl], s=130, color=col, edgecolor=INK, linewidth=1.8, zorder=6)
        dy = 14 if l0 < 4.5 else -2
        va = "bottom" if l0 < 4.5 else "top"
        fs = 22 if flag else 17
        ax.annotate(f"{l0:.3f}", (p0, ycl), textcoords="offset points",
                    xytext=(0, dy), ha="center", va=va, fontsize=fs,
                    fontweight="bold", color=col, zorder=7)

    # flag callout on the exploding mark
    fp = [m for m in marks if m[2]][0]
    ax.annotate(L("정답 클래스 확률이 0에 가까워질수록\n손실이 폭발합니다",
                  "loss explodes as the correct-class\nprobability approaches 0"),
                xy=(fp[0], min(fp[1], YCAP)),
                xytext=(fp[0] + (0.16 if state == "y-one" else -0.16), 4.15),
                ha="left" if state == "y-one" else "right", va="center",
                fontsize=15, color=ORANGE, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2.0))

    ax.text(note_xy[0], note_xy[1],
            L("손실은 모델이 정답 클래스에\n준 확률만 봅니다.",
              "The loss only looks at the\nprobability the model gave\nto the correct class."),
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.5", facecolor=CANVAS, edgecolor=FAINT, linewidth=1.4))

    ax.set_title(title, fontsize=19, color=INK, fontweight="bold", pad=14)
    ax.set_xlabel(L("p  (예측 확률)", "p  (predicted probability)"), fontsize=17, color=INK)
    ax.set_ylabel(L("교차 엔트로피 손실", "cross-entropy loss"), fontsize=17, color=INK)
    ax.set_xlim(0, 1); ax.set_ylim(0, YCAP)
    ax.set_xticks([0.01, 0.1, 0.5, 0.9, 0.99])
    ax.set_xticklabels(["0.01", "0.1", "0.5", "0.9", "0.99"], fontsize=14, color=INK)
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    ax.tick_params(labelsize=13, colors=INK)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK); ax.spines[s].set_linewidth(1.6)
    ax.grid(True, axis="y", color=FAINT, lw=0.8, alpha=0.6)

    fig.tight_layout()
    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720), Image.open(p_out).size
    print(f"{p_out}  {Image.open(p_out).size}")

for st in ["y-one", "y-zero"]:
    render(st)
