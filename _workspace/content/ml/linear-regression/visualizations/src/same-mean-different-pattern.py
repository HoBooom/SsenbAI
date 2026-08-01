"""4.4 V1 same-mean-different-pattern. Three residual-vs-fitted panels, all with mean 0:
random band / U-shape / funnel. States switch the pattern. Deterministic fixed arrays."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT

OUT = out_dir_for("same-mean-different-pattern")
xf = np.linspace(12, 62, 24)
rng = np.random.default_rng(0)
noise = rng.uniform(-1, 1, 24)

def centered(a):
    return a - a.mean()

PATTERNS = {
    "random": (centered(6.5 * noise),
               L("무작위 띠 : 구조가 없습니다 (건강한 형태)", "random band : no structure (healthy)"), PRIMARY),
    "u-shape": (centered(0.03 * (xf - 37) ** 2 + 1.6 * noise),
                L("U자 : 직선이 곡선을 놓쳤습니다", "U-shape : straight line missed a curve"), ORANGE),
    "funnel": (centered((0.16 * (xf - 12) + 1.0) * noise * 2.6),
               L("깔때기 : 오차 폭이 커집니다 (이분산)",
                 "funnel : error width grows (heteroscedastic)"), ORANGE),
}


def render(sid):
    res, note, col = PATTERNS[sid]
    mval = res.mean()
    if abs(mval) < 0.005:
        mval = 0.0
    fig, ax = new_fig()
    ax.axhline(0, color=INK, linewidth=1.8, zorder=2)
    ax.scatter(xf, res, s=150, facecolor="white", edgecolor=col, linewidth=2.4, zorder=4)
    ax.text(0.5, 0.965, note, transform=ax.transAxes, ha="center",
            fontsize=20, color=INK, fontweight="bold")
    ax.text(0.02, 0.05, L("평균 잔차 = %.2f", "mean residual = %.2f") % mval, transform=ax.transAxes,
            fontsize=16, color=INK, fontweight="bold")
    ax.set_xlim(6, 68); ax.set_ylim(-15, 15)
    ax.set_xlabel(L("적합값(예측)", "fitted value (prediction)"), fontsize=17, color=INK)
    ax.set_ylabel(L("잔차  y - yhat", "residual  y - yhat"), fontsize=17, color=INK)
    ax.tick_params(labelsize=13, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid in PATTERNS:
    render(sid)
