# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 (tools/viz/.venv)
"""6.2 `-tuning` 판정 근거 — 이 절에는 `-tuning` 셀을 만들지 않았습니다.

nb-06-02-reading 말미의 한 문단이 인용하는 수치를 찍습니다.
후보는 기준선 자체(mean / median)와 손 규칙의 `w`·`b`였습니다.
`w`·`b`를 채점하는 그 10행 위에서 격자로 고르면 어떻게 되는지까지 재 둡니다.
실행: tools/viz/.venv/bin/python outputs/tuning/06-02.py
"""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

cement = np.array([540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71, 277.19, 285.0])
y = np.array([79.986111, 41.542997, 39.300132, 71.298713, 76.800732,
              33.543007, 47.815161, 52.041648, 66.824014, 53.579180])

print("=== 기준선을 바꿔 봅니다 ===")
for name, prediction in {
    "mean": np.full_like(y, y.mean()),
    "median": np.full_like(y, float(np.median(y))),
    "cement_rule (w=0.12, b=10.0)": 10.0 + 0.12 * cement,
}.items():
    print(f"  {name:30} MAE {mean_absolute_error(y, prediction):.3f} "
          f"RMSE {mean_squared_error(y, prediction) ** 0.5:.3f}")

print("\n=== 손 규칙의 w·b를 같은 10행 위에서 격자로 고르면 ===")
best = None
for w in np.arange(0.0, 0.31, 0.01):
    for b in np.arange(0.0, 61.0, 1.0):
        score = mean_squared_error(y, b + w * cement) ** 0.5
        if best is None or score < best[0]:
            best = (score, round(float(w), 2), round(float(b), 1))
score, w, b = best
prediction = b + w * cement
print(f"  최적 (w={w}, b={b}) RMSE {score:.3f} MAE {mean_absolute_error(y, prediction):.3f}")
print("  mean 기준선 RMSE 15.618을 이깁니다 — 채점하는 바로 그 10행에서 고른 값이기 때문입니다.")
