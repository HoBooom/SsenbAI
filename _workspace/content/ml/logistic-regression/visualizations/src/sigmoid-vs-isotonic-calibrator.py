import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression

VID = "sigmoid-vs-isotonic-calibrator"

# Fixed calibration points -- deterministic, no randomness.
SCORES = np.linspace(-3, 3, 20)
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))
# label = 1 where a base sigmoid PLUS a small fixed ripple crosses 0.5.
# The ripple flips a few mid-range points so a calibrator has real structure to fit.
RIPPLE = 0.35 * np.sin(4.0 * SCORES)
LABELS = (sigmoid(SCORES) + RIPPLE >= 0.5).astype(int)

# --- fit both calibrators: raw score -> probability -----------------------
platt = LogisticRegression()
platt.fit(SCORES.reshape(-1, 1), LABELS)

iso = IsotonicRegression(out_of_bounds="clip")
iso.fit(SCORES, LABELS)

GRID = np.linspace(-3, 3, 400)
CURVES = {
    "sigmoid":  platt.predict_proba(GRID.reshape(-1, 1))[:, 1],
    "isotonic": iso.predict(GRID),
}
TITLES = {
    "sigmoid":  L("Sigmoid (Platt) fit  —  부드러운 logistic 매핑",
                  "Sigmoid (Platt) fit  -  smooth logistic mapping"),
    "isotonic": L("Isotonic fit  —  단조 계단 매핑",
                  "Isotonic fit  -  monotone step mapping"),
}
NOTES = {
    "sigmoid":  L("S자 곡선 하나: 파라미터 두 개로 안정적이지만 모양이 고정되어 있습니다.",
                  "One S-shaped curve: two parameters, robust but assumes a fixed shape."),
    "isotonic": L("자유로운 단조 계단: 유연하지만 작은 calibration 집합에서는 과적합할 수 있습니다.",
                  "Free monotone steps: flexible, but can overfit small calibration sets."),
}

# plot frame in axis-fraction coords, with a manual data->frac transform
PX0, PX1 = 0.14, 0.90       # x pixels for score -3..3
PY0, PY1 = 0.16, 0.80       # y pixels for prob 0..1

def sx(s):
    return PX0 + (PX1 - PX0) * (s + 3) / 6.0
def sy(p):
    return PY0 + (PY1 - PY0) * p

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.5, 0.955, L("원 점수를 확률로 보정하기", "Calibrating raw scores into probabilities"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(0.5, 0.905, TITLES[state], ha="center", va="center",
            fontsize=16, color=MUTED)

    # axes frame
    ax.plot([PX0, PX1], [PY0, PY0], color=INK, lw=2.0, zorder=2)
    ax.plot([PX0, PX0], [PY0, PY1], color=INK, lw=2.0, zorder=2)
    for s in [-3, -2, -1, 0, 1, 2, 3]:
        ax.plot([sx(s), sx(s)], [PY0 - 0.012, PY0], color=MUTED, lw=1.6)
        ax.text(sx(s), PY0 - 0.035, f"{s}", ha="center", va="top",
                fontsize=14, color=MUTED)
    for pp in [0.0, 0.5, 1.0]:
        ax.plot([PX0 - 0.012, PX0], [sy(pp), sy(pp)], color=MUTED, lw=1.6)
        ax.text(PX0 - 0.02, sy(pp), f"{pp:.1f}", ha="right", va="center",
                fontsize=14, color=MUTED)
    ax.text((PX0 + PX1) / 2, PY0 - 0.075, L("원 점수", "raw score"), ha="center", va="top",
            fontsize=16, color=INK)
    ax.text(PX0 - 0.075, (PY0 + PY1) / 2, L("보정된 확률", "calibrated probability"),
            ha="center", va="center", fontsize=16, color=INK, rotation=90)
    # p = 0.5 guide
    ax.plot([PX0, PX1], [sy(0.5), sy(0.5)], color=FAINT, lw=1.4,
            ls=(0, (4, 4)), zorder=1)

    # calibration points (the data the calibrator is fit on)
    px = [sx(s) for s in SCORES]
    py = [sy(l) for l in LABELS]
    ax.scatter(px, py, s=120, color=CANVAS, edgecolors=MUTED, linewidths=2,
               zorder=3, label=L("calibration 점", "calibration points"))
    ax.text(sx(-2.7), sy(0.0) - 0.055, L("결과 y = 0", "outcome y = 0"), ha="left", va="top",
            fontsize=12.5, color=MUTED)
    ax.text(sx(-2.7), sy(1.0) + 0.03, L("결과 y = 1", "outcome y = 1"), ha="left", va="bottom",
            fontsize=12.5, color=MUTED)

    # fitted mapping in PRIMARY
    cx = [sx(s) for s in GRID]
    cy = [sy(p) for p in CURVES[state]]
    if state == "isotonic":
        ax.plot(cx, cy, color=PRIMARY, lw=3.2, zorder=4, drawstyle="steps-post")
    else:
        ax.plot(cx, cy, color=PRIMARY, lw=3.2, zorder=4)
    ax.text(sx(1.9), sy(0.82), L("적합된 매핑", "fitted mapping"), ha="left", va="center",
            fontsize=15, color=PRIMARY, fontweight="bold")

    ax.text(0.5, 0.055, NOTES[state], ha="center", va="center",
            fontsize=15, color=INK)
    ax.text(0.5, 0.02,
            L("보정은 순위를 바꾸지 않고 점수를 확률로 다시 대응시킵니다. "
              "유연하다고 항상 더 좋은 것은 아닙니다.",
              "Calibration remaps score->probability without changing rank; "
              "flexible is not always better."),
            ha="center", va="center", fontsize=13, color=MUTED)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720)
    print(str(p_out), Image.open(p_out).size)

print("labels:", LABELS.tolist())
for s in ["sigmoid", "isotonic"]:
    render(s)
