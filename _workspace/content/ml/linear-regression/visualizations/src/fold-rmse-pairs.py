"""4.4 V5 fold-rmse-pairs. Per-fold RMSE for linear vs quadratic age model, connected
by fold, means on the right. States emphasise each model. Numbers are the fixed 4-fold
outputs: linear [25.58,14.655,23.5,11.849] mean 18.896 ; quad [24.319,12.882,25.059,11.028]
mean 18.322. Fold 3 (index 2) is worse for the quadratic."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

OUT = out_dir_for("fold-rmse-pairs")
LIN = [25.58, 14.655, 23.5, 11.849]
QUAD = [24.319, 12.882, 25.059, 11.028]
LIN_MEAN, QUAD_MEAN = 18.896, 18.322
FOLDS = [1, 2, 3, 4]


def render(sid):
    fig, ax = new_fig()
    hl = sid
    for f, (lv, qv) in enumerate(zip(LIN, QUAD)):
        x = f + 1
        ax.plot([x, x], [lv, qv], color=FAINT, linewidth=2.0, zorder=1)
    la = 1.0 if hl == "linear" else 0.4
    qa = 1.0 if hl == "quadratic" else 0.4
    ax.plot(FOLDS, LIN, color=PRIMARY, linewidth=2.6 if hl == "linear" else 1.4,
            marker="o", markersize=12, linestyle="-", alpha=la, label="linear_age", zorder=4)
    ax.plot(FOLDS, QUAD, color=ORANGE, linewidth=2.6 if hl == "quadratic" else 1.4,
            marker="s", markersize=12, linestyle="--", alpha=qa, label="quadratic_age", zorder=4)
    # highlight fold 3 where quad is worse
    ax.annotate(L("fold 3 : 2차 모델이 더 나쁩니다", "fold 3 : quadratic is worse"), (3, QUAD[2]),
                textcoords="offset points", xytext=(-40, 22), fontsize=13,
                color=ORANGE, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
    # means on the right
    ax.scatter([5], [LIN_MEAN], color=PRIMARY, marker="o", s=150, zorder=5)
    ax.scatter([5], [QUAD_MEAN], color=ORANGE, marker="s", s=150, zorder=5)
    ax.annotate(L("평균 %.3f", "mean %.3f") % LIN_MEAN, (5, LIN_MEAN), textcoords="offset points",
                xytext=(10, 6), fontsize=13, color=PRIMARY, fontweight="bold")
    ax.annotate(L("평균 %.3f", "mean %.3f") % QUAD_MEAN, (5, QUAD_MEAN), textcoords="offset points",
                xytext=(10, -14), fontsize=13, color=ORANGE, fontweight="bold")
    ax.axvline(4.55, color=FAINT, linewidth=1.2, linestyle=":")
    ax.text(0.5, 0.955, L("fold별 RMSE : 평균 차이(0.574)가 fold 간 변동보다 작습니다",
                          "per-fold RMSE : mean gap (0.574) is smaller than fold-to-fold swings"),
            transform=ax.transAxes, ha="center", fontsize=18, color=INK, fontweight="bold")
    ax.set_xlim(0.6, 5.8); ax.set_ylim(8, 28)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_xticklabels(["fold 1", "fold 2", "fold 3", "fold 4", L("평균", "mean")])
    ax.set_ylabel("RMSE (MPa)", fontsize=16, color=INK)
    ax.tick_params(labelsize=13, colors=INK)
    ax.legend(loc="lower left", fontsize=14, frameon=True)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid in ("linear", "quadratic"):
    render(sid)
