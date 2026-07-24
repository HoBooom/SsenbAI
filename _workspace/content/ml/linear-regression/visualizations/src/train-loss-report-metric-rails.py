"""V5 (4.2) train-loss-report-metric-rails. Two rails: optimize on train MSE (top),
report on locked validation MAE/RMSE (bottom). Single state."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, INK, PRIMARY, PRIMARY_FILL, MUTED, ORANGE, ORANGE_FILL

OUT = out_dir_for("train-loss-report-metric-rails")


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, "two rails: optimise on train, report on validation")
    # top rail: train MSE down
    ax.plot([12, 116], [50, 50], color=PRIMARY, linewidth=3.0, zorder=1)
    txt(ax, 64, 60, "TRAIN rail : fit minimises train MSE", fs=19, color=PRIMARY, weight="bold")
    steps = ["epoch 1", "epoch 2", "epoch 3", "epoch 4"]
    losses = ["MSE 42", "MSE 30", "MSE 24", "MSE 21"]
    for i, (s, l) in enumerate(zip(steps, losses)):
        x = 20 + i * 26
        box(ax, x - 9, 45, 18, 10, face=PRIMARY_FILL, edge=PRIMARY)
        txt(ax, x, 51.5, s, fs=13, color=INK)
        txt(ax, x, 47.5, l, fs=14, color=PRIMARY, weight="bold")
        if i < 3:
            arrow(ax, x + 9, 50, x + 17, 50, color=PRIMARY, lw=2.0)
    # bottom rail: validation locked
    ax.plot([12, 116], [22, 22], color=MUTED, linewidth=3.0, linestyle="--", zorder=1)
    txt(ax, 64, 32, "VALIDATION rail : no fit here (locked)", fs=19, color=INK, weight="bold")
    for i, s in enumerate(["MAE ?", "RMSE ?"]):
        x = 46 + i * 36
        box(ax, x - 10, 16, 20, 10, face=ORANGE_FILL, edge=ORANGE)
        txt(ax, x, 21, s, fs=15, color=ORANGE, weight="bold")
    txt(ax, 64, 8, "train loss going down does NOT guarantee validation improves", fs=15, color=MUTED)
    save1280(fig, OUT, "rails")


render()
