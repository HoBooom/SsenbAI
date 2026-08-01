"""V3 (4.2) five-row-mse-table. actual -> pred -> residual -> squared -> mean, per UCI row.
Single state static table. MSE 30.990, RMSE 5.567."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, INK, PRIMARY, ORANGE, MUTED, FAINT, PRIMARY_FILL

OUT = out_dir_for("five-row-mse-table")
rows = [1, 45, 90, 135, 179]
actual = [79.986, 41.543, 39.300, 71.299, 76.801]
pred = [72.0, 45.0, 44.0, 68.0, 70.0]
res = [7.986, -3.457, -4.700, 3.299, 6.801]
sq = [63.778, 11.951, 22.089, 10.882, 46.25]

cols = [L("UCI 행", "UCI row"), L("실제값", "actual"), L("예측값", "pred"),
        L("잔차", "residual"), L("제곱", "squared")]
xw = [18, 22, 22, 24, 22]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("실제값 → 예측값 → 잔차 → 제곱 → 평균",
                "actual -> pred -> residual -> squared -> mean"))
    x0, top, rh = 10, 56, 8.0
    # header
    cx = x0
    for c, w in zip(cols, xw):
        box(ax, cx, top, w, rh, face="#eef2f7", edge=INK, lw=2.0)
        txt(ax, cx + w / 2, top + rh / 2, c, fs=15, color=INK, weight="bold")
        cx += w
    # data rows
    for i in range(5):
        y = top - (i + 1) * rh
        cx = x0
        vals = [str(rows[i]), f"{actual[i]:.3f}", f"{pred[i]:.1f}", f"{res[i]:+.3f}", f"{sq[i]:.3f}"]
        big = (i == 0)  # row 1 has largest |residual|
        for j, (v, w) in enumerate(zip(vals, xw)):
            face = PRIMARY_FILL if (big and j >= 3) else "#ffffff"
            box(ax, cx, y, w, rh, face=face, edge=FAINT, lw=1.5)
            col = ORANGE if (j == 3 and res[i] < 0) else INK
            txt(ax, cx + w / 2, y + rh / 2, v, fs=14, color=col)
            cx += w
    # footer
    yf = top - 6 * rh - 2
    box(ax, x0, yf, sum(xw), rh, face="#ffffff", edge=PRIMARY, lw=2.6)
    txt(ax, x0 + sum(xw) / 2, yf + rh / 2,
        L("평균제곱오차 MSE = 30.990   →   RMSE = 5.567",
          "mean squared error = 30.990   ->   RMSE = 5.567"),
        fs=18, color=PRIMARY, weight="bold")
    # 각주는 합계 상자(y 6..14)와 겹치지 않도록 상자 아래로 내린다.
    txt(ax, 64, 2, L("1행이 절댓값 잔차도 가장 크고 제곱도 가장 큽니다",
                     "row 1 has the largest absolute residual and the largest square"),
        fs=15, color=MUTED)
    save1280(fig, OUT, "table")


render()
