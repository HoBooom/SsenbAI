# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""10.3 feature-subsampling-rf — `-tuning` 비교표 재현 스크립트.

nb-feature-subsampling-rf-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·seed·포레스트 설정은 ml-08-03-tree-correlation 셀과 글자 그대로 같고,
바뀌는 것은 max_features 하나뿐입니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/feature-subsampling-rf.py
"""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier

# ---- ml-08-03-tree-correlation 셀과 동일한 fixture ----
X, y = make_classification(
    n_samples=240, n_features=8, n_informative=4,
    n_redundant=2, flip_y=0.03, random_state=5
)

rows = []
for candidate_count in (1, "sqrt", None):
    forest = RandomForestClassifier(
        n_estimators=12, max_depth=3, max_features=candidate_count,
        random_state=11, n_jobs=1
    )
    forest.fit(X, y)
    tree_probability = np.vstack([
        tree.predict_proba(X)[:, 1] for tree in forest.estimators_
    ])
    correlation = np.corrcoef(tree_probability)
    mean_correlation = correlation[np.triu_indices_from(correlation, k=1)].mean()
    # 개별 트리 하나하나의 정확도 평균 — 셀이 찍는 포레스트 정확도와 다른 축입니다.
    single = np.mean([(tree.predict(X) == y).mean() for tree in forest.estimators_])
    roots = sorted({int(tree.tree_.feature[0]) for tree in forest.estimators_})
    rows.append((candidate_count, mean_correlation, single, forest.score(X, y), len(roots)))

print(f"{'max_features':<14}{'mean_tree_corr':>16}{'mean_single_tree_acc':>22}"
      f"{'forest_train_acc':>18}{'unique_roots':>14}")
for name, corr, single, forest_acc, root_count in rows:
    print(f"{str(name):<14}{corr:>16.3f}{single:>22.3f}{forest_acc:>18.3f}{root_count:>14}")
print()

# 8개 열에서 sqrt 가 실제로 뽑는 후보 수
print(f"n_features=8 -> max_features='sqrt' = int(sqrt(8)) = {int(np.sqrt(8))}")
# 표 본문이 인용하는 파생 값
print(f"corr 1 -> sqrt: {rows[0][1]:.3f} -> {rows[1][1]:.3f} ({rows[1][1] - rows[0][1]:+.3f})")
print(f"single 1 -> sqrt: {rows[0][2]:.3f} -> {rows[1][2]:.3f} ({rows[1][2] - rows[0][2]:+.3f})")
print(f"forest acc sqrt - None = {rows[1][3] - rows[2][3]:+.3f}, "
      f"sqrt - 1 = {rows[1][3] - rows[0][3]:+.3f}")
print("주의: 세 forest_train_acc 는 전부 학습 데이터에서 잰 값이라 채택 근거가 아닙니다.")
