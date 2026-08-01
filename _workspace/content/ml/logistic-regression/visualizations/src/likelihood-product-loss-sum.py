import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np
from PIL import Image

VID = "likelihood-product-loss-sum"

def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2); ax.axis("off")

    if state == "base":
        probs = [0.9, 0.6, 0.6, 0.9]
        changed = -1
    else:  # lowered
        probs = [0.9, 0.2, 0.6, 0.9]
        changed = 1

    losses = [-np.log(p) for p in probs]
    product = float(np.prod(probs))
    loss_sum = float(np.sum(losses))
    mean_loss = loss_sum / len(losses)

    centers = [1.4, 3.5, 5.6, 7.7]
    bw, bh = 1.5, 1.05
    prob_y = 5.4
    loss_y = 2.0

    # mathtext($...$)에는 한글 글리프가 없어 두부가 됩니다 — 한국어 쪽은 강조를 mathtext 밖에서 냅니다.
    ax.text(6.4, 6.85, L(r"우도는 '곱',  손실은 $-\ln p$의 '합'입니다",
                         r"Likelihood is a $\it{product}$;  loss is a $\it{sum}$ of $-\ln p$"),
            ha="center", va="center", fontsize=20, color=INK, fontweight="bold")

    # --- probability rail (multiplication) ---
    # rotation_mode 기본값에서는 x=0.35가 회전 상자의 "왼쪽 모서리"가 되어 상자 쪽(0.65)으로
    # 0.32만큼 뻗습니다. 라틴 소문자는 잉크가 그 폭을 안 채워 티가 안 났지만 한글은 em을 꽉
    # 채워 상자 뒤로 잘렸습니다. anchor 모드로 바꿔 x를 라벨의 중심으로 만듭니다(세로 위치 불변).
    ax.text(0.35, prob_y + bh / 2, L("확률", "prob"), ha="center", va="center", fontsize=15,
            color=MUTED, rotation=90, rotation_mode="anchor")
    for i, (cx, pv) in enumerate(zip(centers, probs)):
        flag = (i == changed)
        col = ORANGE if flag else PRIMARY
        fill = ORANGE_FILL if flag else PRIMARY_FILL
        ax.add_patch(Rectangle((cx - bw / 2, prob_y), bw, bh, facecolor=fill,
                               edgecolor=col, linewidth=2.4, joinstyle="miter", zorder=3))
        ax.text(cx, prob_y + bh / 2, f"{pv:.1f}", ha="center", va="center",
                fontsize=24, color=INK, fontweight="bold", zorder=4)
        if i < len(centers) - 1:
            mx = (centers[i] + centers[i + 1]) / 2
            ax.text(mx, prob_y + bh / 2, r"$\times$", ha="center", va="center",
                    fontsize=22, color=INK, fontweight="bold")
    # product result
    ax.text(9.1, prob_y + bh / 2, "=", ha="center", va="center",
            fontsize=24, color=INK, fontweight="bold")
    ax.add_patch(Rectangle((9.6, prob_y - 0.05), 2.9, bh + 0.1, facecolor=CANVAS,
                           edgecolor=INK, linewidth=2.4, joinstyle="miter", zorder=3))
    ax.text(11.05, prob_y + bh / 2 + 0.16, f"{product:.4f}", ha="center", va="center",
            fontsize=26, color=INK, fontweight="bold", zorder=4)
    ax.text(11.05, prob_y - 0.35, L("곱 (우도)", "product (likelihood)"), ha="center", va="center",
            fontsize=13, color=MUTED)

    # --- transform arrows -ln ---
    for cx in centers:
        arr = FancyArrowPatch((cx, prob_y - 0.05), (cx, loss_y + bh + 0.05),
                              arrowstyle="-|>", mutation_scale=18, color=MUTED,
                              lw=2.0, zorder=2)
        ax.add_patch(arr)
    ax.text(centers[0] - 0.62, (prob_y + loss_y + bh) / 2, r"$-\ln$", ha="right",
            va="center", fontsize=16, color=MUTED, fontweight="bold")

    # --- loss rail (sum) ---
    ax.text(0.35, loss_y + bh / 2, L("손실", "loss"), ha="center", va="center", fontsize=15,
            color=MUTED, rotation=90, rotation_mode="anchor")
    for i, (cx, lv) in enumerate(zip(centers, losses)):
        flag = (i == changed)
        col = ORANGE if flag else PRIMARY
        fill = ORANGE_FILL if flag else PRIMARY_FILL
        ax.add_patch(Rectangle((cx - bw / 2, loss_y), bw, bh, facecolor=fill,
                               edgecolor=col, linewidth=2.4, joinstyle="miter", zorder=3))
        ax.text(cx, loss_y + bh / 2, f"{lv:.3f}", ha="center", va="center",
                fontsize=21, color=INK, fontweight="bold", zorder=4)
        if i < len(centers) - 1:
            mx = (centers[i] + centers[i + 1]) / 2
            ax.text(mx, loss_y + bh / 2, "+", ha="center", va="center",
                    fontsize=22, color=INK, fontweight="bold")
    ax.text(9.1, loss_y + bh / 2, "=", ha="center", va="center",
            fontsize=24, color=INK, fontweight="bold")
    ax.add_patch(Rectangle((9.6, loss_y - 0.05), 2.9, bh + 0.1, facecolor=CANVAS,
                           edgecolor=INK, linewidth=2.4, joinstyle="miter", zorder=3))
    ax.text(11.05, loss_y + bh / 2 + 0.16, f"{loss_sum:.3f}", ha="center", va="center",
            fontsize=26, color=INK, fontweight="bold", zorder=4)
    ax.text(11.05, loss_y - 0.35, L("합   (평균 %.3f)", "sum   (mean %.3f)") % mean_loss, ha="center",
            va="center", fontsize=13, color=MUTED)

    # caption: opposite directions
    if state == "base":
        cap = L("기준선: 자신 있게 맞힌 확률 네 개입니다.",
                "Baseline: four confident-correct probabilities.")
    else:
        cap = L("확률 하나를 낮추면 (0.6 → 0.2) 곱은 줄지만 "
                "손실의 합은 커집니다 — 방향이 반대입니다.",
                "Lowering one probability (0.6 -> 0.2) shrinks the product "
                "but raises the loss sum -- opposite directions.")
    ax.text(6.4, 0.55, cap, ha="center", va="center", fontsize=15, color=MUTED)

    p_out = OUT / "frames" / VID / f"{state}.webp"
    p_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p_out, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p_out).size == (1280, 720), Image.open(p_out).size
    print(f"{p_out}  {Image.open(p_out).size}")

for st in ["base", "lowered"]:
    render(st)
