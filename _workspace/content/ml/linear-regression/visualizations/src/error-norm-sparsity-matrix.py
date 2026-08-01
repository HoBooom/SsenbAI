"""4.6 V5 error-norm-sparsity-matrix. Four models x three axes (train RMSE / L2 norm /
nonzero coefficients). The lowest RMSE, smallest norm and fewest coefficients belong to
different models. Single state; fixed 실습1 outputs."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, FAINT, GREEN

OUT = out_dir_for("error-norm-sparsity-matrix")
# model, train rmse, L2 norm, nonzero (out of 8)
DATA = [
    ("OLS", 7.493, 21.373, 8),
    ("Ridge", 7.635, 17.113, 8),
    ("Lasso", 9.365, 13.009, 6),
    ("ElasticNet", 10.037, 10.029, 8),
]
COLS = [L("모델", "model"), L("학습 RMSE", "train RMSE"), L("L2 norm", "L2 norm"),
        L("0이 아닌 계수", "nonzero coef")]
# which row wins each objective column (index into DATA): min rmse, min norm, min nonzero
BEST = {1: 0, 2: 3, 3: 2}


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("규제 선택은 세 축 사이의 트레이드오프입니다",
                "regularizer choice is a trade-off across three axes"))
    xw = [30, 28, 24, 26]; x0 = 10; rh = 8.5; top = 52
    cx = x0
    for c, w in zip(COLS, xw):
        box(ax, cx, top, w, rh, face="#eef2f7", edge=INK, lw=2.0)
        txt(ax, cx + w / 2, top + rh / 2, c, fs=15, color=INK, weight="bold")
        cx += w
    for i, (nm, rmse, norm, nz) in enumerate(DATA):
        yv = top - (i + 1) * rh; cx = x0
        vals = [nm, "%.3f" % rmse, "%.3f" % norm, str(nz)]
        for j, (val, w) in enumerate(zip(vals, xw)):
            win = (j in BEST and BEST[j] == i)
            face = "#e3f4ea" if win else "#ffffff"
            box(ax, cx, yv, w, rh, face=face, edge=GREEN if win else FAINT, lw=2.4 if win else 1.3)
            col = GREEN if win else INK
            txt(ax, cx + w / 2, yv + rh / 2, val, fs=14, color=col,
                weight="bold" if (win or j == 0) else "normal")
            cx += w
    # annotations of the three winners
    txt(ax, 64, 11, L("최저 RMSE = OLS   |   최소 norm = ElasticNet   |   최소 계수 개수 = Lasso",
                      "lowest RMSE = OLS   |   smallest norm = ElasticNet   |   fewest coef = Lasso"),
        fs=15, color=INK, weight="bold")
    txt(ax, 64, 5.5, L("규제가 강해지면 이 학습 RMSE는 오르고 norm은 내려갑니다 — 단일 승자는 없습니다",
                       "stronger regularization raises this train RMSE and lowers the norm - no single winner"),
        fs=13, color=MUTED)
    save1280(fig, OUT, "matrix")


render()
