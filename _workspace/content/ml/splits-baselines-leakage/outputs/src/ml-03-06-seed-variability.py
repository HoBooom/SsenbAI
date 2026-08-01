"""셀 출력 재현 소스 — ml-03-06-seed-variability (계약 §5).

산출: outputs/ml-03-06-seed-variability/sklearn-1.webp  (1200×640, dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.
난수는 사전에 정한 seed 0~9(분할·forest 공용)로 고정 — 추가 난수 없음.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

FIGSIZE = (6.0, 3.2)
DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-03-06-seed-variability" / "sklearn-1.webp"

X, y = load_breast_cancer(return_X_y=True)
seeds = list(range(10))
scores = []
for seed in seeds:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=seed
    )
    model = RandomForestClassifier(
        n_estimators=80, max_depth=4, random_state=seed, n_jobs=1
    ).fit(X_train, y_train)
    scores.append(accuracy_score(y_test, model.predict(X_test)))

fig, ax = plt.subplots(figsize=FIGSIZE)
ax.axhspan(np.mean(scores) - np.std(scores), np.mean(scores) + np.std(scores),
           color="tab:red", alpha=0.12, label="mean ± 1 std")
ax.axhline(np.mean(scores), color="tab:red", linewidth=1)
ax.scatter(seeds, scores, zorder=3)
ax.set_xlabel("seed")
ax.set_ylabel("test accuracy")
ax.set_xticks(seeds)
ax.legend(fontsize=8)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT} ({FIGSIZE[0] * DPI:.0f}x{FIGSIZE[1] * DPI:.0f})")
