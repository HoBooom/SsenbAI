# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""9.5 svm-kernel-tuning-cost — `-tuning` 비교표 재현 스크립트.

nb-svm-kernel-tuning-cost-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed·탐색 격자는 ml-07-05-rbf-calibration 셀과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/svm-kernel-tuning-cost.py
"""
import numpy as np
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import balanced_accuracy_score, brier_score_loss
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# ---- ml-07-05-rbf-calibration 셀과 동일한 fixture·분할·탐색 ----
X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
base = make_pipeline(StandardScaler(), SVC(kernel="rbf"))
search = GridSearchCV(base, {"svc__C": [1, 10], "svc__gamma": ["scale", 0.01]}, cv=3,
                      scoring="balanced_accuracy", n_jobs=1).fit(X_train, y_train)
raw_score = search.best_estimator_.decision_function(X_test)
naive = (raw_score - raw_score.min()) / (raw_score.max() - raw_score.min())
model = CalibratedClassifierCV(search.best_estimator_, method="sigmoid", cv=3).fit(X_train, y_train)
probability = model.predict_proba(X_test)[:, 1]

print(f"best={search.best_params_} test={len(y_test)}행 (셀과 동일)")
print(f"brier_naive={brier_score_loss(y_test, naive):.3f} "
      f"brier_calibrated={brier_score_loss(y_test, probability):.3f} "
      "— 아래 n_bins 를 무엇으로 바꿔도 이 두 값은 그대로입니다.")
print()

header = ("n_bins", "points", "counts", "min_count", "pts_ge10", "ends_share")
print(f"{header[0]:<8}{header[1]:>7}{header[2]:>46}{header[3]:>11}{header[4]:>10}{header[5]:>12}")
for n_bins in (3, 5, 10, 20):
    true_rate, mean_pred = calibration_curve(y_test, probability, n_bins=n_bins, strategy="uniform")
    edges = np.linspace(0, 1, n_bins + 1)
    which = np.clip(np.digitize(probability, edges[1:-1]), 0, n_bins - 1)
    counts = np.bincount(which, minlength=n_bins)
    nonempty = counts[counts > 0]
    ends = int(nonempty[0] + nonempty[-1])
    print(f"{n_bins:<8}{len(mean_pred):>7}{str(nonempty.tolist()):>46}"
          f"{int(nonempty.min()):>11}{int((nonempty >= 10).sum()):>10}"
          f"{str(ends) + '/' + str(len(y_test)):>12}")
    print(f"         mean_pred={np.round(mean_pred, 3).tolist()}")
    print(f"         true_rate={np.round(true_rate, 3).tolist()}")

print()
# 모델 쪽 손잡이도 한 칸 돌려 봅니다 — 보정 방식 자체입니다.
isotonic = CalibratedClassifierCV(search.best_estimator_, method="isotonic", cv=3).fit(X_train, y_train)
p_iso = isotonic.predict_proba(X_test)[:, 1]
print(f"method=isotonic brier={brier_score_loss(y_test, p_iso):.3f} "
      f"balanced_accuracy={balanced_accuracy_score(y_test, isotonic.predict(X_test)):.3f} "
      f"서로 다른 확률값={len(np.unique(p_iso))}개")
print(f"method=sigmoid  brier={brier_score_loss(y_test, probability):.3f} "
      f"balanced_accuracy={balanced_accuracy_score(y_test, model.predict(X_test)):.3f} "
      f"서로 다른 확률값={len(np.unique(probability))}개")
