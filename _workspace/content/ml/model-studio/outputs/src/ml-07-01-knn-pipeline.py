"""셀 출력 재현 소스 — ml-07-01-knn-pipeline (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-01-knn-pipeline/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-01-knn-pipeline" / "sklearn-1.webp"

import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
# split이 먼저입니다. 이 줄 위에는 X를 건드리는 fit이 하나도 없어야 합니다.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# scaler를 Pipeline 안에 넣으면 fit 범위가 train으로 고정됩니다 — 잊어버릴 자리가 없어집니다.
model = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5, weights="distance"))
model.fit(X_train, y_train)
prediction = model.predict(X_test)

print("rows", len(y_train), len(y_test))
print("accuracy", f"{accuracy_score(y_test, prediction):.3f}")
# 클래스가 기울어 있으므로 accuracy 옆에 balanced_accuracy를 같이 둡니다.
print("balanced_accuracy", f"{balanced_accuracy_score(y_test, prediction):.3f}")
matrix = confusion_matrix(y_test, prediction)
print("confusion", matrix.tolist())
# 두 종류의 틀림은 비용이 다릅니다. 합계 한 줄로 접지 않고 따로 셉니다.
print("false_negative", int(matrix[1, 0]), "false_positive", int(matrix[0, 1]))

fig, ax = plt.subplots(figsize=(4.2, 3.6))
ax.imshow(matrix, cmap="Blues")
for i in range(2):
    for j in range(2):
        ax.text(j, i, int(matrix[i, j]), ha="center", va="center",
                color="white" if matrix[i, j] > matrix.max() / 2 else "black")
ax.set_xticks([0, 1], ["pred 0", "pred 1"])
ax.set_yticks([0, 1], ["true 0", "true 1"])
ax.set_xlabel("prediction")
ax.set_ylabel("true label")
ax.set_title("kNN (k=5, distance) on 114 test rows")
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
