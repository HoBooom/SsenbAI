"""4.4 V4 error-width-by-bucket. Three fitted-value buckets share center 0 but have
different residual spread; each shows MAE and 80% residual width. Single state,
deterministic educational residual arrays (heteroscedasticity)."""
import numpy as np
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, FAINT

OUT = out_dir_for("error-width-by-bucket")
rng = np.random.default_rng(3)
# three buckets, growing spread, mean ~ 0
BUCKETS = [
    (L("낮은 적합값\n(20-35 MPa)", "low fitted\n(20-35 MPa)"), 3.0),
    (L("중간 적합값\n(35-50 MPa)", "mid fitted\n(35-50 MPa)"), 6.5),
    (L("높은 적합값\n(50-70 MPa)", "high fitted\n(50-70 MPa)"), 12.0),
]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("평균선은 같아도 구간마다 오차 폭이 다릅니다",
                "same average line, different error width by bucket"))
    # baseline
    ax.plot([12, 116], [40, 40], color=INK, linewidth=1.6, zorder=2)
    txt(ax, 8, 40, "0", fs=13, color=INK, ha="right")
    centers = [30, 64, 98]
    for (name, spread), cx in zip(BUCKETS, centers):
        res = rng.uniform(-1, 1, 40) * spread
        res = res - res.mean()
        mae = np.abs(res).mean()
        width80 = np.quantile(res, 0.9) - np.quantile(res, 0.1)
        # strip of points scaled (1 MPa = 1.0 unit vertical)
        jitter = rng.uniform(-3.5, 3.5, 40)
        col = PRIMARY if spread < 8 else ORANGE
        fill = PRIMARY_FILL if spread < 8 else "#fce4cf"
        # 80% band box
        half = width80 / 2
        box(ax, cx - 6, 40 - half, 12, width80, face=fill, edge=col, lw=1.4, z=1)
        ax.scatter(cx + jitter, 40 + res, s=26, facecolor="white",
                   edgecolor=col, linewidth=1.2, zorder=4)
        txt(ax, cx, 59, name, fs=15, color=INK, weight="bold")
        txt(ax, cx, 12, "MAE %.2f" % mae, fs=15, color=col, weight="bold")
        txt(ax, cx, 8, L("80%% 폭 %.1f", "80%% width %.1f") % width80, fs=14, color=col)
    txt(ax, 64, 3, L("평균 잔차는 비슷해도, 폭이 넓은 구간은 훨씬 덜 확실합니다",
                     "similar average residual, but wider buckets are far less certain"),
        fs=14, color=MUTED)
    save1280(fig, OUT, "widths")


render()
