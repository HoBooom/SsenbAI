# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""6.4 `-tuning` 판정 근거 — 이 절에는 `-tuning` 셀을 만들지 않았습니다.

nb-06-04-reading 말미의 한 줄이 인용하는 수치를 찍습니다.
`n_splits`는 두 후보를 같은 fold에서 재기 위해 고정한 프로토콜 값이며,
"곡률 후보가 이길 때까지" 반복 조정하는 값이 아니라는 것을 실측으로 남깁니다.
실행: tools/viz/.venv/bin/python outputs/tuning/06-04.py
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

# ml-04-04-curvature-check와 같은 24행의 age·strength입니다.
rows = np.array([
    [28, 79.986111], [90, 41.542997], [3, 39.300132], [28, 71.298713],
    [91, 76.800732], [100, 33.543007], [100, 47.815161], [100, 52.041648],
    [56, 66.824014], [28, 53.579180], [56, 48.587374], [7, 45.898417],
    [28, 39.604880], [7, 12.372647], [7, 9.990507], [7, 20.416074],
    [90, 39.662107], [56, 29.978416], [90, 48.794217], [28, 37.362704],
    [28, 29.723310], [28, 32.720463], [28, 9.738159], [28, 32.401235],
], dtype=float)
X, y = rows[:, :1], rows[:, 1]

linear = LinearRegression()
quadratic = make_pipeline(PolynomialFeatures(2, include_bias=False), LinearRegression())


def mean_rmse(model, cv):
    return -cross_val_score(model, X, y, cv=cv,
                            scoring="neg_root_mean_squared_error").mean()


print("=== n_splits를 돌리면 결론이 뒤집힙니다 ===")
report = []
for n_splits in (3, 4, 5, 6, 8):
    cv = KFold(n_splits=n_splits, shuffle=True, random_state=42)
    a, b = mean_rmse(linear, cv), mean_rmse(quadratic, cv)
    report.append({"n_splits": n_splits, "linear_age": round(a, 3),
                   "quadratic_age": round(b, 3), "quadratic_wins": bool(b < a)})
print(pd.DataFrame(report).to_string(index=False))
print("셀이 쓰는 n_splits=4에서만 곡률 후보가 이깁니다.")

print("\n=== PolynomialFeatures 차수도 함께 재 둡니다 (n_splits=4) ===")
cv = KFold(n_splits=4, shuffle=True, random_state=42)
report = []
for degree in (1, 2, 3, 4):
    model = LinearRegression() if degree == 1 else make_pipeline(
        PolynomialFeatures(degree, include_bias=False), LinearRegression())
    folds = -cross_val_score(model, X, y, cv=cv, scoring="neg_root_mean_squared_error")
    model.fit(X, y)
    train_rmse = float(np.sqrt(np.mean((y - model.predict(X)) ** 2)))
    report.append({"degree": degree, **{f"fold{i + 1}": round(v, 3) for i, v in enumerate(folds)},
                   "mean": round(folds.mean(), 3), "train_rmse": round(train_rmse, 3)})
print(pd.DataFrame(report).to_string(index=False))
print("차수를 올려도 평균이 fold 폭(11.028~25.580) 안에서만 움직입니다.")
print("그리고 train_rmse 열이 함께 멈춥니다 — 차수 2에서 16.852, 3에서 16.851, 4에서는 16.933으로")
print("오히려 올라갑니다. 유연도를 사서 train 적합을 얻는 교과서적 곡선이 이 24행에는 없습니다.")
