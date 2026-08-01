"""셀 출력 재현 소스 — ml-07-04-linear-margin (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-04-linear-margin/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-04-linear-margin" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# SVM은 내적으로 계산합니다 — 열 단위가 다르면 margin의 의미가 열마다 달라집니다.
model = make_pipeline(StandardScaler(), SVC(kernel="linear", C=1.0)).fit(X_train, y_train)
prediction = model.predict(X_test)
svc = model[-1]

# 경계를 붙잡고 있는 행만 support vector로 남습니다. 나머지 423행은 경계에 영향을 주지 않습니다.
print("train_rows", len(y_train), "support_per_class", svc.n_support_.tolist(), "support_total", len(svc.support_))
print("accuracy", f"{accuracy_score(y_test, prediction):.3f}")
# w의 길이가 짧을수록 여유가 넓습니다. 1/||w||는 손으로 검산 가능한 margin 대리값입니다.
print("margin_proxy", f"{1 / np.linalg.norm(svc.coef_):.3f}")

# 점수의 절댓값이 1보다 작은 행이 margin 안쪽입니다 — 이 띠가 다음 절의 C 이야기로 이어집니다.
score = model.decision_function(X_test)
inside = int((np.abs(score) < 1).sum())
print("test_inside_margin", inside, "of", len(score))

fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.2))
for ax, (lo, hi), title in zip(axes, ((-42, 12), (-3, 3)), ("all 114 test rows", "zoom: the margin band")):
    for label, color in ((0, "tab:blue"), (1, "tab:orange")):
        ax.hist(score[y_test == label], bins=np.linspace(lo, hi, 40), alpha=0.7, color=color, label=f"true {label}")
    ax.axvline(0.0, color="black", linewidth=1.0)
    for edge in (-1.0, 1.0):
        ax.axvline(edge, color="gray", linestyle="--", linewidth=0.8)
    ax.set_xlim(lo, hi)
    ax.set_xlabel("decision_function score")
    ax.set_title(title)
axes[0].set_ylabel("test rows")
axes[0].legend()
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
