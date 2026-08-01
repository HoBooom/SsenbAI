"""셀 출력 재현 소스 — ml-03-06-learning-curve (계약 §5).

산출: outputs/ml-03-06-learning-curve/sklearn-1.webp  (1200×720, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.
난수는 learning_curve(random_state=42)·LogisticRegression(random_state=42)로 고정.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import learning_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FIGSIZE = (6.0, 3.6)
DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-03-06-learning-curve" / "sklearn-1.webp"

X, y = load_breast_cancer(return_X_y=True)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=42))
sizes, train_scores, valid_scores = learning_curve(
    model, X, y, train_sizes=[0.2, 0.5, 1.0], cv=5, scoring="accuracy",
    shuffle=True, random_state=42, n_jobs=1,
)
curve = pd.DataFrame({
    "n_train": sizes,
    "train": train_scores.mean(axis=1),
    "valid": valid_scores.mean(axis=1),
})

fig, ax = plt.subplots(figsize=FIGSIZE)
ax.plot(curve["n_train"], curve["train"], marker="o", label="train")
ax.plot(curve["n_train"], curve["valid"], marker="o", label="validation")
ax.fill_between(curve["n_train"], curve["valid"], curve["train"], alpha=0.15)
ax.set_xlabel("train size")
ax.set_ylabel("accuracy")
ax.legend()
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT} ({FIGSIZE[0] * DPI:.0f}x{FIGSIZE[1] * DPI:.0f})")
