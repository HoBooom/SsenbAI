import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np
from sklearn.metrics import brier_score_loss

VID = "brier-squared-tiles"

Y_TRUE = np.array([1, 0, 1, 0, 1, 0, 1, 0])
PROBS = {
    "model-a": np.array([0.70, 0.30, 0.70, 0.30, 0.70, 0.30, 0.70, 0.30]),
    "model-b": np.array([0.99, 0.01, 0.51, 0.49, 0.51, 0.49, 0.51, 0.49]),
}
TITLES = {
    "model-a": L("모델 A  —  모든 사례가 0.30씩 빗나감",
                 "Model A  -  every case off by 0.30"),
    "model-b": L("모델 B  —  둘은 확신, 여섯은 동전 던지기 근처",
                 "Model B  -  two confident, six near the coin flip"),
}
N = 8

# data-coordinate layout (equal aspect so tiles are true squares)
STEP = 2.0          # horizontal cell width per case
SCALE = 3.2         # |p - y| (max 0.49) -> drawn side length
BASE = 0.0          # tiles sit on this baseline

def render(state):
    p = PROBS[state]
    err = np.abs(p - Y_TRUE)
    sq = err ** 2
    brier = brier_score_loss(Y_TRUE, p)     # real sklearn value
    acc = float(np.mean((p >= 0.5).astype(int) == Y_TRUE))

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_aspect("equal"); ax.axis("off")

    total_w = STEP * N
    x0f, x1f = -0.5, total_w + 0.5
    # center content vertically inside a 12.8:7.2 frame (no bbox crop)
    yc, ytop, ybot = 0.35, 3.15, -2.65
    half = (x1f - x0f) / 2.0 / (12.8 / 7.2)
    ax.set_xlim(x0f, x1f)
    ax.set_ylim(yc - half, yc + half)

    ax.text(total_w / 2, ytop, L("Brier score = 제곱 오차의 평균",
                                 "Brier score = mean of squared errors"),
            ha="center", va="center", fontsize=23, color=INK, fontweight="bold")
    ax.text(total_w / 2, ytop - 0.45, TITLES[state],
            ha="center", va="center", fontsize=16, color=MUTED)

    # baseline
    ax.plot([-0.3, total_w + 0.3], [BASE, BASE], color=FAINT, lw=1.6, zorder=1)

    for i in range(N):
        cx = STEP * i + STEP / 2
        side = err[i] * SCALE
        x0 = cx - side / 2
        # square tile: side = |p - y|, area = squared error
        ax.add_patch(plt.Rectangle((x0, BASE), side, side,
                     facecolor=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=2,
                     joinstyle="miter", zorder=2))
        # squared-error value above the tile
        ax.text(cx, BASE + side + 0.12, f"{sq[i]:.3f}", ha="center", va="bottom",
                fontsize=14, color=PRIMARY, fontweight="bold")
        # side label |p - y|
        if side > 0.25:
            ax.text(cx, BASE + side / 2, f"|{err[i]:.2f}|", ha="center",
                    va="center", fontsize=12, color=INK)
        # per-case y and p below the baseline
        ax.text(cx, BASE - 0.55, f"y={Y_TRUE[i]}", ha="center", va="center",
                fontsize=14, color=INK, fontweight="bold")
        ax.text(cx, BASE - 1.05, f"p={p[i]:.2f}", ha="center", va="center",
                fontsize=13, color=MUTED)

    # summary line under the tiles
    ax.text(total_w / 2, BASE - 1.95,
            L("평균 Brier = %.4f      정확도 @ 0.5 = %.2f",
              "mean Brier = %.4f      accuracy @ 0.5 = %.2f") % (brier, acc),
            ha="center", va="center", fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(total_w / 2, BASE - 2.55,
            L("0.5 기준 판정은 같지만 (정확도 1.00) 확률의 품질은 다릅니다.",
              "Same 0.5 decisions (accuracy 1.00) -- different probability quality."),
            ha="center", va="center", fontsize=15, color=INK)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size, "brier=%.4f" % brier)

for s in ["model-a", "model-b"]:
    render(s)
