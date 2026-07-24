"""V2 (4.2) squared-error-area. Five residuals become square areas; mean = MSE.
residual [7.986,-3.457,-4.700,3.299,6.801]; squared [63.778,11.951,22.089,10.882,46.25];
MSE 30.990, RMSE 5.567. 3 states: residual bars -> squares -> mean."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, INK, PRIMARY, ORANGE, PRIMARY_FILL, ORANGE_FILL, MUTED

OUT = out_dir_for("squared-error-area")
res = [7.986, -3.457, -4.700, 3.299, 6.801]
sq = [63.778, 11.951, 22.089, 10.882, 46.25]
rows = [1, 45, 90, 135, 179]
STATES = ["residual", "square", "mean"]


def render(sid):
    fig, ax = new_fig(); blank(ax)
    title(ax, "squared error = area of a residual-sized square")
    base = 40
    ax.plot([12, 116], [base, base], color=INK, linewidth=1.6, zorder=2)
    txt(ax, 8, base, "0", fs=14, color=INK, ha="right")
    xs = [20, 40, 60, 80, 100]
    for i, (x, r, s) in enumerate(zip(xs, res, sq)):
        col = PRIMARY if r >= 0 else ORANGE
        fill = PRIMARY_FILL if r >= 0 else ORANGE_FILL
        # residual bar (height ~ r, scaled x1.4)
        h = r * 1.4
        box(ax, x - 3, base if r >= 0 else base + h, 6, abs(h), face=fill, edge=col, lw=2.0)
        txt(ax, x, base + h + (2 if r >= 0 else -2), f"{r:+.1f}", fs=13, color=col,
            va="bottom" if r >= 0 else "top")
        txt(ax, x, 8, f"row {rows[i]}", fs=12, color=MUTED)
        if sid in ("square", "mean"):
            # square below with side ~ |r|
            side = abs(r) * 1.1
            box(ax, x - side / 2, 14, side, side, face=fill, edge=col, lw=1.8)
            txt(ax, x, 14 + side + 1.5, f"{s:.1f}", fs=12, color=col, weight="bold", va="bottom")
    if sid == "square":
        txt(ax, 64, 60, "doubling a residual makes ~4x the square area", fs=16, color=MUTED)
    if sid == "mean":
        box(ax, 108, 46, 20, 14, face="#ffffff", edge=PRIMARY, lw=3.0)
        txt(ax, 118, 56, "MSE", fs=15, color=INK, weight="bold")
        txt(ax, 118, 51.5, "30.990", fs=17, color=PRIMARY, weight="bold")
        txt(ax, 118, 48, "RMSE 5.567", fs=12, color=MUTED)
        txt(ax, 64, 60, "mean of the five square areas = MSE", fs=16, color=MUTED)
    save1280(fig, OUT, sid)


for sid in STATES:
    render(sid)
