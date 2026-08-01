"""4.3 V1 mse-contour-descent. MSE contour over (w,b) on standardized 8-row data.
Current point moves step0/step1/step5 along b=0 with gradient (uphill) and -gradient
(downhill) arrows. loss 1.0000 -> 0.9015 -> ... -> 0.8470. Min at (r,0), r=corr."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

x = np.array([540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71])
y = np.array([79.986111, 41.542997, 39.300132, 71.298713,
              76.800732, 33.543007, 47.815161, 52.041648])
xs = (x - x.mean()) / x.std()
ys = (y - y.mean()) / y.std()
r = float(np.mean(xs * ys))               # loss min sits at w=r, b=0
lr = 0.2
W = [0.0]
w = 0.0
for _ in range(5):
    w = w - lr * 2 * (w - r)
    W.append(w)

def loss(wv, bv=0.0):
    return (wv - r) ** 2 + bv ** 2 + (1 - r * r)

OUT = out_dir_for("mse-contour-descent")
STATES = {"step0": 0, "step1": 1, "step5": 5}
gw = np.linspace(-0.25, 0.85, 260)
gb = np.linspace(-0.50, 0.50, 260)
GW, GB = np.meshgrid(gw, gb)
Z = (GW - r) ** 2 + GB ** 2 + (1 - r * r)
LEVELS = (1 - r * r) + np.array([0.1, 0.2, 0.3, 0.4, 0.5]) ** 2


def render(sid, step):
    fig, ax = new_fig()
    ax.contour(GW, GB, Z, levels=LEVELS, colors=[FAINT], linewidths=1.6, zorder=1)
    ax.scatter([r], [0], marker="*", s=520, color=GREEN, edgecolor=INK,
               linewidth=1.2, zorder=6)
    ax.annotate(L("최솟값 (w=%.3f)", "minimum (w=%.3f)") % r, (r, 0), textcoords="offset points",
                xytext=(6, 12), fontsize=15, color=GREEN, fontweight="bold")
    # path so far
    px = W[:step + 1]
    ax.plot(px, [0] * len(px), color=PRIMARY, linewidth=2.2, marker="o",
            markersize=8, zorder=4)
    cur = W[step]
    ax.scatter([cur], [0], s=240, color=PRIMARY, edgecolor=INK, linewidth=1.6, zorder=7)
    # gradient (uphill) and -gradient (downhill) arrows
    g = 2 * (cur - r)
    d = np.sign(g) if g != 0 else -1.0
    ARROW_LEN = 0.16
    if step != 5:
        ax.annotate("", xy=(cur + d * ARROW_LEN, 0), xytext=(cur, 0),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.6))
        ax.annotate(L("경사 방향 (오르막)", "gradient (uphill)"), (cur + d * ARROW_LEN, 0),
                    textcoords="offset points",
                    xytext=(4, -18), fontsize=13, color=ORANGE)
        ax.annotate("", xy=(cur - d * ARROW_LEN, 0), xytext=(cur, 0),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.6))
        ax.annotate(L("-경사 스텝 (내리막)", "-grad step (downhill)"), (cur - d * ARROW_LEN, 0),
                    textcoords="offset points",
                    xytext=(-128, 14), fontsize=13, color=PRIMARY)
    ax.text(0.5, 0.955, L("스텝 %d :  w=%.4f  b=0.0000  손실=%.4f",
                          "step %d :  w=%.4f  b=0.0000  loss=%.4f")
            % (step, cur, loss(cur)), transform=ax.transAxes, ha="center",
            fontsize=21, color=INK, fontweight="bold")
    ax.set_xlim(-0.25, 0.85); ax.set_ylim(-0.5, 0.5)
    ax.set_xlabel(L("w  (표준화된 cement 계수)", "w  (standardized cement coefficient)"), fontsize=17, color=INK)
    ax.set_ylabel(L("b  (절편)", "b  (intercept)"), fontsize=17, color=INK)
    ax.tick_params(labelsize=13, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid, st in STATES.items():
    render(sid, st)
