"""6.2 V1 · gini-parabola — Gini impurity over positive-class ratio, max at 0.5.
Deterministic grid. Single static state. 수식 G = 1 - p^2 - (1-p)^2 는 원문 유지.
"""
import numpy as np
from _dtviz import plot, save, L, INK, PRIMARY, ORANGE, MUTED, FAINT


def render():
    fig, ax = plot()
    p = np.linspace(0, 1, 401)
    g = 1 - (p ** 2 + (1 - p) ** 2)
    ax.plot(p, g, color=PRIMARY, lw=3.4, zorder=3)
    ax.scatter([0.5], [0.5], s=160, color=ORANGE, zorder=4)
    ax.annotate(L("p = 0.5에서 최대 0.5", "max = 0.5 at p = 0.5"), (0.5, 0.5), (0.55, 0.42),
                fontsize=15, color=ORANGE)
    for x in (0.0, 1.0):
        ax.scatter([x], [0.0], s=120, facecolor="white", edgecolor=INK, linewidth=2, zorder=4)
    ax.text(0.02, 0.05, L("순수 = 0", "pure = 0"), fontsize=14, color=INK)
    ax.text(0.80, 0.05, L("순수 = 0", "pure = 0"), fontsize=14, color=INK)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 0.58)
    ax.set_xlabel(L("양성 클래스 비율  p", "positive-class ratio  p"), fontsize=18, color=INK)
    ax.set_ylabel(L("Gini 불순도  G = 1 - p^2 - (1-p)^2",
                    "Gini  G = 1 - p^2 - (1-p)^2"), fontsize=16, color=INK)
    ax.set_title(L("Gini 불순도는 클래스가 50:50일 때 가장 높습니다",
                   "Gini impurity is highest when classes are 50:50"), fontsize=16, color=INK)
    save(fig, "gini-parabola", "curve")


if __name__ == "__main__":
    render()
