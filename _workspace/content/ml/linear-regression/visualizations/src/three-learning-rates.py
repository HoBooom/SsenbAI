"""4.3 V3 three-learning-rates. Same circular MSE contour, 6-step path for lr 0.02/0.2/1.2
with the loss sequence. Small = slow, mid = stable, large = overshoots/diverges."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, MONO, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

x = np.array([540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71])
y = np.array([79.986111, 41.542997, 39.300132, 71.298713,
              76.800732, 33.543007, 47.815161, 52.041648])
xs = (x - x.mean()) / x.std()
ys = (y - y.mean()) / y.std()
r = float(np.mean(xs * ys))

def path(lr):
    w = 0.0; ws = [0.0]; ls = [1.0]
    for _ in range(6):
        w = w - lr * 2 * (w - r); ws.append(w); ls.append(w * w - 2 * r * w + 1)
    return ws, ls

OUT = out_dir_for("three-learning-rates")
STATES = {"lr-002": (0.02, L("작음 : 느림", "small : slow")),
          "lr-02": (0.2, L("중간 : 안정", "mid : stable")),
          "lr-12": (1.2, L("큼 : 지나쳐 버림", "large : overshoots"))}
gw = np.linspace(-3.2, 3.2, 320)
gb = np.linspace(-1.8, 1.8, 320)
GW, GB = np.meshgrid(gw, gb)
Z = (GW - r) ** 2 + GB ** 2 + (1 - r * r)
LEVELS = (1 - r * r) + np.array([0.4, 0.9, 1.5, 2.2, 3.0]) ** 2


def render(sid, lr, note):
    ws, ls = path(lr)
    fig, ax = new_fig()
    ax.contour(GW, GB, Z, levels=LEVELS, colors=[FAINT], linewidths=1.4, zorder=1)
    ax.scatter([r], [0], marker="*", s=460, color=GREEN, edgecolor=INK, linewidth=1.2, zorder=6)
    ax.annotate(L("최솟값", "min"), (r, 0), textcoords="offset points", xytext=(6, 10),
                fontsize=13, color=GREEN, fontweight="bold")
    col = ORANGE if lr >= 1.0 else PRIMARY
    ax.plot(ws, [0] * len(ws), color=col, linewidth=2.4, marker="o", markersize=7, zorder=4)
    for i, wv in enumerate(ws):
        ax.annotate(str(i), (wv, 0), textcoords="offset points", xytext=(0, 8),
                    fontsize=11, color=col, ha="center")
    ax.text(0.5, 0.955, "eta = %.2f   (%s)" % (lr, note), transform=ax.transAxes,
            ha="center", fontsize=21, color=INK, fontweight="bold")
    # loss sequence table (right, axes coords)
    lines = "\n".join(L("스텝 %d   손실 %.3f", "step %d   loss %.3f") % (i, v)
                      for i, v in enumerate(ls))
    ax.text(0.985, 0.5, L("손실 수열\n", "loss sequence\n") + lines, transform=ax.transAxes,
            ha="right", va="center", fontsize=13, color=INK, family=MONO,
            bbox=dict(boxstyle="round", facecolor="white", edgecolor=MUTED))
    ax.set_xlim(-3.2, 3.2); ax.set_ylim(-1.8, 1.8)
    ax.set_xlabel(L("w  (표준화된 cement 계수)", "w  (standardized cement coefficient)"), fontsize=16, color=INK)
    ax.set_ylabel(L("b  (절편)", "b  (intercept)"), fontsize=16, color=INK)
    ax.tick_params(labelsize=12, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid, (lr, note) in STATES.items():
    render(sid, lr, note)
