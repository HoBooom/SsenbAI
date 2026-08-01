"""셀 출력 재현 소스 — ml-11-06-calibration (계약 §5).

산출: outputs/ml-11-06-calibration/sklearn-1.webp  (1080x840, dpi=200)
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
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

X, y = make_classification(
    n_samples=3000, n_features=10, n_informative=5,
    n_redundant=2, weights=[0.75, 0.25], random_state=17,
)
# 보정도 학습입니다. 그래서 기본 모델·보정기·평가가 서로 다른 행을 씁니다.
X_fit, X_rest, y_fit, y_rest = train_test_split(X, y, test_size=0.5, stratify=y, random_state=9)
X_calibration, X_test, y_calibration, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=3
)

# 불균형이 부담스러워 양성:음성을 1:1로 맞춰 학습했습니다. 아주 흔한 선택입니다.
# 대신 모델이 배운 '기본 확률'이 0.5가 되어 실제 유병률 0.25와 어긋납니다.
rng = np.random.default_rng(0)
positive = np.flatnonzero(y_fit == 1)
negative = rng.choice(np.flatnonzero(y_fit == 0), size=len(positive), replace=False)
balanced = np.concatenate([positive, negative])
base = RandomForestClassifier(n_estimators=60, max_depth=6, random_state=0, n_jobs=1)
base.fit(X_fit[balanced], y_fit[balanced])
raw = base.predict_proba(X_test)[:, 1]

# FrozenEstimator로 감싸면 기본 모델을 다시 학습하지 않고 score→확률 매핑만 배웁니다.
calibrated = CalibratedClassifierCV(FrozenEstimator(base), method="sigmoid")
calibrated.fit(X_calibration, y_calibration)
adjusted = calibrated.predict_proba(X_test)[:, 1]

print(f"train rows={len(balanced)} (1:1) | calibration rows={len(y_calibration)} | test prevalence={y_test.mean():.3f}")
# 보정은 순위를 건드리지 않고 확률 '크기'만 옮깁니다 — AUC는 그대로, Brier만 내려갑니다.
print(f"raw       : mean={raw.mean():.3f} brier={brier_score_loss(y_test, raw):.3f} auc={roc_auc_score(y_test, raw):.3f}")
print(f"calibrated: mean={adjusted.mean():.3f} brier={brier_score_loss(y_test, adjusted):.3f} auc={roc_auc_score(y_test, adjusted):.3f}")

# reliability의 점 하나 = (그 bin의 평균 예측, 그 bin의 실제 양성률)입니다.
raw_observed, raw_predicted = calibration_curve(y_test, raw, n_bins=6, strategy="quantile")
adjusted_observed, adjusted_predicted = calibration_curve(y_test, adjusted, n_bins=6, strategy="quantile")
for predicted, observed in zip(raw_predicted, raw_observed):
    print(f"raw bin: predicted={predicted:.2f} observed={observed:.2f}")

fig, ax = plt.subplots(figsize=(5.4, 4.2))
ax.plot([0, 1], [0, 1], linestyle="--", color="gray", linewidth=1, label="perfect")
ax.plot(raw_predicted, raw_observed, marker="o", color="tab:red", label="raw (trained 1:1)")
ax.plot(adjusted_predicted, adjusted_observed, marker="s", color="tab:blue", label="calibrated")
ax.set_xlabel("mean predicted probability")
ax.set_ylabel("observed frequency")
ax.legend(fontsize=8)
plt.tight_layout()

OUT = Path(__file__).resolve().parents[1] / "ml-11-06-calibration" / "sklearn-1.webp"
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor="white")  # bbox_inches="tight" 금지(크기 흔들림)
print(f"wrote {OUT}")
