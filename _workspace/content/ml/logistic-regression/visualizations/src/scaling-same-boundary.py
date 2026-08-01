import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import FancyArrowPatch
import numpy as np

VID = "scaling-same-boundary"

# fabricated 2-class points in raw units: x = age, y = weekly hours
C0 = np.array([[25, 30], [30, 25], [28, 38], [35, 30], [22, 45]], dtype=float)  # open
C1 = np.array([[50, 45], [45, 55], [55, 50], [48, 40], [52, 58]], dtype=float)  # filled
ALL = np.vstack([C0, C1])
MU = ALL.mean(axis=0)
SD = ALL.std(axis=0)

# raw boundary:  age + hours = 80   (w_raw = (1,1))
W_RAW = np.array([1.0, 1.0])
BLINE_RAW = np.array([[20.0, 60.0], [60.0, 20.0]])  # two endpoints on age+hours=80


def std(pts):
    return (pts - MU) / SD


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    if state == "raw":
        c0, c1, bl = C0, C1, BLINE_RAW
        xlab, ylab = L("age (년)", "age (years)"), L("주당 학습 시간", "study hours / week")
        xlim, ylim = (15, 65), (15, 65)
        # coefficient arrow: w_raw direction, scaled to raw units
        cx = 40.0; cy = 40.0
        wv = W_RAW / np.linalg.norm(W_RAW)
        alen = 9.0
        note = L("원 가중치 $w=(1,\\,1)$  —  화살표는 $45^\\circ$",
                 "raw weights $w=(1,\\,1)$  -  arrow at $45^\\circ$")
    else:  # standardized
        c0, c1, bl = std(C0), std(C1), std(BLINE_RAW)
        xlab, ylab = (L("age (표준화)", "age (standardized)"),
                      L("학습 시간 (표준화)", "study hours (standardized)"))
        xlim, ylim = (-2.4, 2.4), (-2.4, 2.4)
        cx = 0.0; cy = 0.0
        # standardized weights = w_raw * SD (per-axis), direction tilts, length differs
        wv = W_RAW * SD
        wv = wv / np.linalg.norm(wv)
        alen = 1.3
        note = L("표준화 가중치 $\\propto w\\cdot\\sigma_j$  —  화살표가 기울고 길이가 달라집니다",
                 "std weights $\\propto w\\cdot\\sigma_j$  -  arrow tilts, length differs")

    # boundary line
    ax.plot(bl[:, 0], bl[:, 1], color=INK, lw=3.2, zorder=4)

    # points
    ax.scatter(c1[:, 0], c1[:, 1], s=260, facecolor=PRIMARY, edgecolors=INK,
               linewidths=2, zorder=6, label=L("클래스 1", "class 1"))
    ax.scatter(c0[:, 0], c0[:, 1], s=260, facecolor="white", edgecolors=INK,
               linewidths=2, zorder=6, label=L("클래스 0", "class 0"))

    # coefficient arrow (normal to boundary)
    head = (cx + alen * wv[0], cy + alen * wv[1])
    ax.add_patch(FancyArrowPatch((cx, cy), head, arrowstyle="-|>",
                                 mutation_scale=26, lw=3.2, color=PRIMARY, zorder=7))
    ax.annotate("$w$", head, fontsize=23, fontweight="bold", color=PRIMARY,
                ha="left", va="bottom", zorder=8,
                xytext=(6, 6), textcoords="offset points")

    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel(xlab, fontsize=18, color=INK)
    ax.set_ylabel(ylab, fontsize=18, color=INK)
    ax.tick_params(labelsize=14, colors=INK)
    ax.grid(True, color=FAINT, lw=0.9, zorder=0)
    ax.legend(fontsize=15, loc="lower left", framealpha=0.95)

    ax.set_title(L("같은 점, 같은 분할 — scaling은 계수의 크기만 다시 맞춥니다",
                   "Same points, same split - scaling only rescales the coefficients"),
                 fontsize=20, color=INK, fontweight="bold", pad=12)
    ax.text(0.5, 0.965, note, transform=ax.transAxes, ha="center", va="top",
            fontsize=20, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=INK, lw=1.5), zorder=9)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)


for s in ["raw", "standardized"]:
    render(s)
