import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np
from sklearn.metrics import roc_auc_score, brier_score_loss

VID = "same-rank-diff-prob-scale"

# Eight cases in a FIXED rank order (worst -> best), index 0 = worst, 7 = best.
# Truth aligns with rank: worst four are negatives, best four are positives.
Y_TRUE = np.array([0, 0, 0, 0, 1, 1, 1, 1])
N = 8

# Same rank order in both models; only the probability positions differ.
PROBS = {
    "model-a": np.linspace(0.55, 0.75, N),     # compressed near 0.5..0.75
    "model-b": np.linspace(0.90, 0.999, N),    # spread up toward 1.0
}
TITLES = {
    "model-a": L("모델 A  —  확률이 0.55 .. 0.75로 압축됨",
                 "Model A  -  probabilities compressed to 0.55 .. 0.75"),
    "model-b": L("모델 B  —  확률이 0.90 .. 0.999로 퍼짐",
                 "Model B  -  probabilities spread to 0.90 .. 0.999"),
}

# plot geometry (axis-fraction coords)
XL, XR = 0.18, 0.90        # probability axis 0..1 maps here
YB, YT = 0.24, 0.71        # rows: rank 0 (worst) at bottom, rank 7 (best) at top

def prob_x(p):
    return XL + (XR - XL) * p

def row_y(i):
    return YB + (YT - YB) * (i / (N - 1))

def render(state):
    p = PROBS[state]
    auc = roc_auc_score(Y_TRUE, p)
    brier = brier_score_loss(Y_TRUE, p)
    # accuracy at the rank-optimal threshold (perfect rank -> 1.00 for both models)
    sp = np.sort(p)
    thr = (sp[3] + sp[4]) / 2.0
    acc = float(np.mean((p >= thr).astype(int) == Y_TRUE))

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.5, 0.955, L("같은 순위, 다른 확률 척도", "Same ranking, different probability scale"),
            ha="center", va="center", fontsize=23, color=INK, fontweight="bold")
    ax.text(0.5, 0.908, TITLES[state], ha="center", va="center",
            fontsize=16, color=MUTED)

    # metric summary: one clean centered line above the rows
    seg = [("AUC = %.2f" % auc, INK, 0.25), ("acc = %.2f" % acc, INK, 0.50),
           ("Brier = %.3f" % brier, PRIMARY, 0.76)]
    for txt, col, xp in seg:
        ax.text(xp, 0.845, txt, ha="center", va="center",
                fontsize=21, color=col, fontweight="bold")
    ax.text(0.5, 0.80,
            L("순위가 같으면 AUC와 정확도는 동일하고, 확률 척도가 다르면 Brier가 달라집니다",
              "same rank -> identical AUC & accuracy;  probability scale -> Brier differs"),
            ha="center", va="center", fontsize=13.5, color=MUTED)

    # probability axis baseline + ticks
    axis_y = 0.165
    ax.plot([XL, XR], [axis_y, axis_y], color=INK, lw=2.2, zorder=2)
    for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
        tx = prob_x(t)
        ax.plot([tx, tx], [axis_y - 0.014, axis_y + 0.014], color=MUTED, lw=1.8, zorder=2)
        ax.text(tx, axis_y - 0.045, f"{t:.2f}", ha="center", va="top",
                fontsize=14, color=MUTED)
    ax.text((XL + XR) / 2, axis_y - 0.085, L("예측 확률", "predicted probability"),
            ha="center", va="top", fontsize=16, color=INK)

    # rank-optimal decision threshold guide (splits negatives / positives)
    txT = prob_x(thr)
    ax.plot([txT, txT], [axis_y, YT + 0.02], color=MUTED, lw=1.6,
            ls=(0, (4, 4)), zorder=1)
    ax.text(txT, YT + 0.035, L("결정\nthreshold", "decision\nthreshold"), ha="center", va="bottom",
            fontsize=12, color=MUTED, linespacing=0.95)

    # occupied-range band (shows compression vs spread)
    lo, hi = prob_x(p.min()), prob_x(p.max())
    ax.add_patch(plt.Rectangle((lo, YB - 0.03), hi - lo, (YT - YB) + 0.06,
                 facecolor=PRIMARY_FILL, edgecolor="none", zorder=0))

    for i in range(N):
        y = row_y(i)
        # rank label + truth marker on the left
        sign = "+" if Y_TRUE[i] == 1 else "-"
        ax.text(0.055, y, L("순위 %d", "rank %d") % (i + 1), ha="left", va="center",
                fontsize=15, color=INK, fontweight="bold")
        ax.text(0.145, y, f"y={Y_TRUE[i]}({sign})", ha="left", va="center",
                fontsize=13, color=MUTED)
        # connector from label area to marker
        mx = prob_x(p[i])
        ax.plot([XL, mx], [y, y], color=FAINT, lw=1.4, zorder=1)
        # drop line to axis
        ax.plot([mx, mx], [axis_y, y], color=FAINT, lw=1.2, ls=(0, (2, 3)), zorder=1)
        ax.scatter([mx], [y], s=230, color=PRIMARY, edgecolors=INK,
                   linewidths=2, zorder=4)
        ax.text(mx, y + 0.028, f"{p[i]:.3f}", ha="center", va="bottom",
                fontsize=13, color=PRIMARY, fontweight="bold")

    ax.text(0.5, 0.035,
            L("변별력(순위 순서)과 보정(확률 척도)은 서로 독립입니다.",
              "Discrimination (rank order) and calibration (probability scale) are independent."),
            ha="center", va="center", fontsize=15, color=INK)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

for s in ["model-a", "model-b"]:
    render(s)
