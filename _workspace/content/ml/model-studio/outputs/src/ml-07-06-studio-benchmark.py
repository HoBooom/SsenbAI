"""셀 출력 재현 소스 — ml-07-06-studio-benchmark (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-06-studio-benchmark/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-06-studio-benchmark" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = load_breast_cancer(return_X_y=True)
# 세 후보가 같은 fold를 보게 cv 객체를 먼저 하나 만듭니다. 이 줄이 비교의 전제입니다.
cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)
models = {
    "kNN": make_pipeline(StandardScaler(), KNeighborsClassifier(5)),
    "GaussianNB": GaussianNB(),          # 스케일 불변이라 Pipeline이 필요 없습니다
    "RBF_SVM": make_pipeline(StandardScaler(), SVC(C=1.0, gamma="scale")),
}

folds, rows = {}, []
for name, model in models.items():
    score = cross_val_score(model, X, y, cv=cv, scoring="balanced_accuracy")
    folds[name] = score
    rows.append([name, *np.round(score, 3).tolist(), f"{score.mean():.3f}", f"{score.std():.3f}"])

table = pd.DataFrame(rows, columns=["model", "fold1", "fold2", "fold3", "fold4", "mean", "spread"])
print(table.to_string(index=False))

order = sorted(folds, key=lambda k: folds[k].mean(), reverse=True)
gap = folds[order[0]].mean() - folds[order[1]].mean()
print("rank", order)
# 1·2등 차이를 1등의 fold 흔들림과 견줍니다. 작으면 점수만으로 고르지 않습니다.
print("gap_1_2", f"{gap:.3f}", "spread_of_top", f"{folds[order[0]].std():.3f}",
      "separable", bool(gap > folds[order[0]].std()))

fig, ax = plt.subplots(figsize=(6.4, 3.2))
for i, name in enumerate(models):
    ax.plot([i] * 4, folds[name], "o", color="tab:blue", alpha=0.7)
    ax.plot(i, folds[name].mean(), "_", color="tab:orange", markersize=28, markeredgewidth=2)
ax.set_xticks(range(len(models)), list(models))
ax.set_ylabel("balanced accuracy")
ax.set_title("4 folds per model (orange = mean)")
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
