"""4.4 V2 residual-diagnostic-dashboard. Top: residual-vs-fitted scatter of the 24-row
age-only OLS. Bottom: per-age-bucket n / mean residual / MAE table. Overall mean 0 hides
bucket means -8.260 / +4.837 / -0.224. Single state, computed from fixed rows."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from matplotlib.patches import Rectangle, FancyBboxPatch
from _lrviz import save1280, out_dir_for, L, CANVAS, INK, PRIMARY, ORANGE, MUTED, FAINT, PRIMARY_FILL

rows = np.array([
    [28, 79.986111], [90, 41.542997], [3, 39.300132], [28, 71.298713],
    [91, 76.800732], [100, 33.543007], [100, 47.815161], [100, 52.041648],
    [56, 66.824014], [28, 53.579180], [56, 48.587374], [7, 45.898417],
    [28, 39.604880], [7, 12.372647], [7, 9.990507], [7, 20.416074],
    [90, 39.662107], [56, 29.978416], [90, 48.794217], [28, 37.362704],
    [28, 29.723310], [28, 32.720463], [28, 9.738159], [28, 32.401235],
], dtype=float)
age = rows[:, :1]; y = rows[:, 1]
model = LinearRegression().fit(age, y)
fitted = model.predict(age)
residual = y - fitted
lab = np.where(age[:, 0] <= 7, "<=7d", np.where(age[:, 0] <= 28, "8-28d", "29d+"))
COLS = {"<=7d": ORANGE, "8-28d": PRIMARY, "29d+": MUTED}
OUT = out_dir_for("residual-diagnostic-dashboard")


def render():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0.08, 0.40, 0.88, 0.48])
    tb = fig.add_axes([0.08, 0.04, 0.88, 0.28]); tb.axis("off"); tb.set_xlim(0, 100); tb.set_ylim(0, 30)
    ax.axhline(0, color=INK, linewidth=1.8, zorder=2)
    for bk in ("<=7d", "8-28d", "29d+"):
        m = lab == bk
        ax.scatter(fitted[m], residual[m], s=150, facecolor="white",
                   edgecolor=COLS[bk], linewidth=2.4, zorder=4, label=bk)
    ax.set_xlim(31, 54); ax.set_ylim(-33, 45)
    ax.set_xlabel(L("적합값 (MPa)", "fitted value (MPa)"), fontsize=15, color=INK)
    ax.set_ylabel(L("잔차", "residual"), fontsize=15, color=INK)
    ax.set_title(L("잔차 vs 적합값 : age만 쓴 선형 모델 (24행)",
                   "residual vs fitted : age-only linear model (24 rows)"),
                 fontsize=18, color=INK, fontweight="bold")
    ax.tick_params(labelsize=12, colors=INK)
    ax.legend(loc="upper right", fontsize=12, frameon=True, title=L("재령 구간", "age bucket"))
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.5)
    # table
    header = [L("재령 구간", "age bucket"), "n", L("평균 잔차", "mean residual"), "MAE"]
    xw = [30, 12, 32, 22]; x0 = 2
    data = []
    for bk in ("<=7d", "8-28d", "29d+"):
        v = residual[lab == bk]
        data.append([bk, str(len(v)), "%+.3f" % v.mean(), "%.3f" % np.abs(v).mean()])
    rh = 5.6; top = 26
    cx = x0
    for h, w in zip(header, xw):
        tb.add_patch(Rectangle((cx, top), w, rh, facecolor="#eef2f7", edgecolor=INK, lw=1.6))
        tb.text(cx + w / 2, top + rh / 2, h, ha="center", va="center", fontsize=13,
                color=INK, fontweight="bold")
        cx += w
    for i, drow in enumerate(data):
        yv = top - (i + 1) * rh; cx = x0
        for j, (val, w) in enumerate(zip(drow, xw)):
            tb.add_patch(Rectangle((cx, yv), w, rh, facecolor="white", edgecolor=FAINT, lw=1.2))
            col = COLS[drow[0]] if j == 0 else INK
            tb.text(cx + w / 2, yv + rh / 2, val, ha="center", va="center",
                    fontsize=13, color=col, fontweight="bold" if j == 0 else "normal")
            cx += w
    tb.text(x0, 1.5, L("전체 평균 잔차 = 0.000000  —  그런데 구간별 평균은 서로 다른 방향을 가리킵니다",
                       "overall mean residual = 0.000000  -  but bucket means point in different directions"),
            ha="left", va="center", fontsize=13, color=MUTED)
    save1280(fig, OUT, "dashboard")


render()
