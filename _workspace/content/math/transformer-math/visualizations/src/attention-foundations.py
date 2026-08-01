#!/usr/bin/env python3
"""Chapter 8.1 attention foundations — five matplotlib frame visualizations.

Renders:
  rnn-bottleneck-states
  vector-similarity-3d-states
  token-attention-weight-states
  qkv-matrix-pipeline-states
  attention-matrix-steps

All numbers are computed in this source. Frames contain ASCII/math symbols only.
Run: tools/viz/.venv/bin/python attention-foundations.py
"""
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from mpl_toolkits.mplot3d import proj3d
import numpy as np

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import (  # noqa: E402
    CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
    PRIMARY_FILL, fig, recenter, save, sq,
)

VIZ_ROOT = Path(__file__).resolve().parent.parent / "frames"


def out(viz_id: str, state: str) -> Path:
    path = VIZ_ROOT / viz_id / f"{state}.webp"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def box(ax, x, y, w, h, label, *, face=CANVAS, edge=INK, fs=16, lw=2.4):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, joinstyle="miter", zorder=2))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            color=INK, fontsize=fs, fontweight="bold", zorder=3)


def arrow(ax, x0, y0, x1, y1, *, color=INK, lw=3, style="-|>", alpha=1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style,
                                mutation_scale=18, linewidth=lw, color=color,
                                alpha=alpha, shrinkA=2, shrinkB=2, zorder=4))


def render_rnn():
    words = ["I", "read", "the", "book", "today"]
    for state in ["stepwise", "bottleneck", "long-range"]:
        f, ax = fig()
        for i, word in enumerate(words):
            x = i * 2.05
            box(ax, x, 0, 1.25, 0.82, word, face=PRIMARY_FILL if i == 0 else CANVAS)
            arrow(ax, x + .62, .82, x + .62, 1.38, color=MUTED, lw=2.4)
            hface = ORANGE_FILL if state == "bottleneck" and i == len(words) - 1 else CANVAS
            hedge = ORANGE if state == "bottleneck" and i == len(words) - 1 else INK
            box(ax, x, 1.42, 1.25, .82, f"h{i+1}", face=hface, edge=hedge)
            if i < len(words) - 1:
                arrow(ax, x + 1.25, 1.83, x + 2.02, 1.83,
                      color=PRIMARY if state == "stepwise" else MUTED,
                      lw=3.5 if state == "stepwise" else 2.0)

        if state == "stepwise":
            ax.text(4.72, 2.9, "one token at a time", ha="center", color=PRIMARY,
                    fontsize=22, fontweight="bold")
        elif state == "bottleneck":
            arrow(ax, 8.82, 2.25, 8.82, 3.0, color=ORANGE, lw=4)
            box(ax, 7.55, 3.05, 2.55, .9, "one fixed vector", face=ORANGE_FILL,
                edge=ORANGE, fs=18, lw=3)
            ax.text(4.72, 4.45, "all history compressed into h5", ha="center",
                    color=ORANGE, fontsize=22, fontweight="bold")
        else:
            ax.plot([.62, 8.82], [2.65, 2.65], color=FAINT, linewidth=2.0,
                    linestyle=(0, (4, 4)), zorder=1)
            ax.text(4.72, 2.9, "long path", ha="center", color=MUTED,
                    fontsize=18, fontweight="bold")
            for i in range(4):
                ax.text(1.28 + i * 2.05, 1.98, "x", color=ORANGE,
                        fontsize=16, fontweight="bold", ha="center")
            ax.text(4.72, 4.0, "early information fades across many steps", ha="center",
                    color=ORANGE, fontsize=21, fontweight="bold")

        recenter(f, ax, box=(-.15, -.7, 10.2, 5.1), pad=.03)
        save(f, str(out("rnn-bottleneck-states", state)))


class Arrow3D(FancyArrowPatch):
    def __init__(self, xs, ys, zs, *args, **kwargs):
        super().__init__((0, 0), (0, 0), *args, **kwargs)
        self._verts3d = xs, ys, zs

    def do_3d_projection(self):
        xs, ys, zs = self._verts3d
        xs2, ys2, zs2 = proj3d.proj_transform(xs, ys, zs, self.axes.get_proj())
        self.set_positions((xs2[0], ys2[0]), (xs2[1], ys2[1]))
        return min(zs2)


