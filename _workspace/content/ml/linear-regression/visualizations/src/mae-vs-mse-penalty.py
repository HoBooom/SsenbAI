"""V4 (4.2) mae-vs-mse-penalty. |e| vs e^2 over residual -10..10. Each state emphasises
the loss ratio at |e|=2 and |e|=10. 2 states."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, CANVAS, INK, PRIMARY, ORANGE, MUTED, FAINT

OUT = out_dir_for("mae-vs-mse-penalty")
e = np.linspace(-10, 10, 400)
mae = np.abs(e)
mse = e ** 2
STATES = {"at-2": 2.0, "at-10": 10.0}


def render(sid, ehl):
    fig, ax = new_fig()
    ax.set_facecolor(CANVAS)
    ax.plot(e, mae, color=PRIMARY, linewidth=3.0, linestyle="-", label=L("|e|   (MAE 벌점)", "|e|   (MAE penalty)"))
    ax.plot(e, mse, color=ORANGE, linewidth=3.0, linestyle="--", label=L("e^2  (MSE 벌점)", "e^2  (MSE penalty)"))
    ax.set_xlim(-10.5, 10.5); ax.set_ylim(0, 105)
    for xh in (ehl, -ehl):
        ax.axvline(xh, color=FAINT, linewidth=1.4, zorder=1)
    ax.scatter([ehl], [ehl], color=PRIMARY, s=90, zorder=5)
    ax.scatter([ehl], [ehl ** 2], color=ORANGE, s=90, zorder=5)
    ax.annotate(f"|e|={ehl:.0f}", (ehl, ehl), textcoords="offset points", xytext=(8, 0),
                fontsize=15, color=PRIMARY)
    ax.annotate(f"e^2={ehl**2:.0f}", (ehl, ehl ** 2), textcoords="offset points", xytext=(8, -4),
                fontsize=15, color=ORANGE)
    ratio = (ehl ** 2) / ehl
    ax.text(0.5, 0.93, L("|e|=%.0f 에서:  e^2 벌점은 |e| 벌점의 %.0f배",
                         "at |e|=%.0f:  e^2 is %.0fx the |e| penalty") % (ehl, ratio),
            transform=ax.transAxes, fontsize=20, color=INK, ha="center", fontweight="bold")
    ax.set_xlabel(L("잔차 e", "residual e"), fontsize=18, color=INK)
    ax.set_ylabel(L("손실", "loss"), fontsize=18, color=INK)
    ax.tick_params(labelsize=14, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    ax.legend(loc="upper center", fontsize=15, frameon=True)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid, h in STATES.items():
    render(sid, h)
