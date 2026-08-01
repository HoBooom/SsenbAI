"""4.4 V3 straight-line-misses-curve. Left: age vs strength with straight line and
quadratic curve. Right: residuals of the selected model. States linear / quadratic.
Computed from the fixed 24 rows; adding curvature shrinks structure but not all error."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from _lrviz import save1280, out_dir_for, L, CANVAS, INK, PRIMARY, ORANGE, MUTED, FAINT

rows = np.array([
    [28, 79.986111], [90, 41.542997], [3, 39.300132], [28, 71.298713],
    [91, 76.800732], [100, 33.543007], [100, 47.815161], [100, 52.041648],
    [56, 66.824014], [28, 53.579180], [56, 48.587374], [7, 45.898417],
    [28, 39.604880], [7, 12.372647], [7, 9.990507], [7, 20.416074],
    [90, 39.662107], [56, 29.978416], [90, 48.794217], [28, 37.362704],
    [28, 29.723310], [28, 32.720463], [28, 9.738159], [28, 32.401235],
], dtype=float)
age = rows[:, :1]; y = rows[:, 1]
lin = LinearRegression().fit(age, y)
quad = make_pipeline(PolynomialFeatures(2, include_bias=False), LinearRegression()).fit(age, y)
grid = np.linspace(3, 100, 60).reshape(-1, 1)
OUT = out_dir_for("straight-line-misses-curve")
IDX = np.arange(24)


def render(sid):
    model = lin if sid == "linear" else quad
    col = PRIMARY if sid == "linear" else ORANGE
    res = y - model.predict(age)
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    # left scatter + both curves
    axL.scatter(age[:, 0], y, s=110, facecolor="white", edgecolor=INK, linewidth=2.0, zorder=4)
    axL.plot(grid[:, 0], lin.predict(grid), color=PRIMARY,
             linewidth=3.2 if sid == "linear" else 1.6,
             linestyle="-", alpha=1.0 if sid == "linear" else 0.35,
             label=L("직선", "straight line"), zorder=3)
    axL.plot(grid[:, 0], quad.predict(grid), color=ORANGE,
             linewidth=3.2 if sid == "quadratic" else 1.6,
             linestyle="--", alpha=1.0 if sid == "quadratic" else 0.35,
             label=L("2차 곡선 (age^2)", "quadratic (age^2)"), zorder=3)
    axL.set_xlim(-2, 105); axL.set_ylim(0, 90)
    axL.set_xlabel(L("age (일)", "age (day)"), fontsize=15, color=INK)
    axL.set_ylabel("strength (MPa)", fontsize=15, color=INK)
    axL.set_title(L("입력 - 타깃 적합", "input - target fit"), fontsize=17, color=INK, fontweight="bold")
    axL.legend(loc="upper right", fontsize=12, frameon=True)
    axL.tick_params(labelsize=12, colors=INK)
    # right residuals
    axR.axhline(0, color=INK, linewidth=1.6)
    axR.bar(IDX, res, color=col, edgecolor=INK, linewidth=0.8, width=0.7, zorder=3)
    axR.set_xlim(-1, 24); axR.set_ylim(-35, 45)
    axR.set_xlabel(L("행 인덱스 (같은 순서)", "row index (same order)"), fontsize=15, color=INK)
    axR.set_ylabel(L("잔차", "residual"), fontsize=15, color=INK)
    axR.set_title(L("%s 모델의 잔차", "%s residuals")
                  % (L("직선", "linear") if sid == "linear" else L("2차", "quadratic")),
                  fontsize=17, color=col, fontweight="bold")
    axR.tick_params(labelsize=12, colors=INK)
    for a in (axL, axR):
        for sp in a.spines.values():
            sp.set_color(INK); sp.set_linewidth(1.5)
    fig.suptitle(L("곡선과 잔차는 같은 간극을 보는 두 시야입니다",
                   "a curve and its residuals are two views of the same gap"),
                 fontsize=18, color=INK, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    save1280(fig, OUT, sid)


for sid in ("linear", "quadratic"):
    render(sid)