def render_vector_similarity():
    q = np.array([.75, .48, .68])
    q = q / np.linalg.norm(q)
    keys = {
        "aligned": np.array([.78, .43, .66]),
        "orthogonal": np.array([-.48, .75, 0.0]),
        "opposite": -q,
    }
    for state, k0 in keys.items():
        k = k0 / np.linalg.norm(k0)
        score = float(q @ k)
        f = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=CANVAS)
        ax = f.add_subplot(111, projection="3d")
        ax.set_facecolor(CANVAS)
        for axis in [ax.xaxis, ax.yaxis, ax.zaxis]:
            axis.pane.fill = False
            axis.pane.set_edgecolor(FAINT)
        ax.grid(True, color=FAINT, linewidth=.8)
        ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1); ax.set_zlim(-1.1, 1.1)
        ax.set_box_aspect((1, 1, 1))
        ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1]); ax.set_zticks([-1, 0, 1])
        ax.tick_params(colors=MUTED, labelsize=10)
        ax.set_xlabel("x1", color=MUTED); ax.set_ylabel("x2", color=MUTED); ax.set_zlabel("x3", color=MUTED)

        # A sparse field of candidate key directions provides the 3-D context.
        field = np.array([[.2, -.7, .55], [-.75, -.15, .45], [.45, .75, -.15],
                          [-.3, .55, -.7], [.65, -.55, -.35]])
        for v in field:
            v = .72 * v / np.linalg.norm(v)
            a = Arrow3D([0, v[0]], [0, v[1]], [0, v[2]], mutation_scale=14,
                        lw=1.3, arrowstyle="-|>", color=FAINT, alpha=.85)
            ax.add_artist(a)

        for vec, color, label, scale in [(q, PRIMARY, "q", 1.0), (k, ORANGE, "k", .78)]:
            shown = vec * scale
            a = Arrow3D([0, shown[0]], [0, shown[1]], [0, shown[2]], mutation_scale=22,
                        lw=4.0, arrowstyle="-|>", color=color)
            ax.add_artist(a)
            offset = np.array([.05, -.05, .08]) if label == "q" else np.array([-.08, .06, -.04])
            ax.text(*(shown * 1.12 + offset), label, color=color, fontsize=22, fontweight="bold")

        ax.text2D(.03, .95, f"q · k = {score:+.2f}", transform=ax.transAxes,
                  color=INK, fontsize=24, fontweight="bold")
        ax.text2D(.03, .88, f"cos(q, k) = {score:+.2f}", transform=ax.transAxes,
                  color=MUTED, fontsize=16)
        ax.view_init(elev=24, azim=38)
        f.savefig(out("vector-similarity-3d-states", state), format="webp",
                  bbox_inches="tight", facecolor=CANVAS, dpi=110)
        plt.close(f)


def render_token_weights():
    tokens = ["The", "cat", "slept", "because", "it", "was", "tired"]
    weights_by_state = {
        "target-it": np.array([.03, .62, .07, .05, .12, .04, .07]),
        "target-tired": np.array([.02, .08, .17, .06, .18, .20, .29]),
    }
    target_by_state = {"target-it": 4, "target-tired": 6}
    for state, weights in weights_by_state.items():
        target = target_by_state[state]
        f, ax = fig()
        xs = np.arange(len(tokens)) * 1.45
        for i, (x, token, w) in enumerate(zip(xs, tokens, weights)):
            face = PRIMARY_FILL if i == target else CANVAS
            edge = PRIMARY if i == target else INK
            box(ax, x, 0, 1.12, .72, token, face=face, edge=edge, fs=14,
                lw=3 if i == target else 2.4)
            ax.add_patch(Rectangle((x, 1.0), 1.12, max(.06, w * 3.0),
                                   facecolor=ORANGE if i != target else PRIMARY,
                                   edgecolor=INK, linewidth=1.6, joinstyle="miter"))
            ax.text(x + .56, .86, f"{w:.2f}", ha="center", va="center",
                    fontsize=13, color=INK, fontweight="bold")
            if i != target:
                lw = 1.0 + 7.0 * w
                ax.plot([xs[target] + .56, x + .56], [3.85, 1.0 + max(.06, w * 3.0)],
                        color=PRIMARY, linewidth=lw, alpha=.22 + .75 * w,
                        solid_capstyle="butt", zorder=1)
        box(ax, xs[target] - .18, 3.88, 1.48, .72, f"query: {tokens[target]}",
            face=PRIMARY_FILL, edge=PRIMARY, fs=15, lw=3)
        ax.text(xs[-1] / 2 + .56, 5.2, "attention weights sum to 1.00",
                ha="center", color=INK, fontsize=22, fontweight="bold")
        recenter(f, ax, box=(-.3, -.15, xs[-1] + 1.42, 5.45), pad=.06)
        save(f, str(out("token-attention-weight-states", state)))


