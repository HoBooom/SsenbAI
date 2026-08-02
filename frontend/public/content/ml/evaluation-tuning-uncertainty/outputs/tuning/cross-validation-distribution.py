"""5.6 cross-validation-distribution — `-tuning` 비교표 재현 스크립트.

nb-cross-validation-distribution-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·splitter·seed 는 **둘째 코드 셀 ml-11-04-group-leakage** 와 글자 그대로 같습니다
(첫째 셀 ml-11-04-fold-distribution 은 600행 make_classification 이라 다른 표입니다).
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/cross-validation-distribution.py
"""
import time

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, StratifiedKFold, cross_val_score

# ---- ml-11-04-group-leakage 셀과 동일한 fixture ----
rng = np.random.default_rng(4)
n_customers, months = 200, 5
customer_trait = rng.normal(size=n_customers)
groups = np.repeat(np.arange(n_customers), months)
X = (np.repeat(customer_trait, months) + rng.normal(0, 0.001, n_customers * months)).reshape(-1, 1)
y = np.repeat(rng.integers(0, 2, size=n_customers), months)

row_cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
group_cv = GroupKFold(n_splits=5)

print(f"rows={len(y)} customers={n_customers} months={months} true signal: none "
      f"-> 정직한 점수는 0.5 근처입니다")
print()


def evaluate(n_estimators, max_depth):
    model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth,
                                   random_state=0, n_jobs=1)
    started = time.perf_counter()
    row = cross_val_score(model, X, y, cv=row_cv, scoring="accuracy", n_jobs=1)
    group = cross_val_score(model, X, y, cv=group_cv, groups=groups,
                            scoring="accuracy", n_jobs=1)
    return row.mean(), group.mean(), time.perf_counter() - started


# ---- 표: max_depth 조정값 (n_estimators=100 고정 — 셀과 같은 값) ----
print("max_depth  row_CV  group_CV     gap")
for depth in (None, 3, 1):
    row_mean, group_mean, _ = evaluate(100, depth)
    print(f"{str(depth):<10}{row_mean:>7.3f}{group_mean:>9.3f}{row_mean - group_mean:>8.3f}")
print()

# ---- 표 밖에서 인용하는 값: n_estimators 는 이 데이터에서 아무것도 바꾸지 않습니다 ----
print("n_estimators  row_CV  group_CV     gap    sec")
for n_estimators in (10, 100, 500):
    row_mean, group_mean, seconds = evaluate(n_estimators, None)
    print(f"{n_estimators:<13}{row_mean:>7.3f}{group_mean:>9.3f}"
          f"{row_mean - group_mean:>8.3f}{seconds:>7.1f}")
print()

# ---- group CV fold 값 자체가 세 설정에서 모두 0.5 근처에 머무는지 ----
for depth in (None, 3, 1):
    model = RandomForestClassifier(n_estimators=100, max_depth=depth, random_state=0, n_jobs=1)
    group = cross_val_score(model, X, y, cv=group_cv, groups=groups,
                            scoring="accuracy", n_jobs=1)
    print(f"max_depth={str(depth):<5} group CV folds="
          f"{[round(float(value), 3) for value in group]}")
