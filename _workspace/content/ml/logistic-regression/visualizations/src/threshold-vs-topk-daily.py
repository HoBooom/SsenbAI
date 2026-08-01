import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
import numpy as np

VID = "threshold-vs-topk-daily"

# Three fixed daily risk-score distributions (~12 each), deterministic.
DAYS = [
    (L("A일 — 낮은 위험", "Day A -- low risk"), np.array(
        [0.05, 0.10, 0.12, 0.18, 0.20, 0.22, 0.28, 0.30, 0.35, 0.40, 0.45, 0.55])),
    (L("B일 — 중간", "Day B -- medium"),   np.array(
        [0.15, 0.25, 0.30, 0.38, 0.42, 0.48, 0.52, 0.55, 0.60, 0.65, 0.70, 0.78])),
    (L("C일 — 높은 위험", "Day C -- high risk"), np.array(
        [0.30, 0.40, 0.48, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95])),
]
THRESH = 0.50
K = 4

def select(scores, state):
    order = np.argsort(-scores)                 # high -> low
    n = len(scores)
    sel = np.zeros(n, dtype=bool)
    cutoff = None
    if state == "threshold":
        sel = scores >= THRESH
        cutoff = THRESH
    elif state == "topk":
        top = order[:K]
        sel[top] = True
        cutoff = scores[order[K - 1]]           # k-th highest score
    elif state == "mixed":
        above = np.where(scores >= THRESH)[0]
        if len(above) <= K:
            sel[above] = True
        else:
            # cap: take the top-K among those above threshold
            above_sorted = above[np.argsort(-scores[above])]
            sel[above_sorted[:K]] = True
        cutoff = THRESH
    return sel, cutoff

TITLE = {
    "threshold": L("고정 threshold t = 0.50: 매일 같은 선 → 처리량이 달라집니다",
                   "Fixed threshold t = 0.50: same line every day -> workload varies"),
    "topk":      L("매일 고정 top-4: 처리량은 같고 → 위험 기준선이 달라집니다",
                   "Fixed top-4 every day: same workload -> risk cutoff varies"),
    "mixed":     L("threshold t = 0.50에 top-4 상한: 처리량은 묶이고 위험 하한은 유지됩니다",
                   "Threshold t = 0.50 capped at top-4: bounded workload, floored by risk"),
}

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)

    centers = [1.0, 3.0, 5.0]
    half_w = 0.72
    ax.set_xlim(0.0, 6.0); ax.set_ylim(-0.18, 1.36)

    # global threshold line spanning all days (threshold + mixed)
    if state in ("threshold", "mixed"):
        ax.plot([0.15, 5.85], [THRESH, THRESH], color=ORANGE, lw=2.4,
                ls=(0, (6, 4)), zorder=3)
        ax.text(5.9, THRESH, "t=0.50", ha="left", va="center",
                fontsize=15, fontweight="bold", color=ORANGE)

    for cx, (label, scores) in zip(centers, DAYS):
        sel, cutoff = select(scores, state)
        order = np.argsort(scores)          # ascending -> diagonal rising layout
        # spread points horizontally within the column for readability
        offs = np.linspace(-half_w * 0.72, half_w * 0.72, len(scores))
        xpos = {idx: cx + offs[rank] for rank, idx in enumerate(order)}

        # per-day top-k cutoff segment (topk state)
        if state == "topk":
            ax.plot([cx - half_w, cx + half_w], [cutoff, cutoff], color=ORANGE,
                    lw=2.4, ls=(0, (6, 4)), zorder=3)
            ax.text(cx - half_w, cutoff + 0.025,
                    L(f"기준={cutoff:.2f}", f"cut={cutoff:.2f}"), ha="left",
                    va="bottom", fontsize=14, fontweight="bold", color=ORANGE)

        for idx in range(len(scores)):
            x = xpos[idx]; y = scores[idx]
            if sel[idx]:
                ax.scatter([x], [y], s=150, color=PRIMARY, edgecolors=INK,
                           linewidths=2.0, zorder=5)
            else:
                ax.scatter([x], [y], s=130, facecolor="white", edgecolors=MUTED,
                           linewidths=2.0, zorder=4)

        n_sel = int(np.sum(sel))
        # column base label + selected count (key number, big bold)
        ax.text(cx, 1.28, label, ha="center", va="center", fontsize=16,
                fontweight="bold", color=INK)
        ax.text(cx, -0.055, L(f"선정: {n_sel}", f"selected: {n_sel}"),
                ha="center", va="center",
                fontsize=24, fontweight="bold", color=PRIMARY)
        if state == "topk":
            ax.text(cx, -0.135, L("(고정 k = 4)", "(fixed k = 4)"),
                    ha="center", va="center",
                    fontsize=14, color=MUTED)
        elif state == "mixed":
            ax.text(cx, -0.135, L("min(t 이상 건수, 4)", "min(above t, 4)"),
                    ha="center", va="center",
                    fontsize=14, color=MUTED)
        else:
            ax.text(cx, -0.135, L("건수 = t 이상 개수", "count = # above t"),
                    ha="center", va="center",
                    fontsize=14, color=MUTED)

    # legend for filled vs open
    ax.scatter([], [], s=150, color=PRIMARY, edgecolors=INK, linewidths=2.0,
               label=L("선정 (행동 대상)", "selected (act on it)"))
    ax.scatter([], [], s=130, facecolor="white", edgecolors=MUTED, linewidths=2.0,
               label=L("미선정", "not selected"))
    ax.legend(loc="upper left", bbox_to_anchor=(0.01, 0.80), fontsize=14,
              frameon=False)

    ax.set_ylabel(L("위험 점수", "risk score"), fontsize=17, color=INK)
    ax.set_yticks(np.arange(0.0, 1.01, 0.2))
    ax.tick_params(axis="y", labelsize=14, colors=INK)
    ax.set_xticks([])
    for sp in ["top", "right", "bottom"]:
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(MUTED)
    ax.set_title(TITLE[state], fontsize=20, fontweight="bold", color=INK, pad=14)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for st in ["threshold", "topk", "mixed"]:
    render(st)
