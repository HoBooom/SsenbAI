"""4.3 V2 minus-sign-role. Same start (0,0). -eta*grad path lowers loss 1.0000->0.9015;
+eta*grad path raises loss 1.0000->1.1479. Two states emphasise each sign."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

x = np.array([540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71])
y = np.array([79.986111, 41.542997, 39.300132, 71.298713,
              76.800732, 33.543007, 47.815161, 52.041648])
xs = (x - x.mean()) / x.std()
ys = (y - y.mean()) / y.std()
r = float(np.mean(xs * ys))
lr = 0.2

def loss(wv):
    return (wv - r) ** 2 + (1 - r * r)

w_minus = 0.0 - lr * 2 * (0.0 - r)   # +0.1570
w_plus = 0.0 + lr * 2 * (0.0 - r)    # -0.1570
OUT = out_dir_for("minus-sign-role")
gw = np.linspace(-0.4, 0.85, 260)
gb = np.linspace(-0.45, 0.45, 260)
GW, GB = np.meshgrid(gw, gb)
Z = (GW - r) ** 2 + GB ** 2 + (1 - r * r)
LEVELS = (1 - r * r) + np.array([0.15, 0.3, 0.45, 0.6]) ** 2


def render(sid):
    fig, ax = new_fig()
    ax.contour(GW, GB, Z, levels=LEVELS, colors=[FAINT], linewidths=1.6, zorder=1)
    ax.scatter([r], [0], marker="*", s=460, color=GREEN, edgecolor=INK, linewidth=1.2, zorder=6)
    ax.annotate(L("최솟값", "minimum"), (r, 0), textcoords="offset points", xytext=(6, 12),
                fontsize=14, color=GREEN, fontweight="bold")
    ax.scatter([0], [0], s=200, color=INK, zorder=7)
    ax.annotate(L("시작  손실=1.0000", "start  loss=1.0000"), (0, 0), textcoords="offset points",
                xytext=(-40, -22), fontsize=14, color=INK, fontweight="bold")
    strong, weak = (2.8, 1.4) if sid == "minus" else (1.4, 2.8)
    ma = 1.0 if sid == "minus" else 0.35
    pa = 1.0 if sid == "plus" else 0.35
    # minus path (downhill, solid blue)
    ax.annotate("", xy=(w_minus, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=strong, alpha=ma))
    ax.annotate(L("- eta*경사 :  손실 1.0000 → 0.9015  (내림)",
                  "- eta*grad :  loss 1.0000 -> 0.9015  (down)"), (w_minus, 0),
                textcoords="offset points", xytext=(6, 16), fontsize=15,
                color=PRIMARY, fontweight="bold", alpha=ma)
    # plus path (uphill, dashed orange)
    ax.annotate("", xy=(w_plus, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=weak,
                                alpha=pa, linestyle="--"))
    ax.annotate(L("+ eta*경사 :  손실 1.0000 → 1.1479  (오름)",
                  "+ eta*grad :  loss 1.0000 -> 1.1479  (up)"), (w_plus, 0),
                textcoords="offset points", xytext=(-290, 16), fontsize=15,
                color=ORANGE, fontweight="bold", alpha=pa)
    title = L("빼기 부호가 내리막을 가리킵니다", "the minus sign points downhill") if sid == "minus" \
        else L("부호를 뒤집으면 오르막을 가리킵니다", "flipping the sign points uphill")
    ax.text(0.5, 0.955, title, transform=ax.transAxes, ha="center",
            fontsize=21, color=INK, fontweight="bold")
    ax.set_xlim(-0.4, 0.85); ax.set_ylim(-0.45, 0.45)
    ax.set_xlabel(L("w  (표준화된 cement 계수)", "w  (standardized cement coefficient)"), fontsize=17, color=INK)
    ax.set_ylabel(L("b  (절편)", "b  (intercept)"), fontsize=17, color=INK)
    ax.tick_params(labelsize=13, colors=INK)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid in ("minus", "plus"):
    render(sid)
