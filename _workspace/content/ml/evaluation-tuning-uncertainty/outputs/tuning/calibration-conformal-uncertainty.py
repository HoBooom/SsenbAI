"""5.8 calibration-conformal-uncertainty — `-tuning` 비교표 재현 스크립트.

nb-calibration-conformal-uncertainty-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed·기본 모델은 ml-11-06-calibration 셀과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/calibration-conformal-uncertainty.py
"""
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

# ---- ml-11-06-calibration 셀과 동일한 fixture·분할·기본 모델 ----
X, y = make_classification(
    n_samples=3000, n_features=10, n_informative=5,
    n_redundant=2, weights=[0.75, 0.25], random_state=17,
)
X_fit, X_rest, y_fit, y_rest = train_test_split(X, y, test_size=0.5, stratify=y, random_state=9)
X_calibration, X_test, y_calibration, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=3)

rng = np.random.default_rng(0)
positive = np.flatnonzero(y_fit == 1)
negative = rng.choice(np.flatnonzero(y_fit == 0), size=len(positive), replace=False)
balanced = np.concatenate([positive, negative])
base = RandomForestClassifier(n_estimators=60, max_depth=6, random_state=0, n_jobs=1)
base.fit(X_fit[balanced], y_fit[balanced])

print(f"calibration rows={len(y_calibration)} test rows={len(y_test)} "
      f"test prevalence={y_test.mean():.3f}")
print()


def summarize(probability):
    return (probability.mean(), brier_score_loss(y_test, probability),
            roc_auc_score(y_test, probability), len(np.unique(np.round(probability, 4))))


def calibrated_probability(method, rows=None):
    index = slice(None) if rows is None else slice(0, rows)
    model = CalibratedClassifierCV(FrozenEstimator(base), method=method)
    model.fit(X_calibration[index], y_calibration[index])
    return model.predict_proba(X_test)[:, 1]


# ---- 표: 보정 매핑의 유연도 손잡이 (calibration 750행 전부 사용) ----
raw = base.predict_proba(X_test)[:, 1]
print("setting     mean_p   brier     auc  distinct_p")
rows = [("none", raw), ("sigmoid", calibrated_probability("sigmoid")),
        ("isotonic", calibrated_probability("isotonic"))]
for name, probability in rows:
    mean_p, brier, auc, distinct = summarize(probability)
    print(f"{name:<10}{mean_p:>8.3f}{brier:>8.3f}{auc:>8.3f}{distinct:>12}")
print()

# ---- 표 밖에서 인용하는 값: 보정 행 수를 줄이면 두 매핑이 갈립니다 ----
print("calibration_rows  sigmoid_brier  isotonic_brier")
for rows_used in (100, 250, 750):
    sigmoid_brier = brier_score_loss(y_test, calibrated_probability("sigmoid", rows_used))
    isotonic_brier = brier_score_loss(y_test, calibrated_probability("isotonic", rows_used))
    print(f"{rows_used:<18}{sigmoid_brier:>13.3f}{isotonic_brier:>16.3f}")
print()

# ---- 표 밖에서 인용하는 값: 기본 모델 깊이는 전부 좋아지기만 합니다(손잡이 아님) ----
print("base_max_depth   raw_brier  calibrated_brier     auc")
for depth in (3, 6, 12):
    model = RandomForestClassifier(n_estimators=60, max_depth=depth, random_state=0, n_jobs=1)
    model.fit(X_fit[balanced], y_fit[balanced])
    raw_depth = model.predict_proba(X_test)[:, 1]
    calibrator = CalibratedClassifierCV(FrozenEstimator(model), method="sigmoid")
    calibrator.fit(X_calibration, y_calibration)
    adjusted = calibrator.predict_proba(X_test)[:, 1]
    print(f"{str(depth):<17}{brier_score_loss(y_test, raw_depth):>9.3f}"
          f"{brier_score_loss(y_test, adjusted):>18.3f}{roc_auc_score(y_test, adjusted):>8.3f}")
