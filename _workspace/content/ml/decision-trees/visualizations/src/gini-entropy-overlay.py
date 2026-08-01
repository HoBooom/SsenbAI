"""6.2 V2 · gini-entropy-overlay — Gini and entropy over ratio, different scale same order.
Deterministic grid + representative-ratio table drawn in-axes.
criterion 값인 Gini·entropy 는 원문 유지.
"""
import numpy as np
from _dtviz import plot, save, L, INK, PRIMARY, ORANGE, MUTED, FAINT


def render():
    fig, ax = plot()
    p = np.linspace(1e-6, 1 - 1e-6, 400)
    gini = 1 - (p ** 2 + (1 - p) ** 2)
    ent = -(p * np.log2(p) + (1 - p) * np.log2(1 - p))
    ax.plot(p, gini, color=PRIMARY, lw=3.2, label=L("Gini (최대 0.5)", "Gini (max 0.5)"))
    ax.plot(p, ent, color=ORANGE, lw=3.2, ls=(0, (6, 3)),
            label=L("entropy (최대 1.0 bit)", "entropy (max 1.0 bit)"))
    ax.axvline(0.5, color=MUTED, lw=1.4, ls=":")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel(L("양성 클래스 비율  p", "positive-class ratio  p"), fontsize=18, color=INK)
    ax.set_ylabel(L("불순도(impurity)", "impurity"), fontsize=18, color=INK)
    ax.set_title(L("눈금은 달라도 순서는 같습니다: 둘 다 p = 0.5에서 최대",
                   "Different scales, same ordering: both peak at p = 0.5"),
                 fontsize=16, color=INK)
    ax.legend(loc="upper right", fontsize=14, frameon=True)
    # small representative table
    rows = [("p", "Gini", "entropy"), ("0.0", "0.00", "0.00"),
            ("0.5", "0.50", "1.00"), ("0.8", "0.32", "0.72")]
    x0, y0 = 0.045, 1.0
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            ax.text(x0 + c * 0.11, y0 - r * 0.09, val, fontsize=13,
                    color=(INK if r == 0 else MUTED),
                    fontweight="bold" if r == 0 else "normal")
    save(fig, "gini-entropy-overlay", "overlay")


if __name__ == "__main__":
    render()
