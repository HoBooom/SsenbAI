"""5.9 conformal-intervals-abstention — `-tuning` 비교표 재현 스크립트.

nb-conformal-intervals-abstention-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed·alpha 는 ml-11-06-split-conformal 셀과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/conformal-intervals-abstention.py
"""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# ---- ml-11-06-split-conformal 셀과 동일한 fixture·분할 ----
rng = np.random.default_rng(5)
n = 1030
cement = rng.uniform(100, 500, n)
water = rng.uniform(120, 240, n)
age = rng.uniform(3, 120, n)
strength = 8 + 0.11 * cement - 0.045 * water + 0.09 * age
X = np.column_stack([cement, water, age])
y = strength * (1 + 0.25 * rng.normal(0, 1, n))

X_fit, X_rest, y_fit, y_rest = train_test_split(X, y, test_size=0.5, random_state=1)
X_calibration, X_test, y_calibration, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, random_state=2)
low_cement = X_test[:, 0] < 300

print(f"fit={len(y_fit)} calibration={len(y_calibration)} test={len(y_test)} "
      f"slice cement<300 n={int(low_cement.sum())} / cement>=300 n={int((~low_cement).sum())}")
print("목표 coverage 는 1 - alpha = 0.90 입니다.")
print()


def evaluate(max_depth, alpha=0.10, n_estimators=200):
    model = RandomForestRegressor(n_estimators=n_estimators, max_depth=max_depth,
                                  random_state=0, n_jobs=1)
    model.fit(X_fit, y_fit)
    residual = np.abs(y_calibration - model.predict(X_calibration))
    k = int(np.ceil((len(residual) + 1) * (1 - alpha)))
    q = float(np.sort(residual)[k - 1])
    prediction = model.predict(X_test)
    covered = (y_test >= prediction - q) & (y_test <= prediction + q)
    return dict(q=q, coverage=covered.mean(), width=float(np.mean(2 * q)),
                low=covered[low_cement].mean(), high=covered[~low_cement].mean(),
                test_r2=model.score(X_test, y_test), train_r2=model.score(X_fit, y_fit))


# ---- 표: max_depth 조정값 (n_estimators=200, alpha=0.10 — 셀과 같은 값) ----
print("max_depth   width  coverage  cement<300  cement>=300  test_r2  train_r2")
for depth in (2, 8, None):
    r = evaluate(depth)
    print(f"{str(depth):<10}{r['width']:>7.2f}{r['coverage']:>10.3f}{r['low']:>12.3f}"
          f"{r['high']:>13.3f}{r['test_r2']:>9.3f}{r['train_r2']:>10.3f}")
print()

# ---- 표가 인용하는 파생 값 ----
shallow, current, deep = evaluate(2), evaluate(8), evaluate(None)
print(f"depth 2 -> 8 로 띠 이동 {current['width'] - shallow['width']:+.2f} MPa "
      f"({(current['width'] / shallow['width'] - 1) * 100:+.1f}%)")
high_n = int((~low_cement).sum())
covered_now = int(round(current['high'] * high_n))
needed = int(np.ceil(0.90 * high_n))
print(f"cement>=300 : 지금 {covered_now}/{high_n} 건이 구간 안, 목표 0.90 이면 {needed}/{high_n} "
      f"-> {needed - covered_now}건 부족")
print()

# ---- 표 밖에서 인용하는 값: alpha 는 조정 대상이 아니라 약속입니다 ----
print("alpha   width  coverage  cement<300  cement>=300")
for alpha in (0.20, 0.10, 0.05):
    r = evaluate(8, alpha=alpha)
    print(f"{alpha:<8.2f}{r['width']:>6.2f}{r['coverage']:>10.3f}{r['low']:>12.3f}{r['high']:>13.3f}")
wide = evaluate(8, alpha=0.05)
print(f"alpha 0.10 -> 0.05 로 띠 이동 {wide['width'] - current['width']:+.2f} MPa "
      f"({(wide['width'] / current['width'] - 1) * 100:+.1f}%)")
print()

# ---- 표 밖에서 인용하는 값: n_estimators 를 세 배로 늘려도 폭은 제자리입니다 ----
print("n_estimators   width  coverage  cement>=300")
for n_estimators in (50, 200, 600):
    r = evaluate(8, n_estimators=n_estimators)
    print(f"{n_estimators:<15}{r['width']:>6.2f}{r['coverage']:>10.3f}{r['high']:>13.3f}")
