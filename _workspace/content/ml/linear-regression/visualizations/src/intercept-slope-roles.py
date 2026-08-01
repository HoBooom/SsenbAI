"""V2 (4.1) intercept-slope-roles. Two panels: left varies intercept b (parallel shift),
right varies slope w (rotation). Single state."""
import matplotlib.pyplot as plt
from _lrviz import save1280, out_dir_for, L, CANVAS, INK, PRIMARY, MUTED, FAINT

OUT = out_dir_for("intercept-slope-roles")
xs = [140, 560]


def line(ax, w, b, style, lab):
    ys = [w * x + b for x in xs]
    ax.plot(xs, ys, linestyle=style, color=PRIMARY, linewidth=3.0, label=lab)


fig, axes = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
fig.patch.set_facecolor(CANVAS)

axL, axR = axes
# left: b in {0,10,20}, w fixed 0.08
axL.set_facecolor(CANVAS)
for b, st in zip([0, 10, 20], ["--", "-", ":"]):
    line(axL, 0.08, b, st, f"b = {b}")
axL.set_title(L("절편 b : 평행 이동", "intercept b : parallel shift"), fontsize=20, color=INK)
axL.text(0.5, 0.03, L("w = 0.08 고정", "w = 0.08 fixed"), transform=axL.transAxes, fontsize=16, color=MUTED, ha="center")

# right: w in {0.05,0.10,0.15}, b fixed 10
axR.set_facecolor(CANVAS)
for w, st in zip([0.05, 0.10, 0.15], ["--", "-", ":"]):
    line(axR, w, 10, st, f"w = {w:.2f}")
axR.set_title(L("기울기 w : 회전", "slope w : rotation"), fontsize=20, color=INK)
axR.text(0.5, 0.03, L("b = 10 고정", "b = 10 fixed"), transform=axR.transAxes, fontsize=16, color=MUTED, ha="center")

for ax in axes:
    ax.set_xlim(120, 580); ax.set_ylim(0, 100)
    ax.set_xlabel("cement (kg/m3)", fontsize=16, color=INK)
    ax.set_ylabel("strength (MPa)", fontsize=16, color=INK)
    ax.tick_params(labelsize=13, colors=INK)
    ax.axhline(0, color=FAINT, linewidth=1.2, zorder=1)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    ax.legend(loc="upper left", fontsize=14, frameon=True)

fig.tight_layout()
save1280(fig, OUT, "roles")
