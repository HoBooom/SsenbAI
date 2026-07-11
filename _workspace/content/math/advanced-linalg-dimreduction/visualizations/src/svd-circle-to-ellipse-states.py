#!/usr/bin/env python3
"""svd-circle-to-ellipse-states — SVD geometry in 3 states (content-schema 6.1).

A 2x2 matrix A maps the unit circle to an ellipse. SVD A = U Sigma V^T
splits that map into three moves: rotate (V^T) -> stretch (Sigma) -> rotate (U).

States (buttons):
  input       : unit circle + the two right singular vectors v1, v2.
  after-vt    : after V^T -> still a circle (rotation only); v1,v2 land on axes.
  final       : after Sigma (stretch by sigma1, sigma2) then U (rotate) -> ellipse.

All geometry is computed from np.linalg.svd (not faked). English labels only
(rendered frames cannot carry the app font — math-track.md forbids Korean here).

Render tool: matplotlib (simple plot, not a Manim scene — math-track.md 5 renderer).
Run: python3 svd-circle-to-ellipse-states.py
  -> ../frames/svd-circle-to-ellipse-states/{input,after-vt,final}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz palette (design.md / apple-design-system — math-track.md 5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "svd-circle-to-ellipse-states"

# The matrix whose action we visualise (non-symmetric so V != U — rotation shows).
A = np.array([[2.0, 1.0],
              [0.0, 1.5]])

U, s, Vt = np.linalg.svd(A)          # A = U @ diag(s) @ Vt
V = Vt.T
theta = np.linspace(0.0, 2.0 * np.pi, 400)
CIRCLE = np.vstack([np.cos(theta), np.sin(theta)])   # unit circle, 2x400
LIM = float(s.max()) * 1.35                          # shared limits across states


def _arrow(ax, vec, color, label):
    ax.annotate("", xy=(vec[0], vec[1]), xytext=(0.0, 0.0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4), zorder=5)
    off = 0.12 * LIM
    ax.text(vec[0] + np.sign(vec[0] or 1) * off * 0.15 + 0.06,
            vec[1] + 0.09 * LIM, label, color=color, fontsize=17,
            fontweight="bold", ha="center", zorder=6)


def _frame(state_id, points, arrows, title, subtitle):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.subplots_adjust(left=0.06, right=0.94, top=0.94, bottom=0.08)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # reference unit circle (faint) so the stretch is legible in every state
    ax.plot(CIRCLE[0], CIRCLE[1], color=MUTED, linewidth=1.1,
            linestyle="--", alpha=0.5, zorder=1)
    # the (possibly) transformed shape
    ax.plot(points[0], points[1], color=INK, linewidth=2.6, zorder=3)

    for vec, color, label in arrows:
        _arrow(ax, vec, color, label)

    ax.axhline(0.0, color=MUTED, linewidth=0.9, alpha=0.6, zorder=0)
    ax.axvline(0.0, color=MUTED, linewidth=0.9, alpha=0.6, zorder=0)

    ax.text(0.02, 0.96, title, transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.02, 0.885, subtitle, transform=ax.transAxes, fontsize=15,
            color=MUTED, va="top")

    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_aspect("equal")
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    # No tight bbox: every state saves at a fixed 1280x720 (16:9) canvas so the
    # frame viewer never shifts layout when the learner jumps between states.
    fig.savefig(OUT / f"{state_id}.webp", format="webp",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state_id}.webp")


def main():
    v1, v2 = V[:, 0], V[:, 1]

    # State 1 — input: unit circle + right singular vectors v1, v2.
    _frame(
        "input", CIRCLE,
        [(v1, PRIMARY, "v1"), (v2, PRIMARY, "v2")],
        "Input: unit circle",
        "v1, v2 = right singular vectors (the two special input directions)",
    )

    # State 2 — after V^T: rotate the whole picture; a circle stays a circle,
    # and v1, v2 land exactly on the coordinate axes (V^T v1 = e1, V^T v2 = e2).
    _frame(
        "after-vt", Vt @ CIRCLE,
        [(Vt @ v1, PRIMARY, "e1"), (Vt @ v2, PRIMARY, "e2")],
        "After V^T: still a circle",
        "rotation only — v1, v2 now aligned with the axes",
    )

    # State 3 — after Sigma then U: A x = U Sigma V^T x. The circle becomes an
    # ellipse whose semi-axis lengths are sigma1, sigma2 (A v_i = sigma_i u_i).
    a_v1, a_v2 = A @ v1, A @ v2
    _frame(
        "final", A @ CIRCLE,
        [(a_v1, PRIMARY, f"sigma1={s[0]:.2f}"),
         (a_v2, PRIMARY, f"sigma2={s[1]:.2f}")],
        "After Sigma then U: an ellipse",
        "stretched by sigma1, sigma2 then rotated — axis lengths are the singular values",
    )

    print(f"A =\n{A}")
    print(f"sigma = {s}")


if __name__ == "__main__":
    main()
