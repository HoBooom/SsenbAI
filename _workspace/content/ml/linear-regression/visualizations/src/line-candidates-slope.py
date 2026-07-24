"""V1 (4.1) line-candidates-slope. Scatter of UCI Concrete cement vs strength with
three fixed-intercept slope candidates (w small/mid/large). 3 states."""
from _lrviz import new_fig, save1280, out_dir_for, CANVAS, INK, PRIMARY

cement = [540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71]
strength = [79.99, 41.54, 39.30, 71.30, 76.80, 33.54, 47.82, 52.04]
B = 10.0
STATES = {"w-small": 0.06, "w-mid": 0.12, "w-large": 0.18}
OUT = out_dir_for("line-candidates-slope")


def render(state_id, w):
    fig, ax = new_fig()
    ax.set_facecolor(CANVAS)
    ax.scatter(cement, strength, s=140, facecolor="white", edgecolor=INK, linewidth=2.4, zorder=3)
    xs = [140, 560]
    ys = [w * x + B for x in xs]
    ax.plot(xs, ys, color=PRIMARY, linewidth=3.4, zorder=2, label=f"y = {w:.2f} x + {B:.0f}")
    ax.set_xlim(120, 580); ax.set_ylim(20, 95)
    ax.set_xlabel("cement (kg/m3)", fontsize=20, color=INK)
    ax.set_ylabel("strength (MPa)", fontsize=20, color=INK)
    ax.tick_params(labelsize=15, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.8)
    ax.text(0.03, 0.94, f"w = {w:.2f}", transform=ax.transAxes, fontsize=26,
            color=PRIMARY, fontweight="bold", va="top")
    ax.legend(loc="lower right", fontsize=17, frameon=True)
    fig.tight_layout()
    save1280(fig, OUT, state_id)


for sid, w in STATES.items():
    render(sid, w)
