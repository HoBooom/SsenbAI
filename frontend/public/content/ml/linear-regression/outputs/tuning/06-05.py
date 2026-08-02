# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 (tools/viz/.venv)
"""6.5 `-tuning` 재현 재현 — nb-06-05-tuning의 표를 그대로 찍습니다.

ml-04-05-collinearity-jitter와 같은 20행·같은 binder 열·같은 교란
(`np.linspace(-0.01, 0.01, 20)`)에서, 셀에 적혀 있지 않은 자리인
규제 계수 alpha만 바꿉니다. 비교 기준으로 binder 열을 아예 뺀 적합도 함께 찍습니다.
실행: tools/viz/.venv/bin/python outputs/tuning/06-05.py
"""
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge

rows = np.array([
    [540, 0, 0, 79.986111], [427.5, 47.5, 0, 41.542997], [439, 177, 0, 39.300132],
    [362.6, 189, 0, 71.298713], [286.3, 200.9, 0, 76.800732], [166.09, 0, 163.27, 33.543007],
    [212, 0, 124.78, 47.815161], [295.71, 0, 95.64, 52.041648], [277.19, 97.82, 24.46, 66.824014],
    [285, 190, 0, 53.579180], [178.03, 129.8, 118.6, 48.587374], [387, 20, 94, 45.898417],
    [393, 0, 0, 39.604880], [181.9, 272.8, 0, 12.372647], [236, 0, 0, 9.990507],
    [236, 157, 0, 20.416074], [141.3, 212, 0, 39.662107], [350, 0, 0, 29.978416],
    [393, 0, 0, 48.794217], [156, 243, 0, 37.362704],
], dtype=float)
base, y = rows[:, :3], rows[:, 3]
binder = base.sum(axis=1, keepdims=True)
X_jitter = np.c_[base, binder + np.linspace(-0.01, 0.01, len(base))[:, None]]


def rmse(model, X):
    return float(np.sqrt(np.mean((y - model.predict(X)) ** 2)))


print("=== 교란된 binder 열이 그대로 있는 채로 alpha만 돌립니다 ===")
print("| alpha | |coef| 최댓값 | binder 계수 | train RMSE |")
for alpha in (0, 0.01, 1.0):
    model = LinearRegression() if alpha == 0 else Ridge(alpha=alpha)
    model.fit(X_jitter, y)
    coefficients = np.round(model.coef_, 3).tolist()
    print(f"| {alpha} | {np.max(np.abs(model.coef_)):.3f} | {coefficients[3]} "
          f"| {rmse(model, X_jitter):.3f} |   coef {coefficients}")

print("\n=== 비교 기준 — binder 열을 아예 뺀 적합(이 절이 말하는 처방) ===")
dropped = LinearRegression().fit(base, y)
print(f"coef {np.round(dropped.coef_, 3).tolist()} "
      f"train RMSE {float(np.sqrt(np.mean((y - dropped.predict(base)) ** 2))):.3f}")

print("\n=== alpha를 더 올려도 계수는 그 자리에서 멈춥니다 ===")
for alpha in (10.0, 100.0, 1000.0):
    model = Ridge(alpha=alpha).fit(X_jitter, y)
    print(f"alpha {alpha} coef {np.round(model.coef_, 3).tolist()} "
          f"train RMSE {rmse(model, X_jitter):.3f}")
