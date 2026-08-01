"""4.6 V2 lasso-l1-sparsity. Same OLS loss contours meet a diamond L1 constraint; as alpha
grows the diamond shrinks and the tangent slides onto an axis so one coefficient becomes
exactly 0. States alpha 1 / 4 / 8 (the last is sparse: w2 = 0)."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

A = np.array([[1.0, 0.75], [0.75, 1.0]])
wstar = np.array([3.0, 2.2])
OUT = out_dir_for("lasso-l1-sparsity")
STATES = {"alpha-1": 1.0, "alpha-4": 4.0, "alpha-8": 8.0}
g = np.linspace(-0.8, 4.6, 300)
G1, G2 = np.meshgrid(g, g)
D1 = G1 - wstar[0]; D2 = G2 - wstar[1]
Z = A[0, 0] * D1 ** 2 + 2 * A[0, 1] * D1 * D2 + A[1, 1] * D2 ** 2
LEVELS = np.array([0.4, 1.6, 3.6, 6.4, 10.0])


def lasso_sol(a):
    w = wstar.copy()
    for _ in range(3000):
        for j in range(2):
            k = 1 - j
            rho = A[j, j] * wstar[j] - A[j, k] * (w[k] - wstar[k])
            if rho > a / 2:
                w[j] = (rho - a / 2) / A[j, j]
            elif rho < -a / 2:
                w[j] = (rho + a / 2) / A[j, j]
            else:
                w[j] = 0.0
    return w


def render(sid, a):
    sol = lasso_sol(a)
    t = float(np.abs(sol).sum())
    sparse = abs(sol[1]) < 1e-6 or abs(sol[0]) < 1e-6
    fig, ax = new_fig()
    ax.contour(G1, G2, Z, levels=LEVELS, colors=[FAINT], linewidths=1.5, zorder=1)
    ax.axhline(0, color=INK, linewidth=1.2); ax.axvline(0, color=INK, linewidth=1.2)
    # L1 diamond |w1|+|w2| = t
    dia = np.array([[t, 0], [0, t], [-t, 0], [0, -t], [t, 0]])
    ax.plot(dia[:, 0], dia[:, 1], color=ORANGE, linewidth=2.8, zorder=3,
            label=L("L1 예산 (마름모)", "L1 budget (diamond)"))
    ax.scatter([wstar[0]], [wstar[1]], marker="*", s=420, color=MUTED,
               edgecolor=INK, linewidth=1.0, zorder=5)
    ax.annotate(L("OLS 해", "OLS solution"), wstar, textcoords="offset points", xytext=(8, 6),
                fontsize=13, color=MUTED)
    ax.scatter([sol[0]], [sol[1]], s=240, color=ORANGE, edgecolor=INK, linewidth=1.6, zorder=6)
    tag = "lasso (%.2f, %.2f)" % (sol[0], sol[1])
    if sparse:
        tag += L("  ← w2 = 0 (탈락)", "  <- w2 = 0 (selected out)")
    ax.annotate(tag, sol, textcoords="offset points", xytext=(10, -20),
                fontsize=14, color=ORANGE, fontweight="bold")
    head = L("alpha = %s : 접점이 w1 축에 닿아 w2 = 0 이 됩니다",
             "alpha = %s : tangent lands on the w1 axis, w2 = 0") % a if sparse \
        else L("alpha = %s : 아직 꼭짓점에 닿지 않아 두 계수 모두 0이 아닙니다",
               "alpha = %s : corner not yet reached, both coefficients nonzero") % a
    ax.text(0.5, 0.955, head, transform=ax.transAxes, ha="center",
            fontsize=18, color=INK, fontweight="bold")
    ax.set_xlim(-0.8, 4.6); ax.set_ylim(-0.8, 3.8)
    ax.set_xlabel(L("계수 w1", "coefficient w1"), fontsize=16, color=INK)
    ax.set_ylabel(L("계수 w2", "coefficient w2"), fontsize=16, color=INK)
    ax.tick_params(labelsize=12, colors=INK)
    ax.legend(loc="lower right", fontsize=13, frameon=True)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    fig.tight_layout()
    save1280(fig, OUT, sid)


for sid, a in STATES.items():
    render(sid, a)
