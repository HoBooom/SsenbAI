"""셀 출력 재현 소스 — ml-07-05-rbf-calibration (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-05-rbf-calibration/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-05-rbf-calibration" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import balanced_accuracy_score, brier_score_loss
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# C·gamma는 train 안의 CV에서만 고릅니다. test는 이 셀에서 두 번 이후로 등장하지 않습니다.
base = make_pipeline(StandardScaler(), SVC(kernel="rbf"))
search = GridSearchCV(base, {"svc__C": [1, 10], "svc__gamma": ["scale", 0.01]}, cv=3,
                      scoring="balanced_accuracy", n_jobs=1).fit(X_train, y_train)
print("best", search.best_params_, "cv_score", f"{search.best_score_:.3f}")

# 흔한 오답 — decision score를 min-max로 눌러 확률이라 부릅니다. 범위만 0~1이 됩니다.
raw_score = search.best_estimator_.decision_function(X_test)
naive = (raw_score - raw_score.min()) / (raw_score.max() - raw_score.min())

# 제대로 된 방법 — 별도 fold에서 점수→확률 사상을 학습합니다.
model = CalibratedClassifierCV(search.best_estimator_, method="sigmoid", cv=3).fit(X_train, y_train)
probability = model.predict_proba(X_test)[:, 1]
prediction = model.predict(X_test)

print("balanced_accuracy", f"{balanced_accuracy_score(y_test, prediction):.3f}")
# Brier는 낮을수록 좋습니다. 두 값을 나란히 두어야 '보정했다'는 말이 검증됩니다.
print("brier_naive", f"{brier_score_loss(y_test, naive):.3f}", "brier_calibrated", f"{brier_score_loss(y_test, probability):.3f}")
print("prob_range", [round(float(probability.min()), 3), round(float(probability.max()), 3)])

fig, ax = plt.subplots(figsize=(5.2, 4.0))
ax.plot([0, 1], [0, 1], "--", color="gray", linewidth=0.8, label="perfect")
for values, label, color in ((naive, "min-max score", "tab:blue"), (probability, "sigmoid calibrated", "tab:orange")):
    true_rate, mean_pred = calibration_curve(y_test, values, n_bins=5, strategy="uniform")
    ax.plot(mean_pred, true_rate, "o-", color=color, label=label)
ax.set_xlabel("predicted probability")
ax.set_ylabel("observed positive rate")
ax.legend(loc="upper left")
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
