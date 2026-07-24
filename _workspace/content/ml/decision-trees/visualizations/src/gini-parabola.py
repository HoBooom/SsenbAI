"""6.2 V1 · gini-parabola — Gini impurity over positive-class ratio, max at 0.5.
Deterministic grid. Single static state. ASCII/mathtext only.
"""
import numpy as np
from _dtviz import plot, save, INK, PRIMARY, ORANGE, MUTED, FAINT


def render():
    fig, ax = plot()
    p = np.linspace(0, 1, 401)
    g = 1 - (p ** 2 + (1 - p) ** 2)
    ax.plot(p, g, color=PRIMARY, lw=3.4, zorder=3)
    ax.scatter([0.5], [0.5], s=160, color=ORANGE, zorder=4)
    ax.annotate("max = 0.5 at p = 0.5", (0.5, 0.5), (0.55, 0.42),
                fontsize=15, color=ORANGE)
    for x in (0.0, 1.0):
        ax.scatter([x], [0.0], s=120, facecolor="white", edgecolor=INK, linewidth=2, zorder=4)
    ax.text(0.02, 0.05, "pure = 0", fontsize=14, color=INK)
    ax.text(0.78, 0.05, "pure = 0", fontsize=14, color=INK)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 0.58)
    ax.set_xlabel("positive-class ratio  p", fontsize=18, color=INK)
    ax.set_ylabel("Gini  G = 1 - p^2 - (1-p)^2", fontsize=16, color=INK)
    ax.set_title("Gini impurity is highest when classes are 50:50", fontsize=16, color=INK)
    save(fig, "gini-parabola", "curve")


if __name__ == "__main__":
    render()
