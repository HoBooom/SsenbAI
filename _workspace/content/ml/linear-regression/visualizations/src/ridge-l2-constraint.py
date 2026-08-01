"""4.6 V1 ridge-l2-constraint. Two-coefficient plane: elliptical OLS loss contours meet a
circular L2 constraint; as alpha grows the circle shrinks and the solution slides toward 0
without landing on an axis. States alpha 0.1 / 1 / 10 (deterministic 2D quadratic)."""
import numpy as np
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN

A = np.array([[1.0, 0.75], [0.75, 1.0]])
wstar = np.array([3.0, 2.2])
OUT = out_dir_for("ridge-l2-constraint")
STATES = {"alpha-01": 0.1, "alpha-1": 1.0, "alpha-10": 10.0}
g = np.linspace(-0.8, 4.6, 300)
G1, G2 = np.meshgrid(g, g)
D1 = G1 - wstar[0]; D2 = G2 - wstar[1]
Z = A[0, 0] * D1 ** 2 + 2 * A[0, 1] * D1 * D2 + A[1, 1] * D2 ** 2
LEVELS = np.array([0.4, 1.6, 3.6, 6.4, 10.0])


def ridge_sol(a):
    return np.linalg.solve(A + a * np.eye(2), A @ wstar)


def render(sid, a):
    sol = ridge_sol(a)
    rad = float(np.linalg.norm(sol))
    fig, ax = new_fig()
    ax.contour(G1, G2, Z, levels=LEVELS, colors=[FAINT], linewidths=1.5, zorder=1)
    ax.axhline(0, color=INK, linewidth=1.2); ax.axvline(0, color=INK, linewidth=1.2)
    # L2 circle
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(rad * np.cos(t), rad * np.sin(t), color=PRIMARY, linewidth=2.8,
            linestyle="--", zorder=3, label=L("L2 예산 (원)", "L2 budget (circle)"))
    ax.scatter([wstar[0]], [wstar[1]], marker="*", s=420, color=MUTED,
               edgecolor=INK, linewidth=1.0, zorder=5)
    ax.annotate(L("OLS 해", "OLS solution"), wstar, textcoords="offset points", xytext=(8, 6),
                fontsize=13, color=MUTED)
    ax.scatter([sol[0]], [sol[1]], s=240, color=PRIMARY, edgecolor=INK, linewidth=1.6, zorder=6)
    ax.annotate("ridge (%.2f, %.2f)" % (sol[0], sol[1]), sol, textcoords="offset points",
                xytext=(10, -18), fontsize=14, color=PRIMARY, fontweight="bold")
    ax.text(0.5, 0.955, L("alpha = %s   두 계수 모두 줄어들지만 어느 축에도 닿지 않습니다",
                          "alpha = %s   both coefficients shrink, neither hits an axis") % a,
            transform=ax.transAxes, ha="center", fontsize=19, color=INK, fontweight="bold")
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
