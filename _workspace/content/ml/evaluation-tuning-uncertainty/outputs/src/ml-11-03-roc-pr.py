"""셀 출력 재현 소스 — ml-11-03-roc-pr (계약 §5).

산출: outputs/ml-11-03-roc-pr/sklearn-1.webp  (1680x720, dpi=200)
셀의 full_solution과 동일한 계산·동일한 플롯이며, plt.show() 대신 savefig로 굽는다.
난수는 셀과 같은 고정 시드를 쓴다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 백엔드 고정(계약 §5.1)

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# 양성 5%짜리 불균형 cohort입니다. 곡선 두 개가 갈리는 것은 이 희귀함 때문입니다.
X, y = make_classification(
    n_samples=2000, n_features=8, n_informative=4,
    n_redundant=1, weights=[0.95, 0.05], random_state=7,
)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.4, stratify=y, random_state=2
)
# 스케일러는 Pipeline 안에 둡니다. 밖에서 fit하면 test 분포가 train으로 샙니다.
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500, random_state=0))
model.fit(X_train, y_train)
probability = model.predict_proba(X_test)[:, 1]

fpr, tpr, _ = roc_curve(y_test, probability)
precision, recall, _ = precision_recall_curve(y_test, probability)
prevalence = y_test.mean()
print(f"prevalence={prevalence:.3f} positives={int(y_test.sum())} negatives={int((1 - y_test).sum())}")
print(f"roc_auc={roc_auc_score(y_test, probability):.3f}")
# PR의 무정보 기준선은 유병률입니다. 이 값을 함께 적지 않으면 AP는 읽을 수 없습니다.
print(f"average_precision={average_precision_score(y_test, probability):.3f} (baseline={prevalence:.3f})")

# 비율만 보면 안 되는 이유 — FPR 1%도 음성 모집단이 크면 큰 절대 건수가 됩니다.
index = int(np.searchsorted(fpr, 0.01, side="right") - 1)
print(f"at fpr={fpr[index]:.3f}: tpr={tpr[index]:.3f} false_positives={round(fpr[index] * (1 - y_test).sum())}")

fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6))
axes[0].plot(fpr, tpr, color="tab:blue")
axes[0].plot([0, 1], [0, 1], linestyle="--", color="gray", linewidth=1)
axes[0].set_xlabel("FPR")
axes[0].set_ylabel("TPR")
axes[0].set_title("ROC")
axes[1].plot(recall, precision, color="tab:orange")
axes[1].axhline(prevalence, linestyle="--", color="gray", linewidth=1)
axes[1].set_xlabel("recall")
axes[1].set_ylabel("precision")
axes[1].set_title("PR (dashed = prevalence)")
axes[1].set_ylim(0, 1)
plt.tight_layout()

OUT = Path(__file__).resolve().parents[1] / "ml-11-03-roc-pr" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT}")
