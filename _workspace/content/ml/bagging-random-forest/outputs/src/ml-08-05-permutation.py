# -*- coding: utf-8 -*-
"""ml-08-05-permutation 셀 출력 이미지 재현 소스.

결정론: make_classification(random_state=0) · default_rng(0) · train_test_split(random_state=0)
· RandomForestClassifier(random_state=0, n_jobs=1) · permutation_importance(random_state=0, n_jobs=1)
· Agg · figsize/dpi 상수 · facecolor="white".
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.datasets import make_classification  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402
from sklearn.inspection import permutation_importance  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "ml-08-05-permutation")
FIGSIZE = (6.8, 3.4)
DPI = 200

X, y = make_classification(
    n_samples=400, n_features=4, n_informative=2,
    n_redundant=0, shuffle=False, random_state=0
)
rng = np.random.default_rng(0)
noise_id = rng.permutation(np.arange(X.shape[0]))
X_augmented = np.column_stack([X, noise_id])
names = ["signal_0", "signal_1", "noise_0", "noise_1", "random_id"]
X_train, X_test, y_train, y_test = train_test_split(
    X_augmented, y, test_size=0.35, stratify=y, random_state=0
)
forest = RandomForestClassifier(
    n_estimators=120, max_depth=None, random_state=0, n_jobs=1
)
forest.fit(X_train, y_train)
result = permutation_importance(
    forest, X_test, y_test,
    n_repeats=10, random_state=0, n_jobs=1, scoring="accuracy"
)

order = np.argsort(forest.feature_importances_)[::-1]
positions = np.arange(len(names))
fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
ax.bar(positions - 0.2, forest.feature_importances_[order], width=0.4, label="train MDI")
ax.bar(positions + 0.2, result.importances_mean[order], width=0.4,
       yerr=result.importances_std[order], capsize=3, label="held-out permutation")
ax.axhline(0.0, linewidth=0.8, color="gray")
ax.set_xticks(positions)
ax.set_xticklabels([names[i] for i in order], rotation=15)
ax.set_ylabel("importance")
ax.legend(loc="upper right")
plt.tight_layout()
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "sklearn-1.webp"), dpi=DPI, facecolor="white")
