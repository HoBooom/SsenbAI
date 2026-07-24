"""6.3 V1 · depth-region-mosaic — deeper trees carve space into smaller rectangles.
Deterministic 2D synthetic set (fixed seed); DecisionTree at depth 1, 3, unlimited.
Axis-parallel decision regions shaded. Three states. ASCII text only.
"""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.tree import DecisionTreeClassifier
from matplotlib.colors import ListedColormap
from _dtviz import plot, save, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

X, y = make_classification(n_samples=120, n_features=2, n_informative=2, n_redundant=0,
                           n_clusters_per_class=1, flip_y=0.10, class_sep=1.0, random_state=7)
CMAP = ListedColormap(["#ffffff", PRIMARY_FILL])
x_min, x_max = X[:, 0].min() - 0.4, X[:, 0].max() + 0.4
y_min, y_max = X[:, 1].min() - 0.4, X[:, 1].max() + 0.4
xx, yy = np.meshgrid(np.linspace(x_min, x_max, 300), np.linspace(y_min, y_max, 300))


def _state(depth, sid):
    m = DecisionTreeClassifier(max_depth=depth, random_state=7).fit(X, y)
    Z = m.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    fig, ax = plot()
    ax.contourf(xx, yy, Z, alpha=0.55, cmap=CMAP, zorder=0)
    ax.contour(xx, yy, Z, colors=[PRIMARY], linewidths=1.4, zorder=1)
    for cls, mk in ((0, "o"), (1, "s")):
        pts = X[y == cls]
        ax.scatter(pts[:, 0], pts[:, 1], s=55, marker=mk, zorder=3, linewidth=1.4,
                   facecolor=("white" if cls == 0 else PRIMARY),
                   edgecolor=(INK if cls == 0 else PRIMARY))
    dtxt = "unlimited" if depth is None else f"{depth}"
    ax.set_title(f"max_depth = {dtxt}   ->   leaves = {m.get_n_leaves()},  nodes = {m.tree_.node_count}",
                 fontsize=16, color=INK)
    ax.set_xlabel("feature 1", fontsize=16, color=INK)
    ax.set_ylabel("feature 2", fontsize=16, color=INK)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    save(fig, "depth-region-mosaic", sid)


def render():
    _state(1, "depth-1")
    _state(3, "depth-3")
    _state(None, "unlimited")


if __name__ == "__main__":
    render()
