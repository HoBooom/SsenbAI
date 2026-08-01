# -*- coding: utf-8 -*-
"""ml-08-03-tree-correlation 셀 출력 이미지 재현 소스.

결정론: make_classification(random_state=5) · RandomForestClassifier(random_state=11, n_jobs=1)
· Agg · figsize/dpi 상수 · facecolor="white".
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.datasets import make_classification  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "ml-08-03-tree-correlation")
FIGSIZE = (7.2, 3.4)
DPI = 200

X, y = make_classification(
    n_samples=240, n_features=8, n_informative=4,
    n_redundant=2, flip_y=0.03, random_state=5
)
matrices = {}
for candidate_count in (1, None):
    forest = RandomForestClassifier(
        n_estimators=12, max_depth=3, max_features=candidate_count,
        random_state=11, n_jobs=1
    )
    forest.fit(X, y)
    tree_probability = np.vstack([
        tree.predict_proba(X)[:, 1] for tree in forest.estimators_
    ])
    matrices[candidate_count] = np.corrcoef(tree_probability)

fig, axes = plt.subplots(1, 2, figsize=FIGSIZE, dpi=DPI)
for ax, candidate_count in zip(axes, (1, None)):
    image = ax.imshow(matrices[candidate_count], cmap="Blues", vmin=0, vmax=1)
    ax.set_title(f"max_features={candidate_count}")
    ax.set_xlabel("tree")
axes[0].set_ylabel("tree")
fig.colorbar(image, ax=axes, shrink=0.85, label="prediction correlation")
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "sklearn-1.webp"), dpi=DPI, facecolor="white")
