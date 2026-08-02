# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 (tools/viz/.venv)
"""6.1 `-tuning` 판정 근거 — 이 절에는 `-tuning` 셀을 만들지 않았습니다.

nb-06-01-reading 말미의 한 문단이 인용하는 수치를 찍습니다.
후보는 실습 ①의 `w`·`b`와 실습 ②의 `LinearRegression(fit_intercept=...)` 둘이었습니다.
실행: tools/viz/.venv/bin/python outputs/tuning/06-01.py
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

print("=== 실습 ① — w·b를 옮기면 다섯 예측이 함께 움직입니다 ===")
cement = np.array([540.0, 427.5, 439.0, 362.6, 286.3])
for w, b in ((0.10, 10.0), (0.12, 10.0), (0.14, 10.0)):
    print(f"  w={w} b={b} pred {np.round(w * cement + b, 2).tolist()}")
print("  이 셀에는 y가 없습니다 — 셋 중 어느 줄이 나은지 재 줄 값이 화면에 없습니다.")

print("\n=== 실습 ② — fit_intercept만이 유일한 fit 인자입니다 ===")
rows = np.array([
    [540.0, 162.0, 28, 79.986111], [427.5, 228.0, 90, 41.542997],
    [439.0, 186.0, 3, 39.300132], [362.6, 164.9, 28, 71.298713],
    [286.3, 144.7, 91, 76.800732], [166.09, 176.46, 100, 33.543007],
    [212.0, 159.0, 100, 47.815161], [295.71, 171.54, 100, 52.041648],
])
X, y = rows[:, :3], rows[:, 3]
for fit_intercept in (True, False):
    model = LinearRegression(fit_intercept=fit_intercept).fit(X, y)
    print(f"  fit_intercept={fit_intercept!s:5} coef {np.round(model.coef_, 4).tolist()} "
          f"intercept {model.intercept_:.4f} "
          f"train_rmse {mean_squared_error(y, model.predict(X)) ** 0.5:.4f}")
