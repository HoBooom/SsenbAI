# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""10.5 error-correlation-importance — `-tuning` 비교표 재현 스크립트.

nb-error-correlation-importance-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed·트리 수는 ml-08-05-mdi / ml-08-05-permutation 셀과 글자 그대로 같고,
바뀌는 것은 max_depth 하나뿐입니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/error-correlation-importance.py
"""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

# ---- ml-08-05-mdi 셀과 동일한 fixture·분할 ----
X, y = make_classification(
    n_samples=400, n_features=4, n_informative=2,
    n_redundant=0, shuffle=False, random_state=0
)
rng = np.random.default_rng(0)
noise_id = rng.permutation(np.arange(X.shape[0]))
X_augmented = np.column_stack([X, noise_id])
names = ["signal_0", "signal_1", "noise_0", "noise_1", "random_id"]
X_train, X_test, y_train, y_test = train_test_split(
    X_augmented, y, test_size=0.35, stratify=y, random_state=0
)
CANARY = names.index("random_id")

rows = []
for depth in (None, 6, 3):
    forest = RandomForestClassifier(
        n_estimators=120, max_depth=depth, random_state=0, n_jobs=1
    )
    forest.fit(X_train, y_train)
    result = permutation_importance(
        forest, X_test, y_test,
        n_repeats=10, random_state=0, n_jobs=1, scoring="accuracy"
    )
    mdi = forest.feature_importances_
    # 카나리아가 MDI 순위표에서 몇 위인가 — 내림차순 순위입니다.
    rank = 1 + int((mdi > mdi[CANARY]).sum())
    seen = max(int(tree.tree_.max_depth) for tree in forest.estimators_)
    rows.append((depth, seen, forest.score(X_test, y_test), mdi,
                 result.importances_mean[CANARY], result.importances_std[CANARY], rank))
    if depth == 3:
        deepest_cut = result.importances[CANARY]
        used = any((tree.tree_.feature == CANARY).any() for tree in forest.estimators_)

print(f"{'max_depth':<11}{'seen':>6}{'heldout_acc':>13}{'mdi_random_id':>15}"
      f"{'mdi_noise_1':>13}{'mdi_noise_0':>13}{'canary_mdi_rank':>17}"
      f"{'perm_random_id':>16}{'perm_std':>10}")
for depth, seen, acc, mdi, perm, std, rank in rows:
    print(f"{str(depth):<11}{seen:>6}{acc:>13.3f}{mdi[CANARY]:>15.3f}"
          f"{mdi[3]:>13.3f}{mdi[2]:>13.3f}{rank:>17}{perm:>16.3f}{std:>10.3f}")
print()

for depth, seen, acc, mdi, perm, std, rank in rows:
    named = ", ".join(f"{n}={v:.3f}" for n, v in zip(names, mdi))
    print(f"max_depth={str(depth)} MDI 전량: {named}")
print()

print(f"heldout {rows[0][2]:.3f} -> {rows[2][2]:.3f} = {rows[2][2] - rows[0][2]:+.3f}")
print(f"카나리아 mdi {rows[0][3][CANARY]:.3f} -> {rows[2][3][CANARY]:.3f} "
      f"= {rows[2][3][CANARY] - rows[0][3][CANARY]:+.3f}")
print("카나리아 MDI 순위: " + " -> ".join(str(r[6]) for r in rows)
      + " (다섯 열 중. 어느 설정에서도 표에서 빠지지 않습니다)")
print(f"perm 은 세 설정 모두 자기 표준편차 이하: "
      + " · ".join(f"{r[4]:.3f}<={r[5]:.3f}" for r in rows))
print(f"max_depth=3 에서 random_id 를 분기에 실제로 쓴 트리가 있는가: {used} "
      f"(MDI {rows[2][3][CANARY]:.3f}) / 그런데 held-out 반복 10회 감소량은 "
      f"{[float(v) for v in deepest_cut]}")
