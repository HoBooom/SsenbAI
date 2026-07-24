#!/usr/bin/env python3
"""mlp-as-composition — MLP layers as function composition, 3 states.

Section 3.3 needs a concrete AI example for "layers are composed functions".
This frames viz shows an MLP as:
  x -> Linear1 -> ReLU -> Linear2 -> Softmax -> y
and maps each stage to f1, f2, f3 so the model reads as F(x)=f3(f2(f1(x))).

Frame text is ASCII/math only. Korean explanation lives in concept.json.
Render:
  tools/viz/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/mlp-as-composition.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Circle, Rectangle

from vizstyle import (
    FAINT,
    INK,
    MUTED,
    ORANGE,
    ORANGE_FILL,
    PRIMARY,
    PRIMARY_FILL,
    fig,
    recenter,
    save,
)

OUT = Path(__file__).resolve().parent.parent / "frames" / "mlp-as-composition"
OUT.mkdir(parents=True, exist_ok=True)

BOX = (-0.8, -0.7, 12.8, 6.1)


def arrow(ax, x0, y0, x1, y1, color=INK, lw=2.5):
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=22),
        zorder=6,
    )


def block(ax, x, y, w, h, label, sub="", edge=PRIMARY, face=PRIMARY_FILL):
    ax.add_patch(
        Rectangle(
            (x, y),
            w,
            h,
            facecolor=face,
            edgecolor=edge,
            linewidth=3.0,
            joinstyle="miter",
            zorder=2,
        )
    )
    ax.text(
        x + w / 2,
        y + h * 0.57,
        label,
        ha="center",
        va="center",
        fontsize=23,
        color=edge,
        fontweight="bold",
        zorder=3,
    )
    if sub:
        ax.text(
            x + w / 2,
            y + h * 0.27,
            sub,
            ha="center",
            va="center",
            fontsize=13,
            color=MUTED,
            zorder=3,
        )


def vector_stack(ax, x, y, labels, title, color=INK):
    for i, lab in enumerate(labels):
        cy = y - i * 0.58
        ax.add_patch(
            Circle(
                (x, cy),
                0.18,
                facecolor="#ffffff",
                edgecolor=color,
                linewidth=2.4,
                zorder=3,
            )
        )
        ax.text(
            x,
            cy,
            lab,
            ha="center",
            va="center",
            fontsize=11,
            color=color,
            fontweight="bold",
            zorder=4,
        )
    ax.text(x, y + 0.55, title, ha="center", fontsize=14, color=MUTED)


def title(ax, text):
    ax.text(6.05, 5.55, text, ha="center", fontsize=20, color=INK, fontweight="bold")


def common_axes():
    f, ax = fig()
    ax.set_xlim(BOX[0], BOX[2])
    ax.set_ylim(BOX[1], BOX[3])
    return f, ax


def render_structure():
    f, ax = common_axes()
    title(ax, "MLP forward pass")

    y = 2.65
    vector_stack(ax, 0.7, 3.15, [r"$x_1$", r"$x_2$", r"$x_3$"], r"$x$")
    block(ax, 1.75, y - 0.72, 1.85, 1.45, r"$L_1$", r"$W_1x+b_1$", edge=INK, face="#ffffff")
    block(ax, 4.15, y - 0.72, 1.35, 1.45, r"$\phi$", r"ReLU", edge=ORANGE, face=ORANGE_FILL)
    block(ax, 6.05, y - 0.72, 1.85, 1.45, r"$L_2$", r"$W_2h+b_2$", edge=INK, face="#ffffff")
    block(ax, 8.45, y - 0.72, 1.45, 1.45, r"$\sigma$", r"softmax", edge=PRIMARY, face=PRIMARY_FILL)
    vector_stack(ax, 11.1, 3.0, [r"$p_1$", r"$p_2$"], r"$y$", color=PRIMARY)

    arrow(ax, 1.0, y, 1.65, y)
    arrow(ax, 3.65, y, 4.05, y)
    arrow(ax, 5.55, y, 5.95, y)
    arrow(ax, 7.95, y, 8.35, y)
    arrow(ax, 9.95, y, 10.85, y, color=PRIMARY, lw=2.8)

    ax.text(2.67, 4.05, r"$z^{(1)}\in\mathbb{R}^4$", ha="center", fontsize=15, color=MUTED)
    ax.text(4.82, 4.05, r"$h^{(1)}\in\mathbb{R}^4$", ha="center", fontsize=15, color=MUTED)
    ax.text(6.98, 4.05, r"$s\in\mathbb{R}^2$", ha="center", fontsize=15, color=MUTED)
    ax.text(6.05, 0.5, r"$\mathbb{R}^3 \rightarrow \mathbb{R}^4 \rightarrow \mathbb{R}^4 \rightarrow \mathbb{R}^2$",
            ha="center", fontsize=18, color=MUTED)
    recenter(f, ax, box=BOX)
    save(f, str(OUT / "structure.webp"))


def render_functions():
    f, ax = common_axes()
    title(ax, "Each layer is a function")

    items = [
        (0.7, r"$x$", r"$\mathbb{R}^3$"),
        (2.4, r"$f_1$", r"linear"),
        (4.55, r"$f_2$", r"ReLU"),
        (6.7, r"$f_3$", r"linear"),
        (8.85, r"$f_4$", r"softmax"),
        (11.15, r"$y$", r"$\mathbb{R}^2$"),
    ]
    for x, lab, sub in items:
        if lab in (r"$x$", r"$y$"):
            ax.add_patch(
                Rectangle(
                    (x - 0.45, 2.35),
                    0.9,
                    1.25,
                    facecolor="#ffffff",
                    edgecolor=PRIMARY if lab == r"$y$" else INK,
                    linewidth=2.8,
                    joinstyle="miter",
                    zorder=2,
                )
            )
            ax.text(x, 3.05, lab, ha="center", va="center", fontsize=25, color=PRIMARY if lab == r"$y$" else INK, fontweight="bold")
            ax.text(x, 2.55, sub, ha="center", va="center", fontsize=12, color=MUTED)
        else:
            edge = PRIMARY if lab in (r"$f_3$", r"$f_4$") else ORANGE if lab == r"$f_2$" else INK
            face = PRIMARY_FILL if lab in (r"$f_3$", r"$f_4$") else ORANGE_FILL if lab == r"$f_2$" else "#ffffff"
            block(ax, x - 0.75, 2.25, 1.5, 1.45, lab, sub, edge=edge, face=face)
    for a, b in zip(items, items[1:]):
        arrow(ax, a[0] + 0.58, 2.97, b[0] - 0.88, 2.97, color=INK)
    ax.text(6.05, 0.95, r"$x \rightarrow f_1 \rightarrow f_2 \rightarrow f_3 \rightarrow f_4 \rightarrow y$",
            ha="center", fontsize=22, color=INK, fontweight="bold")
    ax.text(6.05, 0.35, "weights and activations are functions in the chain",
            ha="center", fontsize=14, color=MUTED)
    recenter(f, ax, box=BOX)
    save(f, str(OUT / "functions.webp"))


def render_formula():
    f, ax = common_axes()
    title(ax, "Composition notation")

    ax.text(6.05, 4.45, r"$F(x)=f_4(f_3(f_2(f_1(x))))$", ha="center",
            fontsize=34, color=INK, fontweight="bold")
    rows = [
        (3.45, r"$f_1(x)=W_1x+b_1$", INK),
        (2.75, r"$f_2(z)=\phi(z)$", ORANGE),
        (2.05, r"$f_3(h)=W_2h+b_2$", INK),
        (1.35, r"$f_4(s)=\sigma(s)$", PRIMARY),
    ]
    for y, txt, col in rows:
        ax.text(3.0, y, txt, ha="left", va="center", fontsize=23, color=col, fontweight="bold")
    ax.text(6.05, 0.25, "forward composes functions; backward composes sensitivities",
            ha="center", fontsize=14, color=MUTED)
    recenter(f, ax, box=BOX)
    save(f, str(OUT / "formula.webp"))


if __name__ == "__main__":
    render_structure()
    render_functions()
    render_formula()
