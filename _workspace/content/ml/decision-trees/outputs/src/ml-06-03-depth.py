"""셀 출력 재현 소스 — ml-06-03-depth (계약 §5).

산출: outputs/ml-06-03-depth/sklearn-1.webp  (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-06-03-depth" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = make_classification(n_samples=240, n_features=6, n_informative=3, n_redundant=0,
                           flip_y=0.08, class_sep=0.8, random_state=42)
# test는 마지막 보고용입니다. 후보를 고르는 데는 쓰지 않습니다.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, stratify=y, random_state=42)

depths = [1, 3, None]
train_scores, cv_means, test_scores, node_counts = [], [], [], []
for depth in depths:
    model = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(X_train, y_train)
    # 고르는 근거는 train 안에서 만든 5-fold 교차검증입니다.
    cv = cross_val_score(DecisionTreeClassifier(max_depth=depth, random_state=42),
                         X_train, y_train, cv=5).mean()
    train_scores.append(model.score(X_train, y_train))
    cv_means.append(cv)
    test_scores.append(model.score(X_test, y_test))
    node_counts.append(model.tree_.node_count)
    print(f"depth={str(depth):<4} nodes={model.tree_.node_count:>2} "
          f"train={train_scores[-1]:.3f} cv={cv:.3f} test={test_scores[-1]:.3f}")

# 선택은 cv_means 에서만 뽑습니다. test_scores 는 이 줄에 들어오지 않습니다.
best_depth = depths[int(np.argmax(cv_means))]
print(f"chosen depth={best_depth} by cv={max(cv_means):.3f}")
print(f"train-test gap at depth=None {train_scores[-1] - test_scores[-1]:.3f}")

pos = np.arange(len(depths))
fig, ax = plt.subplots(figsize=(6.8, 3.4))
ax.bar(pos - 0.26, train_scores, width=0.25, color="tab:blue", label="train")
ax.bar(pos, cv_means, width=0.25, color="tab:orange", label="cv (train 5-fold)")
ax.bar(pos + 0.26, test_scores, width=0.25, color="tab:green", label="test")
ax.set_xticks(pos)
ax.set_xticklabels([f"depth={d}\nnodes={n}" for d, n in zip(depths, node_counts)])
ax.set_ylabel("accuracy")
ax.set_ylim(0, 1.25)
ax.legend(loc="upper center", ncol=3)
plt.tight_layout()

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