def draw_matrix(ax, data, x, y, *, active=False, fmt="{:.1f}", cell=.68, label=None):
    data = np.asarray(data)
    rows, cols = data.shape
    for r in range(rows):
        for c in range(cols):
            value = fmt.format(data[r, c])
            sq(ax, x + c * cell, y + (rows - 1 - r) * cell, value, s=cell,
               face=PRIMARY_FILL if active else CANVAS,
               edge=PRIMARY if active else INK, fs=12, lw=2.4)
    if label:
        ax.text(x + cols * cell / 2, y + rows * cell + .28, label, ha="center",
                color=PRIMARY if active else INK, fontsize=18, fontweight="bold")
    return cols * cell, rows * cell


def render_qkv_pipeline():
    X = np.array([[1., 0., 1.], [0., 1., 1.], [1., 1., 0.], [1., 0., 0.]])
    W = {
        "q": np.array([[1., 0.], [0., 1.], [.5, .5]]),
        "k": np.array([[.5, .5], [1., 0.], [0., 1.]]),
        "v": np.array([[1., -.5], [.5, 1.], [1., .5]]),
    }
    labels = {"q": ("W_Q", "Q"), "k": ("W_K", "K"), "v": ("W_V", "V")}
    for state in ["q", "k", "v"]:
        f, ax = fig()
        result = X @ W[state]
        draw_matrix(ax, X, .1, .35, label="X")
        ax.text(2.48, 1.72, "x", color=INK, fontsize=26, fontweight="bold", ha="center")
        draw_matrix(ax, W[state], 2.9, .7, active=True, label=labels[state][0])
        ax.text(4.75, 1.72, "=", color=INK, fontsize=26, fontweight="bold", ha="center")
        draw_matrix(ax, result, 5.15, .35, active=True, label=labels[state][1])
        ax.text(7.7, 2.7, "same X", color=MUTED, fontsize=18, fontweight="bold", ha="center")
        ax.text(7.7, 1.85, "different W", color=PRIMARY, fontsize=20, fontweight="bold", ha="center")
        ax.text(7.7, 1.0, f"role = {labels[state][1]}", color=ORANGE, fontsize=20,
                fontweight="bold", ha="center")
        recenter(f, ax, box=(-.15, -.85, 9.0, 4.3), pad=.03)
        save(f, str(out("qkv-matrix-pipeline-states", state)))


def softmax(x):
    z = x - np.max(x, axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def render_attention_steps():
    Q = np.array([[1., 0.], [0., 1.], [1., 1.]])
    K = np.array([[1., 0.], [1., 1.], [0., 1.]])
    V = np.array([[1., 0.], [0., 2.], [1., 1.]])
    scores = Q @ K.T
    scaled = scores / np.sqrt(Q.shape[1])
    weights = softmax(scaled)
    output = weights @ V
    states = {
        "scores": (scores, "Q @ K.T", "pair scores", "{:.1f}"),
        "scaled": (scaled, "/ sqrt(d)", "stable scores", "{:.2f}"),
        "weights": (weights, "softmax", "weights (row sum = 1)", "{:.2f}"),
        "output": (output, "@ V", "context vectors", "{:.2f}"),
    }
    for state, (data, operation, title, fmt) in states.items():
        f, ax = fig()
        draw_matrix(ax, data, 2.5, .65, active=True, fmt=fmt, cell=.82,
                    label=title)
        ax.text(6.45, 1.85, operation, color=ORANGE, fontsize=24,
                fontweight="bold", ha="center")
        if state == "scores":
            ax.text(6.45, 1.15, "row i asks  ·  col j answers", color=MUTED,
                    fontsize=15, ha="center")
        elif state == "scaled":
            ax.text(6.45, 1.15, "d = 2", color=MUTED, fontsize=15, ha="center")
        elif state == "weights":
            ax.text(6.45, 1.15, "[0, 1]  and  sum = 1", color=MUTED,
                    fontsize=15, ha="center")
        else:
            ax.text(6.45, 1.15, "weighted information", color=MUTED,
                    fontsize=15, ha="center")
        recenter(f, ax, box=(1.65, -.05, 8.35, 3.72), pad=.03)
        save(f, str(out("attention-matrix-steps", state)))


if __name__ == "__main__":
    render_rnn()
    render_vector_similarity()
    render_token_weights()
    render_qkv_pipeline()
    render_attention_steps()
